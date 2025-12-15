from __future__ import annotations

import logging

from fastapi import FastAPI

from app.api.record import router as record_router
from app.api.transcript import router as transcript_router
from app.api.minutes import router as minutes_router
from app.config import config

# Ensure startup logs are visible under uvicorn reload runs
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


def create_app() -> FastAPI:
    app = FastAPI(title="Minutes AI System")
    app.include_router(record_router)
    app.include_router(transcript_router)
    app.include_router(minutes_router)

    @app.on_event("startup")
    async def log_prompt_preset() -> None:
        logging.getLogger(__name__).info(
            "Prompt preset: %s (set PROMPT_PRESET env to change)", config.PROMPT_PRESET
        )

    return app


app = create_app()
