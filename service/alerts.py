"""
What the phone hears without asking: reminders, new important mail, events
about to start, and one "still here" message a day.

Mail and calendar are read through the Google session already open in
HoloDesk's own Chrome (Gmail's Atom feed, Calendar's agenda page): no extra
service, key or permission, and no tab is touched. When Chrome is closed they
are skipped, and /status says so.
"""

from __future__ import annotations

import html
import json
import logging
import os
import re
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

from brain.tools import reminders

logger = logging.getLogger(__name__)

STATE = Path(__file__).resolve().parent.parent / "data" / "alerts.json"
MAIL_EVERY, CALENDAR_EVERY = 300, 900
EVENT_LEAD = timedelta(minutes=15)
_FEED = "https://mail.google.com/mail/u/0/feed/atom/%5Eiim"        # unread mail Gmail marked important


def parse_mail(feed: str) -> list[dict]:
    """[{id, sender, subject}], newest first."""
    rows = []
    for entry in re.findall(r"<entry>(.*?)</entry>", feed, re.S):
        def tag(name, text=entry):
            m = re.search(rf"<{name}>(.*?)</{name}>", text, re.S)
            return html.unescape(m[1]).strip() if m else ""
        rows.append({"id": tag("id"), "sender": tag("name"), "subject": tag("title") or "(no subject)"})
    return rows


def parse_agenda(page: str) -> list[dict]:
    """[{at, title}] for events that have a start time, soonest first."""
    rows = []
    for day, events in re.findall(r'<div class="date">([^<]+)</div>(.*?)(?=<div class="date">|$)', page, re.S):
        for when, title in re.findall(r'class="event-time">([^<]*)<.*?<span class="event-summary">([^<]*)<', events, re.S):
            m = re.match(r"(\d{1,2})(?::(\d\d))?\s*([ap]m)", when.strip())
            if m:
                at = datetime.strptime(f"{day.strip()} {m[1]}:{m[2] or '00'}{m[3]}", "%a %b %d, %Y %I:%M%p")
                rows.append({"at": at, "title": html.unescape(title).strip()})
    return sorted(rows, key=lambda r: r["at"])


def read_google() -> dict:
    """{"mail": [...], "events": [...]}, or {"error": why}. Never starts Chrome."""
    from browser import playwright_controller as pw
    if not pw.is_enabled() or not pw._debug_port_open(pw._debug_port()):
        return {"error": "HoloDesk's Chrome is closed"}

    def job(page):
        get = page.context.request.get
        feed = get(_FEED, timeout=15000)
        me = re.search(r"<title>[^<]*?([\w.+-]+@[\w.-]+)</title>", feed.text())
        if not feed.ok or not me:
            return {"success": True, "error": "Gmail is signed out in HoloDesk's Chrome"}
        zone = page.evaluate("Intl.DateTimeFormat().resolvedOptions().timeZone")     # without it: UTC
        agenda = get(f"https://calendar.google.com/calendar/htmlembed?src={quote(me[1])}&mode=AGENDA&ctz={quote(zone)}",
                     timeout=15000)
        return {"success": True, "mail": parse_mail(feed.text()), "events": parse_agenda(agenda.text()) if agenda.ok else []}
    got = pw.with_page(job)
    pw.browser_call(pw.release)
    return got if got.get("success") else {"error": str(got.get("response") or "the browser did not answer")[:120]}


def locked() -> bool:
    import psutil
    return any((p.info["name"] or "").lower() == "logonui.exe" for p in psutil.process_iter(["name"]))


class Alerts(threading.Thread):
    def __init__(self, notify, google=read_google, state: Path = STATE, ping_hour: int | None = None):
        super().__init__(daemon=True, name="holodesk-alerts")
        self.notify, self.google, self.state_path = notify, google, state
        self.ping_hour = int(os.getenv("HOLODESK_PING_HOUR", "9")) if ping_hour is None else ping_hour
        self.started = time.time()
        self.brief = lambda: ""           # set by the daemon
        self.running = True
        self.google_note = "not checked yet"
        self.events: list[dict] = []
        self._next_google = 0.0
        try:
            self.state = json.loads(state.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            self.state = {}

    def run(self) -> None:
        while self.running:
            try:
                self.tick(datetime.now())
            except Exception:
                logger.exception("alerts pass failed")
            time.sleep(15)

    def stop(self) -> None:
        self.running = False

    def tick(self, now: datetime) -> None:
        if rows := reminders.due(now):
            for r in rows:
                late = now - datetime.fromisoformat(r["at"]) > timedelta(minutes=5)
                self.notify(f"⏰ {r['text']}" + (f" (was due {r['at'][:16].replace('T', ' ')})" if late else ""))
            reminders.remove({r["id"] for r in rows})
        if time.time() >= self._next_google:
            self._next_google = time.time() + MAIL_EVERY
            got = self.google()
            self.google_note = got.get("error") or f"checked {now:%H:%M}"
            if "mail" in got:
                self._mail(got["mail"])
                self.events = got["events"]
        told = self.state.setdefault("events", [])
        for e in self.events:
            key = f"{e['at']:%Y-%m-%dT%H:%M} {e['title']}"
            if now <= e["at"] <= now + EVENT_LEAD and key not in told:
                self.notify(f"📅 {e['at']:%H:%M}: {e['title']}")
                told.append(key)
                del told[:-50]
                self._save()
        today = f"{now:%Y-%m-%d}"
        if now.hour >= self.ping_hour and self.state.get("pinged") != today:
            self.state["pinged"] = today
            self._save()
            self.notify("\n".join(filter(None, ["☀️ HoloDesk is up.", self.health(), self.brief()])))

    def _mail(self, rows: list[dict]) -> None:
        seen = self.state.get("mail")
        # The first look only learns what is already there: 1,400 old mails are not news.
        fresh = [r for r in rows if seen is not None and r["id"] not in seen]
        if fresh:
            self.notify("📧 New mail\n" + "\n".join(f"• {r['sender']}: {r['subject'][:100]}" for r in fresh[:5])
                        + (f"\n…and {len(fresh) - 5} more" if len(fresh) > 5 else ""))
        if fresh or seen is None:
            self.state["mail"] = ([r["id"] for r in fresh] + (seen or [r["id"] for r in rows]))[:300]
            self._save()

    def _save(self) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(json.dumps(self.state, ensure_ascii=False), encoding="utf-8")

    def health(self) -> str:
        """The /status answer. No model, so it works when the model is down."""
        from brain.tools.system import system_status
        s = system_status({}, None)
        up = int(time.time() - self.started)
        lines = [f"Daemon up {up // 3600}h {up % 3600 // 60}m, laptop up {s['uptime_hours']}h",
                 f"CPU {s['cpu_percent']:.0f}%, memory {s['ram_percent']:.0f}%, disk {s['disk_free_gb']:.0f} GB free"]
        if "battery_percent" in s:
            lines.append(f"Battery {s['battery_percent']}%, " + ("charging" if s["plugged_in"] else "NOT plugged in"))
        from brain.prepare import _heat
        if warm := _heat[1]:
            lines.append(f"Temperature {warm:.0f} °C" + (", too hot" if warm >= 92 else ""))
        lines.append("🔒 Locked: I can answer, but not click or type" if locked()
                     else f"Unlocked. In front: {s.get('active_window', 'nothing')[:60]}")
        lines.append(f"Mail and calendar: {self.google_note}")
        now = datetime.now()
        later = [e for e in self.events if now <= e["at"] and e["at"].date() == now.date()]
        lines += [f"📅 {e['at']:%H:%M} {e['title']}" for e in later[:5]]
        if rows := reminders.load():
            lines.append(f"{len(rows)} reminder(s) waiting")
        return "\n".join(lines)
