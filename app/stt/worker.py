from __future__ import annotations

import threading
from datetime import datetime, timezone
from time import sleep

import numpy as np

from app.state.buffer import buffer as transcript_buffer
from app.stt.recorder import AudioRecorder
from app.stt.model import WhisperModelWrapper


class STTWorker(threading.Thread):
    def __init__(self, recorder: AudioRecorder, model: WhisperModelWrapper) -> None:
        super().__init__(daemon=True)
        self.recorder = recorder
        self.model = model
        self._stop_event = threading.Event()

    def stop(self) -> None:
        self._stop_event.set()

    def run(self) -> None:
        while not self._stop_event.is_set():
            if not self.recorder.running:
                sleep(0.05)
                continue
            try:
                chunk: np.ndarray = self.recorder.read_chunk()
            except Exception:
                # Do not crash the system on recorder errors
                sleep(0.1)
                continue
            try:
                text = self.model.transcribe_array(chunk)
            except Exception:
                # Whisper failures should not stop the system
                sleep(0.1)
                continue
            if text and text.strip():
                ts = datetime.now(timezone.utc).isoformat()
                transcript_buffer.add(ts, text.strip())
            # small yield
            sleep(0.01)
