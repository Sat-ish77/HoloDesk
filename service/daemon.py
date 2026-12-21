"""
HoloDesk daemon: the headless, always-on half.

No camera, no overlay, no microphone. It keeps the brain alive, listens for
you on Telegram, and reports what the laptop is doing. Run it at login with
scripts/install_autostart.ps1 and it restarts itself after crashes and reboots.

It must run inside your logged-in desktop session (a Scheduled Task "at log
on"), NOT as a Windows service: services live in session 0 and cannot see or
click your windows.
"""

from __future__ import annotations

import atexit
import logging
import os
import re
import signal
import sys
import threading
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DATA = ROOT / "data"
LOCK = DATA / "daemon.lock"
logger = logging.getLogger("holodesk.daemon")


class NoToken(logging.Formatter):
    """A network error quotes the whole address, and Telegram's has the bot token in it."""

    def format(self, record) -> str:
        return re.sub(r"bot\d+:[\w-]+", "bot<hidden>", super().format(record))


def _setup_logging() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    handlers: list[logging.Handler] = [RotatingFileHandler(
        DATA / "holodesk_daemon.log", maxBytes=2_000_000, backupCount=3, encoding="utf-8")]
    if sys.stderr is not None:           # pythonw.exe has no console
        handlers.append(logging.StreamHandler())
    for handler in handlers:
        handler.setFormatter(NoToken("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logging.basicConfig(level=logging.INFO, handlers=handlers)


def _acquire_lock() -> bool:
    """One daemon per machine: Telegram allows a single poller per bot."""
    try:
        import psutil
        if LOCK.exists():
            old = int(LOCK.read_text().strip() or 0)
            if old and old != os.getpid() and psutil.pid_exists(old):
                try:
                    if "python" in psutil.Process(old).name().lower():
                        return False
                except psutil.Error:
                    pass
    except Exception:
        pass
    LOCK.write_text(str(os.getpid()))
    atexit.register(lambda: LOCK.unlink(missing_ok=True))
    return True


def main() -> int:
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    for stream in (sys.stdout, sys.stderr):   # Nepali text must not crash logging
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    _setup_logging()

    if not _acquire_lock():
        logger.error("another HoloDesk daemon is already running; exiting")
        return 1

    from brain.bootstrap import build_engine
    from brain.config import load_config
    cfg = load_config()
    engine = build_engine(cfg=cfg)
    if engine is None:
        logger.error("no LLM configured: set GROQ_API_KEY in .env")
        return 2
    if not cfg.telegram_token:
        logger.error("TELEGRAM_BOT_TOKEN is not set; see docs/BRAIN.md, 'Phone setup'")
        return 2
    if not cfg.telegram_allowed_ids:
        logger.warning("TELEGRAM_ALLOWED_USER_IDS is empty: the bot will obey NOBODY. "
                       "Message it once to learn your ID, add it to .env, restart.")

    from brain.tools import desktop
    from brain.tools.registry import ToolContext
    from remote.code_bridge import repos
    from jobs import desk
    from jobs.store import Store
    from remote.telegram_bridge import TelegramBridge
    from service import receipts
    from service.alerts import Alerts
    from service.monitors import Monitors
    from service.planner import Planner
    from service.tasks import Tasks
    from speech.stt import CloudSTT

    bridge = TelegramBridge(engine, cfg.telegram_token, cfg.telegram_allowed_ids, stt=CloudSTT(), tasks=Tasks(DATA / "tasks.db"),
                            store=Store(DATA / "jobs.db"))
    engine.proof = receipts.screen
    alerts = Alerts(bridge.notify)
    bridge.health = alerts.health
    bridge.greeting = "🟢 HoloDesk is online. /help shows what I can do."
    desktop.start_apps()         # reads the Start menu once, so "open ChatGPT" needs no lookup
    bridge.start()
    owner = min(cfg.telegram_allowed_ids, default=0)
    planner = Planner(bridge.store, bridge.tasks, owner, repos=repos, open_app=lambda name: engine.registry.get("open_app").handler(
        {"name": name}, ToolContext(source="planner")))
    planner.extra.append(lambda: f"🌙 Last night:\n{said}" if (said := bridge.night.report()) else "")
    alerts.brief = planner.brief
    planner.notify = bridge.notify
    alerts.start()
    if owner:
        planner.start()
    try:
        page = desk.serve(bridge.store, lambda command: bridge._said(owner, owner, command, f"desk:{time.time()}"))
        desk.ADDRESS.write_text(page.address_text, encoding="utf-8")
    except OSError as e:
        logger.warning("the job cards page is not available: %s", e)
    if os.getenv("HOLODESK_BROWSER_AUTOMATION_ENABLED", "0") == "1":
        from browser import playwright_controller as pw      # after a reboot nothing else opens it
        threading.Thread(target=lambda: (pw.with_page(lambda page: {"success": True}), pw.browser_call(pw.release)),
                         daemon=True).start()
    monitors = Monitors(notify=bridge.notify, engine=engine)
    monitors.start()
    if engine.phone is not None and os.getenv("HOLODESK_CALL_TIMES"):
        from remote.phone import CallSchedule
        CallSchedule(engine.phone, os.getenv("HOLODESK_CALL_TIMES")).start()

    stop = threading.Event()

    def _shutdown(*_):
        stop.set()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _shutdown)
        except (ValueError, OSError):
            pass

    logger.info("daemon running: %d tools, %d allowed user(s)",
                len(engine.registry), len(cfg.telegram_allowed_ids))
    try:
        beat, still = bridge.beat, 0
        while not stop.is_set():
            time.sleep(1)
            # Counted in awake seconds, so waking from sleep is not a hang.
            beat, still = (bridge.beat, 0) if bridge.beat != beat else (beat, still + 1)
            if still > 300:
                logger.error("Telegram polling is stuck; exiting so the scheduled task starts me again")
                os._exit(3)
    finally:
        monitors.stop()
        bridge.notify("🔴 HoloDesk is going offline.")
        bridge.stop()
        try:
            engine.write_diary(min_turns=2)
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
