"""Sliding-window request limiter."""

import logging
import threading
import time
from collections import deque
from typing import Dict


class RateLimiter:
    def __init__(self):
        self.request_history: Dict[str, deque] = {}
        self.lock = threading.Lock()
        self.logger = logging.getLogger(__name__)

    def can_make_request(self, key: str, max_requests: int = 30, time_window: int = 60) -> bool:
        with self.lock:
            now = time.time()
            history = self.request_history.setdefault(key, deque())
            while history and history[0] < now - time_window:
                history.popleft()
            if len(history) < max_requests:
                history.append(now)
                return True
            wait_time = time_window - (now - history[0])
            self.logger.warning("Rate limit exceeded for %s; wait %.1f seconds", key, wait_time)
            return False

    def get_wait_time(self, key: str, max_requests: int = 30, time_window: int = 60) -> float:
        with self.lock:
            now = time.time()
            history = self.request_history.get(key)
            if not history:
                return 0.0
            while history and history[0] < now - time_window:
                history.popleft()
            if len(history) >= max_requests:
                return max(0.0, time_window - (now - history[0]) + 0.1)
            return 0.0

    def reset(self, key: str) -> None:
        with self.lock:
            if key in self.request_history:
                self.request_history[key].clear()
