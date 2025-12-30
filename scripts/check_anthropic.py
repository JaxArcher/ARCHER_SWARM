import os
from dotenv import load_dotenv
from anthropic import Anthropic
from pathlib import Path

# Load .env
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

key = os.getenv("ANTHROPIC_API_KEY")
if not key:
    print("❌ No ANTHROPIC_API_KEY found in .env")
    exit()

print(f"🔑 Key loaded: {key[:10]}... (Length: {len(key)})")
if " " in key:
    print("⚠️ WARNING: Key contains spaces! Check your .env file.")

client = Anthropic(api_key=key)

# The definitive list of model IDs
models_to_test = [
    "claude-3-5-sonnet-20241022", # Newest Sonnet
    "claude-3-5-sonnet-20240620", # Original Sonnet 3.5
    "claude-3-5-sonnet-latest",   # Alias
    "claude-3-sonnet-20240229",   # Old Sonnet 3.0
    "claude-3-opus-20240229",     # Opus
    "claude-3-haiku-20240307"     # Haiku (Cheap/Fast)
]

print("\n🔎 Probing Anthropic API...")

for m in models_to_test:
    try:
        print(f"  👉 Testing {m:<30} ... ", end="", flush=True)
        client.messages.create(
            model=m, 
            max_tokens=5, 
            messages=[{"role": "user", "content": "Test"}]
        )
        print("✅ ACCESS GRANTED")
    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg:
            print("❌ 404 (Not Found / No Access)")
        elif "400" in error_msg:
            print("⚠️ 400 (Bad Request / Credit Issue)")
        elif "401" in error_msg:
            print("⛔ 401 (Invalid Key)")
        else:
            print(f"❌ Error: {e}")