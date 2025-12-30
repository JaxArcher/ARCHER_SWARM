#!/usr/bin/env python3
import os
import sys
import argparse
import google.generativeai as genai
from anthropic import Anthropic
from openai import OpenAI
from pathlib import Path
from dotenv import load_dotenv

# Load Environment Variables
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

# --- PERSONAS ---
PERSONAS = {
    "Dev-A1": "You are Dev-A1 (Voice). Modular, Defensive Python. Uses Gemini.",
    "Dev-A2": "You are Dev-A2 (Voice). Low-Latency Optimization. Uses Gemini.",
    "Dev-B1": "You are Dev-B1 (Vision). OpenCV/MediaPipe Specialist. Uses OpenAI.",
    "Dev-B2": "You are Dev-B2 (Vision). Integration & Events. Uses OpenAI.",
    "Argus":  "You are Argus (Auditor). Critical Review. Uses Claude (or Gemini fallback).",
    "Vesta":  "You are Vesta (QC). Test Suites. Uses Gemini."
}

def get_gemini_response(prompt, model_name="gemini-2.5-pro"):
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key: raise ValueError("Missing GOOGLE_API_KEY")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)
    return model.generate_content(prompt).text

def get_openai_response(prompt, model_name="gpt-4o"):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key: raise ValueError("Missing OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model_name,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )
    return response.choices[0].message.content

def get_claude_response(prompt, model_name="claude-3-5-sonnet-20240620"):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key: raise ValueError("Missing ANTHROPIC_API_KEY")
    client = Anthropic(api_key=api_key)
    message = client.messages.create(
        model=model_name,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text

def read_file(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except Exception as e:
        print(f"❌ Error reading {path}: {e}")
        sys.exit(1)

def generate_solution(agent, task_path, context_paths, output_path):
    print(f"🤖 {agent} is working on {task_path}...", end=" ")
    
    task_content = read_file(task_path)
    context_content = "\n\n".join([f"--- {p} ---\n{read_file(p)}" for p in context_paths])
    
    prompt = f"""
    {PERSONAS.get(agent, "You are an expert AI.")}

    # CONTEXT
    {context_content}

    # TASK
    {task_content}
    
    # INSTRUCTION
    Output only the requested content in clean Markdown.
    """

    try:
        # --- ROUTING LOGIC ---
        if agent in ["Dev-B1", "Dev-B2"]:
            print("(Using OpenAI)...")
            response_text = get_openai_response(prompt)
        elif agent == "Argus":
            print("(Using Claude)...")
            try:
                response_text = get_claude_response(prompt)
            except Exception:
                print("(Claude failed, failing over to Gemini)...")
                response_text = get_gemini_response(prompt)
        else:
            print("(Using Gemini)...")
            response_text = get_gemini_response(prompt)
            
        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(response_text, encoding="utf-8")
        print(f"✅ Output saved to: {output_path}")
        
    except Exception as e:
        print(f"\n❌ Error running agent {agent}: {e}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", required=True, choices=PERSONAS.keys())
    parser.add_argument("--task", required=True, help="Task Spec file")
    parser.add_argument("--context", nargs="*", default=["README.md"], help="Context files")
    parser.add_argument("--output", required=True, help="Output file")
    args = parser.parse_args()

    generate_solution(args.agent, args.task, args.context, args.output)

if __name__ == "__main__":
    main()
