"""
Learns your routine and gets things ready before you ask. It prepares only:
it never submits, sends or closes anything.

What it keeps (data/jobs.db, on this laptop): which program was in front, on
which day and hour. Never window titles, text or anything you typed.
"""

from __future__ import annotations

import logging
import os
import subprocess
import threading
import time
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from brain.budget import meter
from jobs import bridge

from .tasks import BACKGROUND

logger = logging.getLogger(__name__)

SAMPLE_SEC = 300
SAME_HOUR_DAYS = 3                  # seen at this hour on three different days: a habit
IDLE_SEC, FREE_GB = 300, 1.5        # only while you are away, and only with memory to spare
_NOT_APPS = {"explorer.exe", "searchhost.exe", "shellexperiencehost.exe", "startmenuexperiencehost.exe", "lockapp.exe", "applicationframehost.exe",
             "python.exe", "pythonw.exe", "textinputhost.exe", "systemsettings.exe", "taskmgr.exe", ""}
_NAMES = {"chrome.exe": "chrome", "code.exe": "visual studio code", "chatgpt.exe": "chatgpt", "claude.exe": "claude", "notepad.exe": "notepad",
          "spotify.exe": "spotify", "winword.exe": "word", "whatsapp.exe": "whatsapp", "cursor.exe": "cursor", "windowsterminal.exe": "terminal"}


def front_app() -> str:
    try:
        import psutil
        import win32gui
        import win32process
        return psutil.Process(win32process.GetWindowThreadProcessId(win32gui.GetForegroundWindow())[1]).name().lower()
    except Exception:
        return ""


def idle_seconds() -> float:
    import ctypes

    class Info(ctypes.Structure):
        _fields_ = [("size", ctypes.c_uint), ("tick", ctypes.c_uint)]
    info = Info(ctypes.sizeof(Info), 0)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info))
    return ((ctypes.windll.kernel32.GetTickCount() - info.tick) & 0xFFFFFFFF) / 1000


class Planner(threading.Thread):
    # name, from this hour, until this hour, command
    DAY = [("night", 1, 5, "/night run"), ("hunt", 6, 12, "/hunt"), ("report", 19, 23, "/report")]

    def __init__(self, store, tasks, chat_id: int, open_app=None, repos=lambda: {}, front=front_app, idle=idle_seconds):
        super().__init__(daemon=True, name="holodesk-planner")
        self.store, self.tasks, self.chat_id, self.open_app, self.repos, self.front, self.idle = store, tasks, chat_id, open_app, repos, front, idle
        self.extra: list = []               # functions that add a line to the morning brief
        self.notify = lambda text: None     # set by the daemon
        self._sampled = 0.0
        self.off = {w.strip() for w in os.getenv("HOLODESK_PLANNER_OFF", "").split(",")}        # e.g. "hunt,night,open"
        store.sql("create table if not exists habits(day text, weekend int, hour int, app text, times int, primary key(day, hour, app))")

    def run(self) -> None:
        while True:
            try:
                self.tick(datetime.now())
            except Exception:
                logger.exception("planner pass failed")
            time.sleep(60)

    def tick(self, now: datetime) -> None:
        for text in meter().news():         # the overlay's spending too: both write to one file
            self.notify(text)
        if hunt := bridge.arrived(self.store):      # a decision file was saved: no tap needed to read it
            self.tasks.add("command", "/muse read", {"text": "/muse read"}, self.chat_id, key=f"muse:{hunt}")
        if bridge.late(self.store):
            self.tasks.add("command", "/muse end", {"text": "/muse end"}, self.chat_id, key=f"muse-end:{time.time() // 60}")
        for name, start, end, command in self.DAY:
            if start <= now.hour < end and name not in self.off:
                # The key makes it once a day, also across restarts.
                self.tasks.add("command", command, {"text": command}, self.chat_id, BACKGROUND, key=f"{name}:{now:%Y-%m-%d}")
        if time.time() - self._sampled >= SAMPLE_SEC:
            self._sampled = time.time()
            away = self.idle()
            if away < SAMPLE_SEC:
                self.learn(now, self.front())
            elif away >= IDLE_SEC and self.open_app and "open" not in self.off:
                self.prepare(now)

    # ---------------------------------------------------------------- habits
    def learn(self, now: datetime, app: str) -> None:
        if app not in _NOT_APPS:
            self.store.sql("insert into habits values(?,?,?,?,1) on conflict(day, hour, app) do update set times=times+1",
                           f"{now:%Y-%m-%d}", int(now.weekday() >= 5), now.hour, app)

    def usual(self, now: datetime) -> list[str]:
        """Programs you use at this hour on this kind of day, the most regular first."""
        return [r["app"] for r in self.store.sql(
            "select app, count(distinct day) as days from habits where weekend=? and hour=? and day<? group by app having days>=? order by days desc",
            int(now.weekday() >= 5), now.hour, f"{now:%Y-%m-%d}", SAME_HOUR_DAYS)]

    def prepare(self, now: datetime) -> list[str]:
        """Opens up to two usual programs while you are away, each once a day."""
        import psutil
        key = f"opened:{now:%Y-%m-%d}"
        opened = self.store.note(key) or []
        wanted = [a for a in self.usual(now) if a in _NAMES and a not in opened][:2]
        if not wanted or len(opened) >= 4 or psutil.virtual_memory().available < FREE_GB * 1e9:
            return []
        running = {(p.info["name"] or "").lower() for p in psutil.process_iter(["name"])}
        done = []
        for app in wanted:
            opened.append(app)
            if app not in running:
                self.open_app(_NAMES[app])
                done.append(app)
        self.store.note(key, opened)
        return done

    def repo_line(self) -> str:
        """The repository you worked in most, fetched and ready."""
        from remote.code_bridge import LOG
        import json
        try:
            rows = [json.loads(line) for line in Path(LOG).read_text(encoding="utf-8").splitlines()[-300:]]
        except (OSError, ValueError):
            return ""
        used = Counter(r.get("repo") for r in rows if r.get("event") == "start")
        repo = self.repos().get((used.most_common(1)[0][0] or "").lower()) if used else None
        if not repo:
            return ""

        def git(*args):
            return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, timeout=30,
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()
        git("fetch", "-q")
        changed, behind = len(git("status", "--porcelain").splitlines()), git("rev-list", "--count", "HEAD..@{u}") or "0"
        return f"💻 {repo.name} is up to date to look at: {changed} file(s) changed here, {behind} new commit(s) online. /claude {repo.name} <task>"

    # ---------------------------------------------------------------- the morning brief
    def brief(self) -> str:
        lines = []
        if cards := self.store.jobs("carded"):
            lines.append(f"💼 {len(cards)} job card(s) ready: " + "; ".join(f"{j['title'][:40]} at {j['company']}" for j in cards[:3]) + ". /cards")
        if (self.store.note("asked") or {}).get("questions"):
            lines.append("❓ A form still waits for your answers.")
        if due := self.store.due(str(date.today())):
            lines.append(f"📮 {len(due)} follow-up(s) due. /followups")
        for extra in (self.repo_line, *self.extra):
            try:
                if said := extra():
                    lines.append(said)
            except Exception as e:
                logger.info("brief line failed: %s", e)
        return "\n".join(lines)
