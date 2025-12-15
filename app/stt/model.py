from __future__ import annotations

from typing import Iterable, Optional

import numpy as np
from faster_whisper import WhisperModel

from app.config import config


class WhisperModelWrapper:
    def __init__(self) -> None:
        self.model = WhisperModel(
            model_size_or_path=config.WHISPER_MODEL,
            device=config.WHISPER_DEVICE,
            compute_type=config.WHISPER_COMPUTE_TYPE,
        )

    def transcribe_array(self, audio: np.ndarray) -> str:
        segments, _info = self.model.transcribe(
            audio=audio,
            language=config.WHISPER_LANGUAGE,
            vad_filter=True,
            beam_size=1,
            word_timestamps=False,
        )
        texts: list[str] = []
        for seg in segments:
            if seg.text:
                texts.append(seg.text.strip())
        return " ".join(t for t in texts if t)
