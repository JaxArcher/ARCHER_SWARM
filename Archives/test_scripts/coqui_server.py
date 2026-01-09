#!/usr/bin/env python3
"""
Coqui TTS Server
Flask API server for Coqui TTS engine
"""

from flask import Flask, request, jsonify, send_file
import io
import tempfile
import os
from TTS.api import TTS

app = Flask(__name__)

# Initialize TTS with default model
tts = None


def get_tts():
    global tts
    if tts is None:
        try:
            # Use a lightweight model that's good for English
            tts = TTS("tts_models/en/ljspeech/tacotron2-DDC_ph")
            print("✅ Coqui TTS initialized successfully")
        except Exception as e:
            print(f"❌ Failed to initialize Coqui TTS: {e}")
            raise
    return tts


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "engine": "coqui-tts"})


@app.route("/synthesize", methods=["POST"])
def synthesize():
    try:
        data = request.get_json()
        if not data or "text" not in data:
            return jsonify({"error": "Missing 'text' field"}), 400

        text = data["text"]
        voice = data.get("voice", "tts_models/en/ljspeech/tacotron2-DDC_ph")

        print(f"🎵 Synthesizing: '{text[:50]}...'")

        # Get TTS instance
        tts_engine = get_tts()

        # Generate audio
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            temp_path = temp_file.name

        # Synthesize to file
        tts_engine.tts_to_file(text=text, file_path=temp_path)

        # Return audio file
        return send_file(
            temp_path,
            mimetype="audio/wav",
            as_attachment=True,
            download_name="coqui_output.wav",
        )

    except Exception as e:
        print(f"❌ Synthesis error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/voices", methods=["GET"])
def list_voices():
    """List available voices/models"""
    try:
        # Return some common English voices
        voices = [
            "tts_models/en/ljspeech/tacotron2-DDC_ph",
            "tts_models/en/ljspeech/tacotron2-DDC",
            "tts_models/en/ljspeech/glow-tts",
            "tts_models/en/ljspeech/speedy-speech",
        ]
        return jsonify({"voices": voices})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("🎵 Starting Coqui TTS Server on port 5002...")
    app.run(host="0.0.0.0", port=5002, debug=False)
