import time
import os
import requests
import logging
from celery_worker import celery_app

logger = logging.getLogger(__name__)

MATRIX_HITS_URL = os.environ.get("MATRIX_WHATSAPP_URL", "http://localhost:8008/_matrix/client/r0/sync")
MATRIX_TOKEN = os.environ.get("MATRIX_TOKEN", "dummy_token")

@celery_app.task(bind=True)
def poll_whatsapp_matrix_bridge(self):
    """
    Periodically polls the Matrix bridge for new WhatsApp messages.
    Invoked via Celery Beat schedule.
    """
    # Fetch last sync token from Redis
    import redis
    redis_client = redis.from_url(os.environ.get("REDIS_URL", "redis://localhost:6379/1"))
    
    since_token = redis_client.get("whatsapp_matrix_sync_token")
    
    params = {"timeout": 30000}
    if since_token:
        params["since"] = since_token.decode("utf-8") if isinstance(since_token, bytes) else since_token

    headers = {"Authorization": f"Bearer {MATRIX_TOKEN}"}
    
    try:
        response = requests.get(MATRIX_HITS_URL, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        # Save next batch token
        next_batch = data.get("next_batch")
        if next_batch:
            redis_client.set("whatsapp_matrix_sync_token", next_batch)
            
        # Parse timeline events (simplified)
        rooms = data.get("rooms", {}).get("join", {})
        for room_id, room_data in rooms.items():
            events = room_data.get("timeline", {}).get("events", [])
            for event in events:
                if event.get("type") == "m.room.message":
                    # Formulate pseudo-webhook payload to our own ingest endpoint
                    # In true microservices, we might just call the parse/enqueue logic directly
                    payload = {
                        "id": event.get("event_id"),
                        "from": event.get("sender"),
                        "timestamp": str(event.get("origin_server_ts") // 1000),
                        "text": {"body": event.get("content", {}).get("body", "")}
                    }
                    
                    # Offload to unified ingestion pipeline locally
                    requests.post(
                        "http://localhost:8000/v1/ingest/WHATSAPP",
                        json=payload,
                        headers={"x-request-id": f"matrix_{event.get('event_id')}"}
                    )
                    logger.info(f"Ingested WhatsApp message {event.get('event_id')}")

    except Exception as e:
        logger.error(f"WhatsApp polling failed: {e}")
