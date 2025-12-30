import google.generativeai as genai
import os
from dotenv import load_dotenv
from pathlib import Path

# Load Env
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    print("❌ No API Key found in .env")
    exit()

genai.configure(api_key=API_KEY)

print("🔍 Checking available models for your API key...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f" - {m.name}")
except Exception as e:
    print(f"❌ Error listing models: {e}")