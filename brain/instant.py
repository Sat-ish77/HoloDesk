"""
Instant commands: one-step requests matched before any model call.

Grammar adapted from Freefall's instant.py (MIT, see THIRD_PARTY_NOTICES.md).
A match is an ordinary tool call, so the policy, kill switch and audit log
apply as usual. Anything longer or unsure ("open the settings and turn on dark
mode") returns None and goes to the model.
"""

from __future__ import annotations

import re

_POLITE = re.compile(r"^(?:please\s+|(?:hey|ok)\s+(?:buddy|holo\w*)[,\s]+|(?:can|could)\s+you\s+)+", re.I)
_PLEASE = re.compile(r",?\s+please$", re.I)
_OPEN = re.compile(r"^(?:open|launch|start)\s+(?:up\s+)?(?:the\s+)?(.+?)(?:\s+app)?$", re.I)
_SCROLL = re.compile(r"^scroll\s+(up|down)(?:\s+(?:by\s+)?(\d{1,2})(?:\s+(?:times|notches|steps))?)?$", re.I)
_TAB = re.compile(r"^(?:(?:go|switch)\s+to\s+)?(?:the\s+)?(next|previous)\s+tab$", re.I)
_VOLUME = re.compile(r"^(?:turn\s+)?(?:the\s+)?volume\s+(up|down)$|^(mute)(?:\s+(?:the\s+)?(?:volume|sound))?$", re.I)
_RAM = re.compile(r"^(?:(?:do|run|give\s+me)\s+)?(?:a\s+)?(?:ram|memory)\s+(?:audit|check|usage)$|"
                  r"^what(?:'s|\s+is)\s+(?:using|eating)\s+(?:up\s+)?(?:all\s+)?(?:my|the)\s+(?:ram|memory)\??$", re.I)
_FREE = re.compile(r"^(?:free|clear|clean)(?:\s+up)?\s+(?:some\s+|my\s+|the\s+)?(?:ram|memory)$", re.I)
_SCREENSHOT = re.compile(r"^(?:take\s+a\s+)?screenshot(?:\s+and\s+send\s+it\s+to\s+me)?$", re.I)
_PRESS = {"page up": "pageup", "page down": "pagedown", "zoom in": "ctrl+=", "zoom out": "ctrl+-"}
# These keys mean something else outside a browser, so they need one in front.
_BROWSER_PRESS = {"go back": "alt+left", "go forward": "alt+right", "reload": "ctrl+r", "refresh": "ctrl+r",
                  "reload the page": "ctrl+r", "refresh the page": "ctrl+r", "new tab": "ctrl+t", "open a new tab": "ctrl+t"}
_BROWSER = re.compile(r"(google chrome|chromium|microsoft.? edge|mozilla firefox|brave)$", re.I)


def match(text: str, apps, front_title=lambda: "") -> tuple[str, dict] | None:
    """(tool name, arguments), or None for the model. `apps` are the names
    open_app knows for certain; `front_title` reads the window in front."""
    s = _PLEASE.sub("", _POLITE.sub("", (text or "").strip()).rstrip(" .!"))
    low = " ".join(s.lower().split())
    if m := _OPEN.match(low):
        if m[1] in apps:
            return "open_app", {"name": m[1]}
    if m := _SCROLL.match(low):
        return "scroll", {"direction": m[1], **({"amount": int(m[2])} if m[2] else {})}
    if m := _VOLUME.match(low):
        return "set_volume", {"action": m[1] or m[2]}
    if _SCREENSHOT.match(low):
        return "take_screenshot", {}
    if _RAM.match(low):
        return "ram_audit", {}
    if _FREE.match(low):
        return "close_programs", {}                 # the engine fills in what the audit calls safe
    if low in _PRESS:
        return "press_keys", {"keys": _PRESS[low]}
    tab = _TAB.match(low)
    if (tab or low in _BROWSER_PRESS) and _BROWSER.search(front_title() or ""):
        return "press_keys", {"keys": _BROWSER_PRESS[low] if not tab else
                              "ctrl+tab" if tab[1] == "next" else "ctrl+shift+tab"}
    return None
