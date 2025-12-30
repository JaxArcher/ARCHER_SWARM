import json
import os

def fix_t004():
    state_path = "project_state.json"
    if not os.path.exists(state_path):
        print("❌ No state file found.")
        return

    with open(state_path, "r") as f:
        data = json.load(f)

    if "T004" not in data.get("tasks", {}):
        print("🔧 Patching T004 (Vision) into database...")
        data.setdefault("tasks", {})["T004"] = {
            "title": "Passive Observation Pipeline",
            "phase": 2,
            "status": "in_progress",
            "assigned_to": ["Dev-B1", "Dev-B2"],
            "files": {"spec": "tasks/backlog/T004_orion_spec.md"}
        }
        
        with open(state_path, "w") as f:
            json.dump(data, f, indent=2)
        print("✅ T004 registered as IN_PROGRESS.")
    else:
        print("✅ T004 already exists.")

if __name__ == "__main__":
    fix_t004()
