from __future__ import annotations

from fastapi import APIRouter

from app.service.stt_service import stt_service


router = APIRouter(prefix="", tags=["transcript"])


@router.get("/transcript")
def get_transcript() -> dict:
    return {"items": stt_service.get_transcript()}
