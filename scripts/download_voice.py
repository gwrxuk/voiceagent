#!/usr/bin/env python3
"""Download a Piper voice model for TTS."""
import subprocess
import sys
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent.parent / "models" / "piper"
VOICE = "en_US-lessac-medium"


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(
            [sys.executable, "-m", "piper.download_voices", VOICE],
            check=True,
            cwd=str(MODEL_DIR),
        )
        print(f"Voice downloaded to {MODEL_DIR}")
    except subprocess.CalledProcessError as e:
        print(f"Download failed: {e}")
        print("Fallback: download manually from https://huggingface.co/rhasspy/piper-voices")
        sys.exit(1)


if __name__ == "__main__":
    main()
