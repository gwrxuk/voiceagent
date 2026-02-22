"""Voice Agent - FastAPI app with WebSocket streaming."""
import asyncio
import base64
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import Response

from app.config import get_config
from app.asr import ASRService
from app.tts import TTSService
from app.ivr import IVRService

logging.basicConfig(
    level=getattr(logging, get_config()["log_level"].upper(), logging.INFO)
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup."""
    config = get_config()
    app.state.asr = ASRService(config["asr_ws_url"])
    app.state.tts = TTSService(config["piper_model_dir"])
    yield
    # cleanup if needed


app = FastAPI(title="Voice Agent", lifespan=lifespan)


@app.get("/")
async def root():
    """API info and available endpoints."""
    return {
        "service": "Voice Agent",
        "docs": "/docs",
        "health": "/health",
        "tts": "POST /tts?text=...",
        "voice_ws": "ws://host:8000/ws/voice",
    }


@app.get("/health")
async def health():
    """Health check for Docker/orchestration."""
    return {"status": "ok"}


@app.post("/tts")
async def tts_synthesize(text: str):
    """Synthesize text to speech, return WAV audio."""
    tts = app.state.tts
    try:
        wav_bytes = tts.synthesize(text)
        return Response(content=wav_bytes, media_type="audio/wav")
    except FileNotFoundError as e:
        return Response(
            content=str(e),
            status_code=503,
            media_type="text/plain",
        )


@app.websocket("/ws/voice")
async def voice_websocket(websocket: WebSocket):
    """
    WebSocket for full voice conversation.
    Client sends: JSON with 'audio' (base64 PCM) or 'text'. Send {'eof': true} after audio.
    Server sends: JSON with 'text' (response) and 'audio' (base64 WAV).
    """
    await websocket.accept()
    ivr = IVRService()
    asr = app.state.asr
    tts = app.state.tts

    try:
        while True:
            msg = await websocket.receive_json()

            if "text" in msg:
                user_text = msg["text"]
            elif "audio" in msg:
                audio_chunks = []
                audio_chunks.append(base64.b64decode(msg["audio"]))
                while True:
                    m = await asyncio.wait_for(websocket.receive_json(), timeout=10.0)
                    if m.get("eof"):
                        break
                    if "audio" in m:
                        audio_chunks.append(base64.b64decode(m["audio"]))

                async def _stream():
                    for c in audio_chunks:
                        yield c

                user_text = ""
                async for t in asr.transcribe_stream(_stream()):
                    user_text = t
                if not user_text:
                    await websocket.send_json(
                        {"text": "I didn't hear that. Please try again."}
                    )
                    continue
            else:
                continue

            response_text = ivr.process(user_text)
            await websocket.send_json({"text": response_text})

            try:
                wav_bytes = tts.synthesize(response_text)
                await websocket.send_json({
                    "audio": base64.b64encode(wav_bytes).decode(),
                    "format": "wav",
                })
            except FileNotFoundError:
                pass

            if ivr.state.value == "goodbye":
                break

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except asyncio.TimeoutError:
        logger.info("WebSocket timeout")
    except Exception as e:
        logger.exception("Voice WebSocket error: %s", e)
        try:
            await websocket.send_json({"error": str(e)})
        except Exception:
            pass
    finally:
        await websocket.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
