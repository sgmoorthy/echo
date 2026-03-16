import os
import redis
from contextlib import contextmanager

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

class RateLimitExceeded(Exception):
    pass

def check_rate_limit(key: str, limit: int, window_seconds: int):
    """Token bucket / sliding window naive implementation for backpressure."""
    current = redis_client.get(key)
    if current and int(current) >= limit:
        raise RateLimitExceeded(f"Rate limit exceeded for {key}")
    
    pipe = redis_client.pipeline()
    pipe.incr(key)
    if not current:
        pipe.expire(key, window_seconds)
    pipe.execute()

def is_idempotent_request(request_id: str) -> bool:
    """Uses Redis to check if we have already processed an x-request-id."""
    # SETNX returns 1 if key was set, 0 if it already existed
    is_new = redis_client.setnx(f"req_id:{request_id}", "1")
    if is_new:
        # Keep request ids around for 24 hours to prevent idempotency leaks
        redis_client.expire(f"req_id:{request_id}", 86400)
    return bool(is_new)
