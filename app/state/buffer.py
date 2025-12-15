from __future__ import annotations

import threading
from typing import List, Dict


class TranscriptBuffer:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._items: List[Dict[str, str]] = []

    def add(self, timestamp: str, text: str) -> None:
        if not text:
            return
        with self._lock:
            self._items.append({"timestamp": timestamp, "text": text})

    def get_all(self) -> list[dict]:
        with self._lock:
            return list(self._items)

    def clear(self) -> None:
        with self._lock:
            self._items.clear()


# Global buffer instance for app lifetime (PoC)
buffer = TranscriptBuffer()
