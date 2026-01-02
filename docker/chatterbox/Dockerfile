FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y build-essential git && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir chatterbox-tts flask

RUN echo 'from flask import Flask, request, Response\n\
from chatterbox.tts import ChatterboxTTS\n\
import torch, struct, io, numpy as np\n\
app = Flask(__name__)\n\
print("Loading Chatterbox...")\n\
device = "cuda" if torch.cuda.is_available() else "cpu"\n\
tts = ChatterboxTTS.from_pretrained(device=device)\n\
print(f"Ready! Sample rate: {tts.sr}")\n\
@app.route("/health")\n\
def health(): return {"status": "ok"}\n\
@app.route("/tts", methods=["POST"])\n\
def speak():\n\
    text = request.json.get("text", "")\n\
    audio = tts.generate(text, temperature=0.8, repetition_penalty=1.2)\n\
    # FIX: Squeeze the batch dimension!\n\
    audio_np = audio.squeeze().cpu().numpy() if torch.is_tensor(audio) else audio\n\
    print(f"Generated audio shape: {audio_np.shape}, samples: {len(audio_np)}")\n\
    # Create WAV\n\
    buf = io.BytesIO()\n\
    buf.write(b"RIFF")\n\
    buf.write(struct.pack("<I", 36 + len(audio_np) * 2))\n\
    buf.write(b"WAVE")\n\
    buf.write(b"fmt ")\n\
    buf.write(struct.pack("<IHHIIHH", 16, 1, 1, int(tts.sr), int(tts.sr)*2, 2, 16))\n\
    buf.write(b"data")\n\
    buf.write(struct.pack("<I", len(audio_np) * 2))\n\
    audio_int16 = (audio_np * 32767).astype(np.int16)\n\
    buf.write(audio_int16.tobytes())\n\
    return Response(buf.getvalue(), mimetype="audio/wav")\n\
if __name__ == "__main__":\n\
    app.run(host="0.0.0.0", port=5500)' > server.py

EXPOSE 5500
CMD ["python", "server.py"]
