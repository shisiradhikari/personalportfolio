"""In-memory sliding-window limiter. Correct for one API process, which is how we deploy."""

import time
from collections import defaultdict, deque

from fastapi import Request

from app.core.exceptions import RateLimited


class RateLimit:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window = window_seconds
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def __call__(self, request: Request) -> None:
        now = time.monotonic()
        self._drop_expired(now)
        hits = self.hits[request.client.host if request.client else "unknown"]
        if len(hits) >= self.limit:
            retry = int(self.window - (now - hits[0])) + 1
            raise RateLimited(
                "Too many attempts. Please try again later.", {"Retry-After": str(retry)}
            )
        hits.append(now)

    def _drop_expired(self, now: float) -> None:
        for key in list(self.hits):
            hits = self.hits[key]
            while hits and now - hits[0] > self.window:
                hits.popleft()
            if not hits:
                del self.hits[key]


login_limit = RateLimit(limit=10, window_seconds=300)
subscribe_limit = RateLimit(limit=5, window_seconds=600)
