#!/usr/bin/env python
import argparse
import json
from pathlib import Path
from typing import Dict, Any, List

# Setup Paths
ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = ROOT / "project_state.json"
TASKS_DIR = ROOT / "tasks"
DIRS = [TASKS_DIR / "backlog", TASKS_DIR / "in_progress", TASKS_DIR / "done", ROOT / "audits", ROOT / "qc"]

def load_state() -> Dict[str, Any]:
    if not STATE_PATH.exists(): return {"current_phase": 1, "tasks": {}}
    with STATE_PATH.open("r", encoding="utf-8") as f: return json.load(f)

def save_state(state: Dict[str, Any]) -> None:
    with STATE_PATH.open("w", encoding="utf-8") as f: json.dump(state, f, indent=2)

def ensure_dirs() -> None:
    for d in DIRS: d.mkdir(parents=True, exist_ok=True)

def next_task_id(state: Dict[str, Any]) -> str:
    tasks = state.get("tasks", {})
    nums = [int(tid[1:]) for tid in tasks.keys() if tid.startswith("T") and tid[1:].isdigit()]
    return f"T{max(nums) + 1:03d}" if nums else "T001"

def cmd_init(args):
    ensure_dirs()
    if not STATE_PATH.exists(): save_state({"current_phase": 1, "tasks": {}})
    print("✅ Project initialized.")

def cmd_new_task(args):
    ensure_dirs()
    state = load_state()
    tid = next_task_id(state)
    filename = f"{tid}_orion_spec.md"
    path = DIRS[0] / filename # Backlog
    
    content = f"# {tid}: {args.title}\n\n## Phase {args.phase}\n\n## Description\n{args.description}\n\n```archer-control\naction: create_task\ntask_id: {tid}\nstatus: backlog\n```"
    path.write_text(content, encoding="utf-8")
    
    state.setdefault("tasks", {})[tid] = {
        "title": args.title, "phase": args.phase, "status": "backlog", 
        "assigned_to": [], "files": {"spec": str(path.relative_to(ROOT).as_posix())}
    }
    save_state(state)
    print(f"✅ Created Task {tid}: {path}")

def cmd_advance(args):
    state = load_state()
    if args.task not in state["tasks"]: return print(f"❌ Task {args.task} not found.")
    
    task = state["tasks"][args.task]
    task["status"] = args.status
    if args.assign: task["assigned_to"] = args.assign
    
    # Move file logic
    spec_path = ROOT / task["files"]["spec"]
    if spec_path.exists():
        dest = DIRS[0] if args.status == "backlog" else DIRS[2] if args.status == "done" else DIRS[1]
        new_path = dest / spec_path.name
        spec_path.replace(new_path)
        task["files"]["spec"] = str(new_path.relative_to(ROOT).as_posix())

    save_state(state)
    print(f"✅ Advanced {args.task} to {args.status}")

def cmd_status(args):
    state = load_state()
    print(f"\nARCHER Status (Phase {state.get('current_phase')})")
    print(f"{'ID':<6} {'Status':<15} {'Assignees':<20} {'Title'}")
    print("-" * 60)
    for tid, t in sorted(state.get("tasks", {}).items()):
        print(f"{tid:<6} {t['status']:<15} {', '.join(t.get('assigned_to', [])):<20} {t['title']}")

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(required=True)
    
    sub.add_parser("init").set_defaults(func=cmd_init)
    
    new = sub.add_parser("new-task")
    new.add_argument("--title", required=True)
    new.add_argument("--phase", type=int, required=True)
    new.add_argument("--description", default="")
    new.set_defaults(func=cmd_new_task)
    
    adv = sub.add_parser("advance")
    adv.add_argument("--task", required=True)
    adv.add_argument("--status", required=True, choices=["backlog", "in_progress", "awaiting_audit", "awaiting_qc", "done"])
    adv.add_argument("--assign", nargs="*")
    adv.set_defaults(func=cmd_advance)
    
    sub.add_parser("status").set_defaults(func=cmd_status)
    
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__": main()