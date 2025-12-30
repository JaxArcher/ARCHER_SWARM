import subprocess
import sys
import os
from pathlib import Path

# Maximum retries to prevent infinite loops
MAX_RETRIES = 3

def run_command(cmd):
    """Runs a shell command and captures output."""
    print(f"🔄 RUNNING: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr

def request_fix(error_log, file_context):
    """Asks Dev-A1 to generate a fix for the specific error."""
    print("🚑 CRASH DETECTED. Requesting Auto-Fix from Dev-A1...")
    
    task_path = "tasks/in_progress/auto_fix_task.md"
    with open(task_path, "w") as f:
        f.write(f"# BUG REPORT\n\n**Error Log:**\n```\n{error_log}\n```\n\n")
        f.write(f"**Context File:** {file_context}\n\n")
        f.write("**INSTRUCTION:** Fix the code in the context file to resolve the error. Output the FULL corrected file content.")

    # Trigger the Agent Runner
    fix_output_path = f"tasks/in_progress/fixed_{os.path.basename(file_context)}"
    runner_cmd = f"python scripts/agent_runner.py --agent Dev-A1 --task {task_path} --context {file_context} --output {fix_output_path}"
    
    code, out, err = run_command(runner_cmd)
    if code != 0:
        print(f"❌ Fixer Agent Failed: {err}")
        return None
        
    return fix_output_path

def apply_fix(fix_path, target_path):
    """Extracts code blocks from the fix and overwrites the target."""
    if not os.path.exists(fix_path):
        return False
    
    # Extract code block logic (simplified)
    content = Path(fix_path).read_text(encoding="utf-8")
    import re
    # Regex to grab code inside ```python ... ``` blocks
    match = re.search(r"```(?:python)?\n(.*?)```", content, re.DOTALL)
    
    if match:
        new_code = match.group(1)
        Path(target_path).write_text(new_code, encoding="utf-8")
        print(f"✅ Patch applied to {target_path}")
        return True
    else:
        # Fallback: assume the whole file is code if no blocks found
        Path(target_path).write_text(content, encoding="utf-8")
        print(f"⚠️ No code blocks found, overwriting {target_path} with full content.")
        return True

def main():
    target_script = "src/main.py"  # The entry point we want to run
    context_file = "scripts/fix_wakeword.py" # The file currently failing
    
    # Special override for the current issue
    if "fix_wakeword.py" in sys.argv:
        target_cmd = "python scripts/fix_wakeword.py"
        context_file = "scripts/fix_wakeword.py"
    else:
        target_cmd = f"python {target_script}"
        context_file = "src/main.py" # Default context

    for attempt in range(MAX_RETRIES):
        print(f"\n--- ATTEMPT {attempt + 1}/{MAX_RETRIES} ---")
        code, out, err = run_command(target_cmd)
        
        if code == 0:
            print(out)
            print(f"\n🎉 SUCCESS! System ran cleanly.")
            return
        
        print(f"💥 FAILED. Error fragment:\n{err[-500:]}...") # Show last 500 chars
        
        # Invoke the fixer loop
        fix_path = request_fix(err, context_file)
        if not fix_path:
            break
            
        if not apply_fix(fix_path, context_file):
            print("❌ Could not apply fix.")
            break
            
    print("\n❌ Auto-Fix exhausted retries. Manual intervention required.")

if __name__ == "__main__":
    main()
