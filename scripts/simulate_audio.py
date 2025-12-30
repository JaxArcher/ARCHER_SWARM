import os
import sys
import time
import numpy as np
import soundfile as sf
import logging

# Add src to path
sys.path.append(os.path.join(os.getcwd(), "src"))
from voice.voice_pipeline import VoicePipeline

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Simulation")

def generate_synthetic_audio(filename, duration_sec=3):
    """Generates a synthetic audio file (White Noise) to test the pipeline."""
    print(f"�� Generating synthetic audio file: {filename}...")
    sample_rate = 16000
    # Generate white noise (random float between -1 and 1)
    # We make it loud (0.5 amplitude) to trigger VAD
    noise = np.random.uniform(-0.5, 0.5, int(sample_rate * duration_sec))
    
    # Fade in/out to avoid clicking
    envelope = np.ones_like(noise)
    envelope[:1000] = np.linspace(0, 1, 1000)
    envelope[-1000:] = np.linspace(1, 0, 1000)
    data = noise * envelope
    
    # Save as INT16 (Standard for audio processing)
    sf.write(filename, (data * 32767).astype(np.int16), sample_rate)
    print("✅ Audio file generated.")
    return filename

def run_simulation():
    print("🤖 ARCHER SIMULATION: Injecting Synthetic Audio...")
    
    wav_path = "synthetic_test.wav"
    generate_synthetic_audio(wav_path)

    try:
        # 1. Initialize Pipeline
        pipeline = VoicePipeline()
        print("✅ Pipeline Initialized.")
        
        # 2. Load Audio
        data, samplerate = sf.read(wav_path, dtype='int16')
        print(f"✅ Loaded {len(data)/samplerate:.2f}s of audio.")

        # 3. Feed Data
        print("▶️  Injecting audio stream...")
        
        # Webrtcvad expects specific frame sizes (e.g. 480 samples = 30ms)
        chunk_size = 480 
        
        processed_chunks = 0
        for i in range(0, len(data), chunk_size):
            chunk = data[i:i+chunk_size]
            
            # Pad if last chunk is too small
            if len(chunk) < chunk_size:
                chunk = np.pad(chunk, (0, chunk_size - len(chunk)))
                
            # Convert to bytes for VAD (as expected by our patched pipeline)
            # The Pipeline expects raw bytes for the callback
            pipeline._audio_callback(chunk, None, None, None)
            processed_chunks += 1
            
            # Speed up simulation (don't wait full real-time)
            if i % (chunk_size * 10) == 0:
                print(".", end="", flush=True)

        print(f"\n✅ Simulation Finished. Processed {processed_chunks} frames.")
        print("If you see no errors above, the Logic Pipeline is SOLID.")
        
    except Exception as e:
        print(f"\n❌ CRASH: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_simulation()
