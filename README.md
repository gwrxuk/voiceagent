# Voice Agent

Docker-based voice agent with **streaming ASR**, **neural TTS**, and **conversational IVR**.

## Architecture

| Component | Technology | Purpose |
|-----------|------------|---------|
| **ASR** | [Vosk](https://alphacephei.com/vosk/) (Kaldi) | Streaming speech-to-text via WebSocket |
| **TTS** | [Piper](https://github.com/OHF-Voice/piper1-gpl) | Neural text-to-speech (local, fast) |
| **IVR** | Custom state machine | Dialogue flow, intents, responses |
| **Orchestrator** | FastAPI + WebSocket | Connects ASR → IVR → TTS |

## Quick Start

```bash
# Build and run
docker compose up --build

# Services
# - ASR (Vosk):  ws://localhost:2700
# - Voice Agent: http://localhost:8000
```

## API

### Health
```bash
curl http://localhost:8000/health
```

### TTS (text to speech)
```bash
curl -X POST "http://localhost:8000/tts?text=Hello%20world" -o output.wav
```

### WebSocket voice conversation
Connect to `ws://localhost:8000/ws/voice`:

**Send text:**
```json
{"text": "Hello"}
```

**Send audio (16kHz, 16-bit mono PCM, base64):**
```json
{"audio": "<base64-encoded-pcm>"}
```
Then `{"eof": true}` when done.

**Receive:**
```json
{"text": "Hello! How can I help you?"}
{"audio": "<base64-wav>", "format": "wav"}
```

## Project Structure

```
voiceagent/
├── docker-compose.yml   # ASR + Voice Agent services
├── Dockerfile           # Voice Agent image (TTS + IVR + API)
├── requirements.txt
├── app/
│   ├── main.py          # FastAPI app, WebSocket handler
│   ├── config.py
│   ├── asr/             # Vosk WebSocket client
│   ├── tts/             # Piper neural TTS
│   └── ivr/             # Conversational IVR logic
├── models/piper/        # Piper voice models (downloaded in image)
└── scripts/
    └── download_voice.py
```

## Customization

- **ASR language**: Use a different Vosk image (e.g. `alphacep/kaldi-cn` for Chinese)
- **TTS voice**: Download more voices from [HuggingFace](https://huggingface.co/rhasspy/piper-voices), place in `models/piper/`
- **IVR logic**: Edit `app/ivr/service.py` to add intents or connect to an LLM

## Requirements

- Docker & Docker Compose
- ~2GB RAM for ASR model
- Audio input: 16kHz, 16-bit mono PCM for Vosk
