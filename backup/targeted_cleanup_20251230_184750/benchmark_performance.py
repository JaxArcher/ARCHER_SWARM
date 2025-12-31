#!/usr/bin/env python3
"""
ARCHER Performance Benchmark Script

Measures latency for voice pipeline components.
"""

import time
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def benchmark_stt():
    """Benchmark STT latency."""
    try:
        from src.voice.stt import SpeechToText

        stt = SpeechToText()
        # Create dummy audio
        audio = np.random.rand(16000).astype(np.float32)  # 1 second

        start = time.time()
        result = stt.transcribe(audio)
        latency = (time.time() - start) * 1000
        logger.info(f"STT Latency: {latency:.1f}ms")
        return latency
    except Exception as e:
        logger.error(f"STT benchmark failed: {e}")
        return None


def benchmark_tts():
    """Benchmark TTS latency."""
    try:
        from src.voice.tts import TTSManager

        tts = TTSManager()
        text = "Hello, this is a test."

        start = time.time()
        tts.speak(text)
        latency = (time.time() - start) * 1000
        logger.info(f"TTS Latency: {latency:.1f}ms")
        return latency
    except Exception as e:
        logger.error(f"TTS benchmark failed: {e}")
        return None


def benchmark_voice_auth():
    """Benchmark voice auth latency."""
    try:
        from src.voice.voice_auth import VoiceAuthenticator

        auth = VoiceAuthenticator()
        # Create dummy audio
        audio = np.random.rand(16000).astype(np.float32)

        start = time.time()
        result = auth.authenticate(audio)
        latency = (time.time() - start) * 1000
        logger.info(f"Voice Auth Latency: {latency:.1f}ms")
        return latency
    except Exception as e:
        logger.error(f"Voice Auth benchmark failed: {e}")
        return None


if __name__ == "__main__":
    logger.info("Starting ARCHER Performance Benchmarks")

    stt_lat = benchmark_stt()
    tts_lat = benchmark_tts()
    auth_lat = benchmark_voice_auth()

    if stt_lat and tts_lat:
        total_lat = stt_lat + tts_lat
        logger.info(f"Total Voice Pipeline Latency: {total_lat:.1f}ms")
        if total_lat < 500:
            logger.info("✅ Target <500ms achieved")
        else:
            logger.warning("⚠️ Target <500ms not met")

    logger.info("Benchmarks complete")
