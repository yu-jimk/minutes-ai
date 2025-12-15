from __future__ import annotations

import threading
from typing import Optional, Any

from app.state.buffer import buffer as transcript_buffer


class STTService:
    def __init__(self) -> None:
        # Lazy-initialized components to avoid import-time failures
        self._recorder: Optional[Any] = None
        self._worker: Optional[Any] = None
        self._model: Optional[Any] = None
        self._lock = threading.Lock()

    def start(self) -> None:
        with self._lock:
            if self._worker and self._worker.is_alive():
                return
            try:
                # Lazy imports so the API can start without sounddevice/whisper installed
                from app.stt.recorder import AudioRecorder  # type: ignore
                from app.stt.model import WhisperModelWrapper  # type: ignore
                from app.stt.worker import STTWorker  # type: ignore
            except ModuleNotFoundError as e:
                missing = getattr(e, "name", None) or str(e)
                hint = (
                    "モジュールが見つかりません: "
                    f"{missing}. 仮想環境を有効化し、'pip install -r requirements.txt' を実行してください。"
                )
                raise RuntimeError(hint) from e
            except Exception as e:
                raise RuntimeError(
                    "STT コンポーネントの読み込みに失敗しました。依存関係をインストールしてください: pip install -r requirements.txt"
                ) from e

            if not self._recorder:
                self._recorder = AudioRecorder()
            if not self._model:
                self._model = WhisperModelWrapper()
            self._recorder.start()
            self._worker = STTWorker(self._recorder, self._model)
            self._worker.start()

    def stop(self) -> None:
        with self._lock:
            if self._worker:
                self._worker.stop()
            if self._recorder:
                self._recorder.stop()
            self._worker = None

    def get_transcript(self) -> list[dict]:
        return transcript_buffer.get_all()


# Global service instance (PoC)
stt_service = STTService()
