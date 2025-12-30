import os
import requests
import sys

def fix_wakeword():
    print("🤖 MANUAL FIXER: Downloading Wake Word Model...")

    # 1. Define path
    models_dir = os.path.join(os.getcwd(), "models")
    os.makedirs(models_dir, exist_ok=True)
    
    # Official openWakeWord release URL for Alexa model
    model_name = "alexa_v0.1.onnx"
    url = f"https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/{model_name}"
    output_path = os.path.join(models_dir, model_name)

    # 2. Download
    if not os.path.exists(output_path):
        print(f"⬇️  Downloading {model_name} from GitHub...")
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status()
            with open(output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print("✅ Download complete.")
        except Exception as e:
            print(f"❌ Download failed: {e}")
            sys.exit(1)
    else:
        print("ℹ️  Model already exists.")

    # 3. Print Config
    print("-" * 60)
    print(f"✅ SUCCESS: Model available at: {output_path}")
    print("-" * 60)
    print("ACTION REQUIRED: Copy this line into your .env file:")
    print(f"WAKE_WORD_MODEL_PATHS={output_path}")
    print("-" * 60)

if __name__ == "__main__":
    fix_wakeword()
