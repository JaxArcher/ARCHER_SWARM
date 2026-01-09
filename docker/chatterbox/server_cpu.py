from flask import Flask, request, Response
from chatterbox.tts import ChatterboxTTS
import torch, struct, io, numpy as np

app = Flask(__name__)
print("Loading Chatterbox...")
device = "cpu"  # Force CPU mode
print(f"Using device: {device}")
tts = ChatterboxTTS.from_pretrained(device=device)
print(f"Ready! Sample rate: {tts.sr}")

@app.route("/health")
def health():
    return {"status": "ok"}

@app.route("/tts", methods=["POST"])
def speak():
    text = request.json.get("text", "")
    audio = tts.generate(text, temperature=0.8, repetition_penalty=1.2)
    # FIX: Squeeze the batch dimension!
    audio_np = audio.squeeze().cpu().numpy() if torch.is_tensor(audio) else audio
    print(f"Generated audio shape: {audio_np.shape}, samples: {len(audio_np)}")
    # Create WAV
    buf = io.BytesIO()
    buf.write(b"RIFF")
    buf.write(struct.pack("<I", 36 + len(audio_np) * 2))
    buf.write(b"WAVE")
    buf.write(b"fmt ")
    buf.write(struct.pack("<IHHIIHH", 16, 1, 1, int(tts.sr), int(tts.sr)*2, 2, 16))
    buf.write(b"data")
    buf.write(struct.pack("<I", len(audio_np) * 2))
    audio_int16 = (audio_np * 32767).astype(np.int16)
    buf.write(audio_int16.tobytes())
    return Response(buf.getvalue(), mimetype="audio/wav")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5500)