from __future__ import annotations

import threading
from time import sleep
from typing import Optional

import numpy as np

from app.config import config


def _import_sounddevice():
    try:
        import sounddevice as sd  # type: ignore
        return sd
    except Exception as e:
        raise RuntimeError(
            "sounddevice が見つかりません。仮想環境を有効化し、'pip install -r requirements.txt' を実行してください。"
        ) from e


class AudioRecorder:
    def __init__(self, sample_rate: int | None = None, channels: int | None = None, chunk_seconds: float | None = None) -> None:
        self.sample_rate = sample_rate or config.SAMPLE_RATE
        self.channels = channels or config.CHANNELS
        self.chunk_seconds = chunk_seconds or config.CHUNK_SECONDS
        self._running = False
        self._lock = threading.Lock()

    @property
    def running(self) -> bool:
        with self._lock:
            return self._running

    def start(self) -> None:
        with self._lock:
            self._running = True

    def stop(self) -> None:
        with self._lock:
            self._running = False
        # tiny grace period to allow pending reads to finish
        sleep(0.05)

    def read_chunk(self) -> np.ndarray:
        if not self.running:
            raise RuntimeError("AudioRecorder is not running")
        sd = _import_sounddevice()
        frames = int(self.sample_rate * self.chunk_seconds)
        # sd.rec blocks until frames captured when blocking=True via sd.wait
        data = sd.rec(frames=frames, samplerate=self.sample_rate, channels=self.channels, dtype="float32")
        sd.wait()
        # collapse to mono if needed
        if self.channels > 1:
            data = np.mean(data, axis=1)
        else:
            data = data.reshape(-1)
        return data
