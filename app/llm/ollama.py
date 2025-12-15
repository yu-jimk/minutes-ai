from __future__ import annotations

import json
from typing import Any

import requests

from app.config import config


class OllamaClient:
    def __init__(self, base_url: str | None = None, model: str | None = None) -> None:
        self.base_url = (base_url or config.OLLAMA_BASE_URL).rstrip("/")
        self.model = model or config.OLLAMA_MODEL

    def generate(self, prompt: str) -> str:
        url = f"{self.base_url}/api/generate"
        payload: dict[str, Any] = {"model": self.model, "prompt": prompt, "stream": False}
        resp = requests.post(url, json=payload, timeout=60)
        if resp.status_code >= 400:
            try:
                err_body = resp.json()
            except Exception:
                err_body = resp.text
            raise RuntimeError(f"Ollama error {resp.status_code}: {err_body}")

        data = resp.json()
        # Ollama returns { response: str, ... }
        return data.get("response", "")
