from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.service.stt_service import stt_service


router = APIRouter(prefix="/record", tags=["record"])


@router.post("/start")
def record_start() -> dict:
    try:
        stt_service.start()
        return {"status": "recording"}
    except Exception as e:
        # Return a clear message instead of generic 500
        raise HTTPException(status_code=503, detail=str(e))


@router.post("/stop")
def record_stop() -> dict:
    stt_service.stop()
    return {"status": "stopped"}
