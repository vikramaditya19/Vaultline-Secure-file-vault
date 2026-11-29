"""In-memory sliding-window rate limiting for the authentication routes.

Counts live in this process only. Running several workers would need a shared
store such as Redis.
"""

import math
import threading
import time
from collections import deque

from fastapi import HTTPException, Request

from app.config import settings

MAX_TRACKED_KEYS = 10_000


class SlidingWindowLimiter:
    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def hit(self, key: str, limit: int, window: float) -> int:
        """Record an attempt. Return 0 if allowed, else seconds until the next one is."""
        with self._lock:
            now = self._clock()
            if len(self._hits) >= MAX_TRACKED_KEYS:
                self._drop_expired(now - window)
            hits = self._hits.setdefault(key, deque())
            while hits and hits[0] <= now - window:
                hits.popleft()
            if len(hits) >= limit:
                return max(1, math.ceil(hits[0] + window - now))
            hits.append(now)
            return 0

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()

    def _drop_expired(self, cutoff: float) -> None:
        for key in [k for k, hits in self._hits.items() if not hits or hits[-1] <= cutoff]:
            del self._hits[key]


limiter = SlidingWindowLimiter()


def enforce_auth_limit(request: Request, scope: str, email: str) -> None:
    """Limit attempts per address and account, and per address overall."""
    if not settings.RATE_LIMIT_ENABLED:
        return
    address = request.client.host if request.client else "unknown"
    checks = [
        (f"{scope}:{address}:{email.strip().lower()}", settings.AUTH_RATE_LIMIT),
        (f"ip:{address}", settings.AUTH_RATE_LIMIT_PER_ADDRESS),
    ]
    for key, limit in checks:
        retry_after = limiter.hit(key, limit, settings.RATE_LIMIT_WINDOW_SECONDS)
        if retry_after:
            raise HTTPException(
                status_code=429,
                detail=f"Too many attempts. Try again in {retry_after} seconds.",
                headers={"Retry-After": str(retry_after)},
            )
