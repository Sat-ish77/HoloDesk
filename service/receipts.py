"""
What was done, and the proof: one line per task in data/receipts.jsonl.

{"id", "at", "task", "source", "seconds", "waited", "cost", "calls", "result", "approval",
 "steps": ["open_app ok"], "filled": {...}, "proof": [picture paths], "said": "..."}
"""

from __future__ import annotations

import json
import threading
import time
from datetime import datetime
from pathlib import Path

from brain.memory import redact_obj

DATA = Path(__file__).resolve().parent.parent / "data"
FILE, PICTURES = DATA / "receipts.jsonl", DATA / "receipts"
KEEP_PICTURES = 300
_lock = threading.Lock()


def write(**row) -> dict:
    row = redact_obj({"at": f"{datetime.now():%Y-%m-%d %H:%M:%S}", **row})
    with _lock:
        FILE.parent.mkdir(parents=True, exist_ok=True)
        with FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def last(n: int = 5) -> list[dict]:
    try:
        return [json.loads(line) for line in FILE.read_text(encoding="utf-8").splitlines()[-n:]]
    except FileNotFoundError:
        return []


def picture(name: str) -> Path:
    """Where a proof picture goes. The oldest make room."""
    PICTURES.mkdir(parents=True, exist_ok=True)
    old = sorted(PICTURES.glob("*.jpg"), key=lambda p: p.stat().st_mtime)
    for p in old[:max(0, len(old) - KEEP_PICTURES)]:
        p.unlink(missing_ok=True)
    return PICTURES / f"{time.strftime('%Y%m%d_%H%M%S')}_{name}.jpg"


def screen(name: str) -> str:
    """A small picture of the screen, or '' when something private is in front."""
    try:
        import pyautogui
        from brain.tools.desktop import _private_window_open
        if _private_window_open():
            return ""
        shot = pyautogui.screenshot().convert("RGB")
        shot.thumbnail((1280, 1280))
        shot.save(path := picture(name), quality=70)
        return str(path)
    except Exception:                   # a locked screen can't be pictured
        return ""


def text(row: dict) -> str:
    out = [f"🧾 #{row.get('id')} {row.get('task')}", f"{row['at']}, {row.get('seconds', 0):.1f} s"
           + (f" after waiting {row['waited']:.0f} s" if row.get("waited", 0) >= 1 else "") + f", {row.get('cost') or 'free'}",
           f"Result: {row.get('result')}", f"Approval: {row.get('approval') or 'not needed'}"]
    if row.get("steps"):
        out.append("Steps: " + ", ".join(row["steps"][:12]))
    if row.get("filled"):
        out.append("Filled: " + ", ".join(list(row["filled"])[:15]))
    if row.get("proof"):
        out.append(f"{len(row['proof'])} proof picture(s)")
    return "\n".join(out)
