import sys
import os
import sounddevice as sd
import wave
import time

# Add src to path to import our modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from voice.config import SAMPLE_RATE, VOICE_PROFILE_PATH
from voice.voice_auth import VoiceAuthenticator

# --- Configuration ---
NUM_SAMPLES = 5
RECORD_SECONDS = 4
TEMP_DIR = "temp_enrollment_audio"

def record_sample(file_path: str):
    """Records an audio sample from the microphone and saves it to a WAV file."""
    print(f"\nRecording for {RECORD_SECONDS} seconds...")
    print("Please say a few sentences clearly, for example: 'The quick brown fox jumps over the lazy dog.'")
    
    for i in range(3, 0, -1):
        print(f"{i}...", end='', flush=True)
        time.sleep(1)
    print(" SPEAK NOW ")

    recording = sd.rec(int(RECORD_SECONDS * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
    sd.wait()
    print("Recording complete.")

    with wave.open(file_path, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2) # 16-bit PCM
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(recording.tobytes())

def main():
    """Main enrollment script."""
    print("--- ARCHER Voice Enrollment ---")
    print(f"This script will guide you through creating a voice profile.")
    
    if os.path.exists(VOICE_PROFILE_PATH):
        overwrite = input(f"An existing profile was found at '{VOICE_PROFILE_PATH}'. Overwrite? (y/n): ").lower()
        if overwrite != 'y':
            print("Enrollment cancelled.")
            return

    os.makedirs(TEMP_DIR, exist_ok=True)
    audio_files = []

    try:
        for i in range(NUM_SAMPLES):
            print(f"\n--- Sample {i+1}/{NUM_SAMPLES} ---")
            file_path = os.path.join(TEMP_DIR, f"enrollment_sample_{i+1}.wav")
            record_sample(file_path)
            audio_files.append(file_path)

        print("\nAll samples recorded. Processing voice profile...")
        authenticator = VoiceAuthenticator()
        authenticator.enroll_from_files(audio_files, VOICE_PROFILE_PATH)
        print("\nEnrollment successful!")
        print(f"Your voice profile has been saved to: {VOICE_PROFILE_PATH}")
        print("You may now run the main application.")

    except Exception as e:
        print(f"\nAn error occurred during enrollment: {e}")
        print("Please check your configuration and ensure all dependencies are installed correctly.")
    finally:
        print("Cleaning up temporary audio files...")
        for file in audio_files:
            if os.path.exists(file):
                os.remove(file)
        if os.path.exists(TEMP_DIR) and not os.listdir(TEMP_DIR):
            os.rmdir(TEMP_DIR)

if __name__ == "__main__":
    main()