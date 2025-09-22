# app/cache/redis_config.py
import os
import redis
from typing import Any, Optional
import json

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))

redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)

def set_cache(key: str, value: Any, ttl_seconds: int = 300) -> None:
    try:
        redis_client.setex(key, ttl_seconds, json.dumps(value))
    except Exception as e:
        print(f"[cache] set error: {e}")

def get_cache(key: str) -> Optional[Any]:
    try:
        val = redis_client.get(key)
        if val is None:
            return None
        return json.loads(val)
    except Exception as e:
        print(f"[cache] get error: {e}")
        return None

def invalidate_cache_by_pattern(pattern: str) -> None:
    try:
        keys = redis_client.keys(pattern)
        if keys:
            redis_client.delete(*keys)
    except Exception as e:
        print(f"[cache] invalidate error: {e}")
