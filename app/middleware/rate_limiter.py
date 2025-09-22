# app/middleware/rate_limiter.py
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
from typing import Callable
import time
import redis
import os

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=1, decode_responses=True)

class IPRateLimiter(BaseHTTPMiddleware):
    def __init__(self, app, limit: int = 100, window: int = 60):
        super().__init__(app)
        self.limit = limit
        self.window = window

    async def dispatch(self, request: Request, call_next: Callable):
        client = request.client.host if request.client else "unknown"
        path = request.url.path

        # aplicar solo a /libros endpoints GET list/search
        if path.startswith("/libros"):
            key = f"rate:{client}:{path}"
            now = int(time.time())
            window_start = now - self.window

            # usamos zset para contar timestamps
            redis_client.zremrangebyscore(key, 0, window_start)
            redis_client.zadd(key, {str(now): now})
            redis_client.expire(key, self.window + 5)
            count = redis_client.zcard(key)

            if count > self.limit:
                raise HTTPException(status_code=429, detail="Too Many Requests")

        response = await call_next(request)
        return response
