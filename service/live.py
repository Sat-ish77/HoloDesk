"""
What HoloDesk is doing right now, in one word and a few more: heard, preparing,
acting, waiting for you, blocked, done. On Telegram it is one message per task
that changes in place; on the laptop it is data/live.json, which the overlay shows.
"""

from __future__ import annotations

import json
import logging
import threading
import time
from pathlib import Path

logger = logging.getLogger(__name__)

FILE = Path(__file__).resolve().parent.parent / "data" / "live.json"
ICONS = {"heard": "👂", "preparing": "🧰", "acting": "⚙️", "waiting for you": "✋", "blocked": "❗", "paused": "⏸", "stopped": "⏹", "done": "✅"}
LAST = {"blocked", "stopped", "done"}
QUIET_SEC, EVERY_SEC = 0.8, 1.2         # a quick task gets its answer only, not a status message too


def desk(label: str, text: str = "") -> None:
    try:
        new = FILE.with_suffix(".new")
        new.write_text(json.dumps({"at": time.time(), "label": label, "text": text[:120]}, ensure_ascii=False), encoding="utf-8")
        new.replace(FILE)
    except OSError:                     # the overlay is reading it this instant
        pass


def now(max_age: float = 15) -> str:
    """The line the overlay shows, or '' when nothing happened lately."""
    try:
        got = json.loads(FILE.read_text(encoding="utf-8"))
        return f"{got['label']}: {got['text']}" if time.time() - got["at"] < max_age else ""
    except (OSError, ValueError, KeyError):
        return ""


class Live:
    def __init__(self, call):
        self._call = call
        self._rows: dict[int, dict] = {}
        self._lock = threading.Lock()

    def show(self, task: dict, label: str, text: str = "") -> None:
        desk(label, text or task["title"])
        if not task["chat_id"]:
            return
        now = time.time()
        with self._lock:
            row = self._rows.setdefault(task["id"], {"began": now, "sent": 0.0, "message": None, "want": "", "busy": False, "last": False})
            row["want"] = f"{ICONS.get(label, '')} #{task['id']} {label}" + (f": {text}" if text else "")
            row["last"] = label in LAST
            if row["busy"]:
                return                  # the sender below picks up the newest words
            row["busy"] = True
        threading.Thread(target=self._send, args=(task, row), daemon=True, name="live").start()

    def _send(self, task: dict, row: dict) -> None:
        said = ""
        while True:
            time.sleep(max(0.0, (row["sent"] + EVERY_SEC if row["message"] else row["began"] + QUIET_SEC) - time.time()))
            with self._lock:
                want, last = row["want"], row["last"]
                if want == said or last and not row["message"]:
                    row["busy"] = False
                    if last:
                        self._rows.pop(task["id"], None)
                    return
            try:
                if row["message"]:
                    self._call("editMessageText", chat_id=task["chat_id"], message_id=row["message"], text=want[:900])
                else:
                    row["message"] = self._call("sendMessage", chat_id=task["chat_id"], text=want[:900], disable_notification=True)["message_id"]
            except Exception as e:
                logger.debug("status message: %s", e)
            said, row["sent"] = want, time.time()
