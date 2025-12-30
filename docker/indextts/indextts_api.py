"""
IndexTTS API Service
FastAPI-based REST API for IndexTTS text-to-speech synthesis
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import logging
import tempfile
from pathlib import Path
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="IndexTTS API Service", version="1.0.0")

# TTS model will be loaded when available
tts_model = None


class TTSRequest(BaseModel):
    text: str
    voice: str = "examples/voice_01.wav"
    speed: float = 1.0
    pitch: float = 0.0


class TTSResponse(BaseModel):
    status: str
    message: str
    audio_url: str = None


def load_tts_model():
    """Load IndexTTS model on startup."""
    global tts_model
    try:
        from indextts.infer_v2 import IndexTTS2

        logger.info("Loading IndexTTS model...")

        # Check if model files exist
        checkpoints_dir = Path("checkpoints")
        if not checkpoints_dir.exists():
            logger.warning("Checkpoints directory not found - model not loaded")
            return

        # Initialize model
        tts_model = IndexTTS2(
            cfg_path=str(checkpoints_dir / "config.yaml"),
            model_dir=str(checkpoints_dir),
            device="cuda:0" if os.environ.get("CUDA_VISIBLE_DEVICES") else "cpu",
            use_fp16=True,
        )

        logger.info("IndexTTS model loaded successfully")
    except Exception as e:
        logger.error(f"Failed to load IndexTTS model: {e}")
        tts_model = None


@app.on_event("startup")
async def startup_event():
    """Load TTS model on startup."""
    load_tts_model()


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy" if tts_model else "degraded",
        "engine": "indextts",
        "device": "cuda:0" if os.environ.get("CUDA_VISIBLE_DEVICES") else "cpu",
        "model_loaded": tts_model is not None,
    }


@app.post("/api/tts")
async def generate_tts(request: TTSRequest, background_tasks: BackgroundTasks):
    """Generate speech from text using IndexTTS."""
    if tts_model is None:
        raise HTTPException(
            status_code=503,
            detail="TTS model not loaded. Check model files and try again.",
        )

    try:
        # Create temporary file for audio output
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            output_path = temp_file.name

        # Generate speech
        logger.info(f"Generating TTS for text: {request.text[:50]}...")

        tts_model.infer(
            spk_audio_prompt=request.voice,
            text=request.text,
            output_path=output_path,
            speed=request.speed,
            pitch=request.pitch,
        )

        # Clean up file after response
        def cleanup_file():
            try:
                os.unlink(output_path)
            except:
                pass

        background_tasks.add_task(cleanup_file)

        # Return audio file
        return FileResponse(
            output_path, media_type="audio/wav", filename="generated_speech.wav"
        )

    except Exception as e:
        logger.error(f"TTS generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/voices")
async def list_voices():
    """List available voice prompts."""
    try:
        voices_dir = Path("examples")
        if not voices_dir.exists():
            return {"voices": []}

        voices = []
        for wav_file in voices_dir.glob("*.wav"):
            voices.append(
                {
                    "name": wav_file.stem,
                    "path": str(wav_file),
                    "size": wav_file.stat().st_size,
                }
            )

        return {"voices": voices}
    except Exception as e:
        logger.error(f"Failed to list voices: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="IndexTTS API Service")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=7861, help="Port to bind to")
    parser.add_argument("--device", default="cuda:0", help="Device to use")

    args = parser.parse_args()

    # Set device
    os.environ["CUDA_VISIBLE_DEVICES"] = (
        args.device.replace("cuda:", "") if "cuda" in args.device else ""
    )

    logger.info(f"Starting IndexTTS API service on {args.host}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port)
