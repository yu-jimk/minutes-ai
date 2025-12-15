from __future__ import annotations

from app.state.buffer import buffer as transcript_buffer
from app.llm.ollama import OllamaClient
from app.llm.prompt import build_prompt
from app.config import config


class MinutesService:
    def __init__(self) -> None:
        self.client = OllamaClient()

    def generate_minutes(self) -> str:
        items = transcript_buffer.get_all()
        prompt = build_prompt(items, preset=config.PROMPT_PRESET)
        return self.client.generate(prompt)


minutes_service = MinutesService()
