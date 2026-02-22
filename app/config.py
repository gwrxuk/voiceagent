"""Configuration for the voice agent."""
import os
from functools import lru_cache


@lru_cache
def get_config():
    return {
        "asr_ws_url": os.getenv("ASR_WS_URL", "ws://localhost:2700"),
        "log_level": os.getenv("LOG_LEVEL", "info"),
        "piper_model_dir": os.getenv("PIPER_MODEL_DIR", "/app/models/piper"),
    }
