"""Neural text-to-speech using Piper."""
import io
import logging
import wave
from pathlib import Path

from piper import PiperVoice

logger = logging.getLogger(__name__)


class TTSService:
    """Neural TTS using Piper (local, fast, privacy-preserving)."""

    def __init__(self, model_dir: str = "/app/models/piper"):
        self.model_dir = Path(model_dir)
        self._voice = None

    def _load_voice(self) -> PiperVoice:
        """Lazy-load the Piper voice model."""
        if self._voice is None:
            onnx_files = list(self.model_dir.glob("*.onnx"))
            if not onnx_files:
                raise FileNotFoundError(
                    f"No Piper .onnx model in {self.model_dir}. "
                    "Download with: python -m piper.download_voices en_US-lessac-medium"
                )
            model_path = str(onnx_files[0])
            logger.info("Loading Piper voice: %s", model_path)
            self._voice = PiperVoice.load(model_path)
        return self._voice

    def synthesize(self, text: str) -> bytes:
        """Convert text to speech, return WAV bytes."""
        voice = self._load_voice()
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav_file:
            voice.synthesize_wav(text, wav_file)
        buffer.seek(0)
        return buffer.getvalue()

    def synthesize_stream(self, text: str):
        """Stream raw audio chunks (16-bit PCM)."""
        voice = self._load_voice()
        for chunk in voice.synthesize(text):
            yield chunk.audio_int16_bytes
