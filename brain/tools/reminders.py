"""Reminders. The daemon sends them to the phone when due (service/alerts.py);
one that fell due while the laptop was off is sent when it is back."""

from __future__ import annotations

import json
import threading
from datetime import datetime, timedelta
from pathlib import Path

from ..policy import Risk
from .registry import Tool, ToolContext, ToolError

FILE = Path(__file__).resolve().parent.parent.parent / "data" / "reminders.json"
_lock = threading.Lock()


def load() -> list[dict]:
    try:
        return json.loads(FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


def _save(rows: list[dict]) -> None:
    FILE.parent.mkdir(parents=True, exist_ok=True)
    part = FILE.with_suffix(".part")                 # a crash mid-write must not lose the list
    part.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    part.replace(FILE)


def due(now: datetime) -> list[dict]:
    return [r for r in load() if datetime.fromisoformat(r["at"]) <= now]


def remove(ids: set[int]) -> int:
    with _lock:
        rows = load()
        kept = [r for r in rows if r["id"] not in ids]
        _save(kept)
        return len(rows) - len(kept)


def remind_me(args: dict, ctx: ToolContext) -> dict:
    text = (args.get("text") or "").strip()
    if not text:
        raise ToolError("text is required: what to remind the user of")
    now = datetime.now()
    if args.get("in_minutes"):
        at = now + timedelta(minutes=float(args["in_minutes"]))
    else:
        try:
            at = datetime.fromisoformat(str(args.get("at") or ""))
        except ValueError:
            raise ToolError("give in_minutes, or at as local time 'YYYY-MM-DD HH:MM'") from None
        if at.tzinfo:
            at = at.astimezone().replace(tzinfo=None)
    if at <= now:
        raise ToolError(f"{at:%Y-%m-%d %H:%M} is in the past; it is {now:%Y-%m-%d %H:%M} now")
    with _lock:
        rows = load()
        row = {"id": max([r["id"] for r in rows], default=0) + 1, "at": at.isoformat(timespec="seconds"), "text": text}
        _save(rows + [row])
    return {"ok": True, "id": row["id"], "message": f"I'll remind you on {at:%a %d %b at %H:%M}: {text}"}


def reminders(args: dict, ctx: ToolContext) -> dict:
    if args.get("cancel_id"):
        if not remove({int(args["cancel_id"])}):
            raise ToolError("no reminder has that id")
        return {"ok": True, "message": "Reminder cancelled."}
    return {"ok": True, "reminders": sorted(load(), key=lambda r: r["at"])}


def build() -> list[Tool]:
    return [
        Tool(name="remind_me",
             description="Send the user a reminder on their phone later. Give in_minutes for 'in 10 minutes', else at.",
             parameters={"type": "object", "properties": {
                 "text": {"type": "string"}, "in_minutes": {"type": "number"},
                 "at": {"type": "string", "description": "local time, YYYY-MM-DD HH:MM"}}, "required": ["text"]},
             handler=remind_me, risk=Risk.ACT,
             keywords=("remind", "reminder", "alarm", "later", "सम्झाऊ", "samjhau")),
        Tool(name="reminders", description="List the user's reminders, or cancel one by id.",
             parameters={"type": "object", "properties": {"cancel_id": {"type": "integer"}}},
             handler=reminders, risk=lambda a: Risk.ACT if a.get("cancel_id") else Risk.SAFE,
             keywords=("reminders", "cancel reminder")),
    ]
