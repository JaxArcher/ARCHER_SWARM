import json
import os

def fix_t005():
    state_path = "project_state.json"
    if not os.path.exists(state_path):
        print("❌ No state file found.")
        return

    with open(state_path, "r") as f:
        data = json.load(f)

    if "T005" not in data.get("tasks", {}):
        print("🔧 Patching T005 into database...")
        data.setdefault("tasks", {})["T005"] = {
            "title": "Streaming TTS & Fillers",
            "phase": 1,
            "status": "done",
            "assigned_to": ["Dev-A1", "Dev-A2"],
            "files": {"spec": "tasks/done/T005_orion_spec.md"}
        }
        
        with open(state_path, "w") as f:
            json.dump(data, f, indent=2)
        print("✅ T005 registered as DONE.")
    else:
        print("✅ T005 already exists.")

if __name__ == "__main__":
    fix_t005()
