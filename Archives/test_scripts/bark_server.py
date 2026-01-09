#!/usr/bin/env python3
"""
Bark TTS Server
Flask API server for Bark TTS engine
"""

from flask import Flask, request, jsonify, send_file
import io
import tempfile
import os
import numpy as np
from scipy.io.wavfile import write as write_wav

app = Flask(__name__)

# Initialize Bark TTS
bark_available = False
try:
    from bark import generate_audio, preload_models

    # Preload models for better performance
    preload_models()
    bark_available = True
    print("✅ Bark TTS initialized successfully")
except ImportError:
    print(
        "⚠️ Bark TTS not available - install with: pip install git+https://github.com/suno-ai/bark.git"
    )


@app.route("/health", methods=["GET"])
def health():
    return jsonify(
        {
            "status": "healthy" if bark_available else "limited",
            "engine": "bark-tts",
            "available": bark_available,
        }
    )


@app.route("/synthesize", methods=["POST"])
def synthesize():
    if not bark_available:
        return jsonify({"error": "Bark TTS not available"}), 503

    try:
        data = request.get_json()
        if not data or "text" not in data:
            return jsonify({"error": "Missing 'text' field"}), 400

        text = data["text"]
        voice = data.get("voice", "v2/en_speaker_6")  # Default English voice

        print(f"🎵 Bark synthesizing: '{text[:50]}...'")

        # Generate audio using Bark
        audio_array = generate_audio(text, history_prompt=voice)

        # Convert to WAV format
        sample_rate = 24000  # Bark default sample rate
        audio_int16 = (audio_array * 32767).astype(np.int16)

        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            write_wav(temp_file.name, sample_rate, audio_int16)
            temp_path = temp_file.name

        # Return audio file
        return send_file(
            temp_path,
            mimetype="audio/wav",
            as_attachment=True,
            download_name="bark_output.wav",
        )

    except Exception as e:
        print(f"❌ Bark synthesis error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/voices", methods=["GET"])
def list_voices():
    """List available Bark voices"""
    try:
        voices = [
            "v2/en_speaker_0",
            "v2/en_speaker_1",
            "v2/en_speaker_2",
            "v2/en_speaker_3",
            "v2/en_speaker_4",
            "v2/en_speaker_5",
            "v2/en_speaker_6",
            "v2/en_speaker_7",
            "v2/en_speaker_8",
            "v2/en_speaker_9",
        ]
        return jsonify({"voices": voices})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("🎵 Starting Bark TTS Server on port 5003...")
    app.run(host="0.0.0.0", port=5003, debug=False)
