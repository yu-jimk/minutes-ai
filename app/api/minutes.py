from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.service.minutes_service import minutes_service


router = APIRouter(prefix="", tags=["minutes"])


@router.post("/minutes")
def generate_minutes() -> dict:
    try:
        content = minutes_service.generate_minutes()
        return {"minutes": content}
    except Exception as e:
        # Surface LLM/HTTP errors as 503 to clients with a clear message
        raise HTTPException(status_code=503, detail=str(e))
