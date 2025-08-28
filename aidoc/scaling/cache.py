import json
from typing import Any, Optional

import redis


class Cache:
    def __init__(self, url: str = "redis://localhost:6379/0") -> None:
        self.client = redis.from_url(url)

    def set_json(self, key: str, value: Any, ttl_sec: int = 3600) -> None:
        self.client.setex(key, ttl_sec, json.dumps(value))

    def get_json(self, key: str) -> Optional[Any]:
        data = self.client.get(key)
        if not data:
            return None
        return json.loads(data)


