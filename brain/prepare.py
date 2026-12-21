"""
Getting ready while you are still talking. Only things that change nothing you
could regret: programs are read in, HoloDesk's Chrome is connected, the line to
the model is opened. warm() returns what it started, for the status line.
"""

from __future__ import annotations

import logging
import re
import shutil
import threading
import time

logger = logging.getLogger(__name__)

AGAIN_SEC, FREE_MB, HOT_C = 300, 500, 90
_WEB = re.compile(r"\b(chrome|browser|web|site|page|tab|google|gmail|e-?mail|youtube|linkedin|elevate\s?u|job|apply|application|form|search|hunt)\w*", re.I)
_CODE = re.compile(r"\b(claude|codex|code|repo|tests?)\b", re.I)
_done: dict[str, float] = {}


_heat = [0.0, 0.0]                      # when it was read, what it was


def hot() -> float:
    """The warmest thermal zone in Celsius, or 0 when Windows does not say. Windows
    takes over two seconds to answer, so the once-a-minute monitor asks and others read."""
    if time.time() - _heat[0] > 55:
        _heat[:] = time.time(), _read_heat()
    return _heat[1]


def _read_heat() -> float:
    try:
        import pythoncom
        import win32com.client
        pythoncom.CoInitialize()        # each thread needs its own
        zones = win32com.client.GetObject("winmgmts:").ExecQuery("select Temperature from Win32_PerfFormattedData_Counters_ThermalZoneInformation")
        return max((z.Temperature - 273 for z in zones), default=0)
    except Exception:
        return 0


def _chrome() -> None:
    from browser import playwright_controller as pw
    if pw.is_enabled():
        pw.with_page(lambda page: {"success": True})


def _windows() -> None:
    from pywinauto import Desktop
    Desktop(backend="uia")


def _coders() -> None:
    from remote.code_bridge import repos
    shutil.which("claude"), shutil.which("codex"), repos()


def warm(text: str, connect=None) -> list[str]:
    """Starts what these words will probably need, each at most every five minutes."""
    import psutil
    wanted = [("Chrome", _chrome)] if _WEB.search(text) else []
    wanted += [("the coding tools", _coders)] if _CODE.search(text) else []
    wanted += [("window controls", _windows)] + ([("the model", connect)] if connect else [])
    now = time.time()
    wanted = [(name, fn) for name, fn in wanted if now - _done.get(name, 0) > AGAIN_SEC]
    if not wanted or psutil.virtual_memory().available < FREE_MB * 1e6 or _heat[1] > HOT_C:
        return []
    for name, _ in wanted:
        _done[name] = now

    def work():
        for name, fn in wanted:
            try:
                fn()
            except Exception as e:
                logger.info("could not prepare %s: %s", name, e)
    threading.Thread(target=work, daemon=True, name="prepare").start()
    return [name for name, _ in wanted]
