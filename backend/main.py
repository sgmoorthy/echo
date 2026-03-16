from fastapi import FastAPI, Header, HTTPException, Request, BackgroundTasks, status
from typing import Dict, Any, Optional
import time
from schemas import PlatformSource, normalize_payload
from redis_utils import check_rate_limit, RateLimitExceeded, is_idempotent_request
from celery_worker import process_message_task

app = FastAPI(title="Nexus UCP Ingestion Engine")

@app.post("/v1/ingest/{source}", status_code=status.HTTP_202_ACCEPTED)
async def ingest_message(
    source: PlatformSource,
    payload: Dict[str, Any],
    request: Request,
    x_request_id: Optional[str] = Header(default=None)
):
    """
    The Unified Buffer endpoint. 
    Accepts platform-specific webhooks and normalizes them.
    """
    if not x_request_id:
        raise HTTPException(status_code=400, detail="x-request-id header is mandatory for idempotency")

    # 1. Idempotency Check
    if not is_idempotent_request(x_request_id):
        # We've already accepted this request. Return 202 gracefully.
        return {"status": "ignored", "reason": "duplicate x-request-id"}

    # 2. Backpressure / Rate Limiting per source (e.g., max 1000 requests per minute)
    try:
        check_rate_limit(f"rate_limit:ingest:{source.value}", limit=1000, window_seconds=60)
    except RateLimitExceeded:
        raise HTTPException(status_code=429, detail="Too many incoming requests for this source")

    # 3. Schema Normalization (fast local check before queue)
    try:
        nexus_msg = normalize_payload(payload, source)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Payload normalization failed: {str(e)}")

    # 4. Enqueue to Celery / Redis
    # Compute ingestion time delta for "Bridge Latency" metric
    ingestion_ts = time.time()
    
    process_message_task.delay(
        nexus_msg.model_dump(mode='json'),
        ingestion_ts,
        x_request_id
    )

    return {"status": "accepted", "id": nexus_msg.provider_id}
