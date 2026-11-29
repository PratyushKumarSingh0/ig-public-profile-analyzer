"""Small JSON file cache."""

import hashlib
import json
import logging
import time
from pathlib import Path
from typing import Any, Optional


class CacheManager:
    def __init__(self, cache_dir: str = ".cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)

    def get_cache_file(self, key: str) -> Path:
        digest = hashlib.sha256(key.encode()).hexdigest()
        return self.cache_dir / f"{digest}.cache"

    def get(self, key: str, max_age: int = 3600) -> Optional[Any]:
        cache_file = self.get_cache_file(key)
        if not cache_file.exists():
            return None
        try:
            with open(cache_file, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            if time.time() - data["timestamp"] > max_age:
                return None
            return data.get("value")
        except (OSError, json.JSONDecodeError, KeyError) as exc:
            self.logger.error("Cache read error: %s", exc)
            return None

    def set(self, key: str, value: Any) -> bool:
        try:
            with open(self.get_cache_file(key), "w", encoding="utf-8") as handle:
                json.dump({"timestamp": time.time(), "key": key, "value": value}, handle)
            return True
        except (OSError, TypeError) as exc:
            self.logger.error("Cache write error: %s", exc)
            return False
