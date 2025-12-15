import os


class Config:
    # Audio
    SAMPLE_RATE: int = int(os.getenv("AUDIO_SAMPLE_RATE", "16000"))
    CHUNK_SECONDS: float = float(os.getenv("AUDIO_CHUNK_SECONDS", "5.0"))
    CHANNELS: int = int(os.getenv("AUDIO_CHANNELS", "1"))

    # Whisper / faster-whisper
    WHISPER_MODEL: str = os.getenv("WHISPER_MODEL", "small")  # small or medium
    WHISPER_DEVICE: str = os.getenv("WHISPER_DEVICE", "auto")  # auto|cpu|cuda|metal
    WHISPER_COMPUTE_TYPE: str = os.getenv("WHISPER_COMPUTE_TYPE", "default")
    WHISPER_LANGUAGE: str | None = os.getenv("WHISPER_LANGUAGE")  # e.g. "ja" or None for auto

    # Ollama
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1")

    # Prompt preset for summarization ("minutes" or other keys defined in llm/prompt.py)
    PROMPT_PRESET: str = os.getenv("PROMPT_PRESET", "lecture")


config = Config()
