"""Streaming speech recognition via Vosk WebSocket server."""
import asyncio
import json
import logging
from typing import AsyncGenerator

import websockets

logger = logging.getLogger(__name__)

SAMPLE_RATE = 16000


class ASRService:
    """Streaming ASR client that connects to a Vosk WebSocket server."""

    def __init__(self, ws_url: str):
        self.ws_url = ws_url.replace("http://", "ws://").replace("https://", "wss://")

    async def transcribe_stream(
        self, audio_stream: AsyncGenerator[bytes, None]
    ) -> AsyncGenerator[str, None]:
        """Stream audio to Vosk and yield partial/final transcriptions."""
        try:
            async with websockets.connect(self.ws_url) as ws:
                await ws.send(json.dumps({"config": {"sample_rate": SAMPLE_RATE}}))

                send_task = asyncio.create_task(
                    self._collect_send(audio_stream, ws)
                )

                try:
                    while True:
                        msg = await asyncio.wait_for(ws.recv(), timeout=30.0)
                        result = json.loads(msg)
                        text = (
                            result.get("text") or result.get("partial", "")
                        ).strip()
                        if text:
                            yield text
                        if result.get("final"):
                            break
                except asyncio.TimeoutError:
                    logger.warning("ASR recv timeout")
                finally:
                    send_task.cancel()
                    try:
                        await send_task
                    except asyncio.CancelledError:
                        pass

        except Exception as e:
            logger.exception("ASR error: %s", e)
            raise

    async def _collect_send(
        self, audio_stream: AsyncGenerator[bytes, None], ws
    ) -> None:
        """Collect audio from stream and send to Vosk."""
        try:
            async for chunk in audio_stream:
                if chunk:
                    await ws.send(chunk)
            await ws.send(json.dumps({"eof": 1}))
        except Exception as e:
            logger.debug("ASR send finished: %s", e)

    async def transcribe_audio(self, audio_bytes: bytes) -> str:
        """Transcribe a complete audio buffer (16kHz, 16-bit mono PCM)."""
        async def _stream():
            chunk_size = SAMPLE_RATE * 2  # 0.5 sec
            for i in range(0, len(audio_bytes), chunk_size):
                yield audio_bytes[i : i + chunk_size]

        full_text = []
        async for text in self.transcribe_stream(_stream()):
            full_text.append(text)
        return " ".join(full_text).strip()
