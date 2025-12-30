"""
Command-Line Interface for managing ARCHER voice authentication profiles.

This tool allows for enrolling new users, listing existing users, and
deleting user profiles.

Usage:
    python scripts/enroll_voice.py list
    python scripts/enroll_voice.py enroll <user_id>
    python scripts/enroll_voice.py delete <user_id>

Dependencies:
    - sounddevice: For audio recording from a microphone.
                   Install with: pip install sounddevice
"""

import argparse
import sys
import numpy as np
from pathlib import Path

# Add project root to sys.path to allow imports from src
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.voice.voice_auth import VoiceAuthenticator, NUM_ENROLLMENT_SAMPLES, EXPECTED_SAMPLE_RATE

try:
    import sounddevice as sd
except ImportError:
    print("Error: The 'sounddevice' library is required for recording audio.")
    print("Please install it using: pip install sounddevice")
    sys.exit(1)

# --- Configuration ---
RECORD_DURATION_S = 4
CHANNELS = 1 # Mono

def record_audio_sample(prompt: str) -> np.ndarray:
    """Records a single audio sample from the default microphone."""
    print(prompt)
    input("Press Enter to start recording...")
    print("Recording...")
    
    audio_data = sd.rec(
        int(RECORD_DURATION_S * EXPECTED_SAMPLE_RATE),
        samplerate=EXPECTED_SAMPLE_RATE,
        channels=CHANNELS,
        dtype='float32'
    )
    sd.wait() # Wait for recording to finish
    
    print(f"Recording complete. ({len(audio_data) / EXPECTED_SAMPLE_RATE:.1f}s captured)\n")
    return audio_data.flatten()

def enroll_flow(args):
    """Handles the user enrollment command."""
    user_id = args.user_id
    print(f"--- Starting Enrollment for User: {user_id} ---")
    print(f"You will be asked to record {NUM_ENROLLMENT_SAMPLES} short voice samples.")
    print("Please speak clearly in a quiet environment.")
    print("-" * 20)

    authenticator = VoiceAuthenticator()
    
    if user_id in authenticator.list_enrolled_users():
        confirm = input(
            f"WARNING: A profile for '{user_id}' already exists. "
            "Do you want to overwrite it? (y/n): "
        ).lower()
        if confirm != 'y':
            print("Enrollment cancelled.")
            return

    samples = []
    phrases = [
        "Say: 'The quick brown fox jumps over the lazy dog.'",
        "Say: 'Never underestimate the power of a good book.'",
        "Say: 'Archer, activate security protocol alpha.'",
    ]
    for i in range(NUM_ENROLLMENT_SAMPLES):
        sample = record_audio_sample(f"Sample {i+1}/{NUM_ENROLLMENT_SAMPLES} | {phrases[i]}")
        samples.append(sample)
    
    print("Processing samples and creating voice profile...")
    try:
        success = authenticator.enroll_user(user_id, samples)
        if success:
            print(f"\n✅ Enrollment successful for user '{user_id}'.")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")
        print("   Please check logs/voice_auth.log for more details.")

def list_flow(args):
    """Handles the list users command."""
    authenticator = VoiceAuthenticator()
    users = authenticator.list_enrolled_users()
    if not users:
        print("No users are currently enrolled.")
    else:
        print("--- Enrolled Users ---")
        for user in sorted(users):
            print(f"- {user}")

def delete_flow(args):
    """Handles the delete user command."""
    user_id = args.user_id
    authenticator = VoiceAuthenticator()
    
    if user_id not in authenticator.list_enrolled_users():
        print(f"Error: No profile found for user '{user_id}'.")
        return
        
    confirm = input(f"Are you sure you want to delete the profile for '{user_id}'? (y/n): ").lower()
    if confirm == 'y':
        if authenticator.delete_user(user_id):
            print(f"Successfully deleted profile for '{user_id}'.")
        else:
            print(f"Failed to delete profile for '{user_id}'. Check logs for details.")
    else:
        print("Deletion cancelled.")

def main():
    """Main function to parse arguments and dispatch commands."""
    parser = argparse.ArgumentParser(description="ARCHER Voice Enrollment CLI")
    subparsers = parser.add_subparsers(dest='command', required=True, help='Available commands')

    parser_enroll = subparsers.add_parser('enroll', help='Enroll a new user.')
    parser_enroll.add_argument('user_id', type=str, help='The unique ID for the user to enroll.')
    parser_enroll.set_defaults(func=enroll_flow)

    parser_list = subparsers.add_parser('list', help='List all enrolled users.')
    parser_list.set_defaults(func=list_flow)

    parser_delete = subparsers.add_parser('delete', help='Delete an existing user profile.')
    parser_delete.add_argument('user_id', type=str, help='The ID of the user to delete.')
    parser_delete.set_defaults(func=delete_flow)

    if len(sys.argv) == 1:
        parser.print_help(sys.stderr)
        sys.exit(1)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()