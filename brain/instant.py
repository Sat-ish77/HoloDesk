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
_SCREENSHOT = re.compile(r"^(?:(?:take|send|show|give|get)\s+(?:me\s+)?(?:an?\s+|the\s+|another\s+)?)?(?:ss|s\.s|screen\s?shot)(?:\s+(?:now|again|and\s+send\s+it\s+to\s+me))*$", re.I)
_WINDOW = re.compile(r"^(?:switch|go|change)\s+to\s+(?:the\s+)?(.+?)(?:\s+window)?$", re.I)
_NAMED_TAB = re.compile(r"^(?:switch|go|change)\s+to\s+(?:the\s+|my\s+)?(.+?)\s+tab$", re.I)
_CLICK = re.compile(r"^(?:click|press|tap)\s+(?:on\s+)?(?:the\s+)?(.+?)(?:\s+(?:button|link))?$", re.I)
_TYPE = re.compile(r"^type\s+(?:in\s+)?(.+)$", re.I)
_SAVED = re.compile(r"^type\s+(?:in\s+)?my\s+(.+)$", re.I)
_FOLDER = re.compile(r"^(?:open|show)\s+(?:me\s+)?(?:my\s+|the\s+)?(downloads?|documents?|desktop|pictures|resumes?)(?:\s+folder)$", re.I)
_MORE = re.compile(r"\b(?:and|then|in|into|on|after|before|under|next\s+to|inside|with)\b", re.I)      # more than one step, or a place: the model's job
_KEYS = {"enter", "escape", "esc", "tab", "space", "page up", "page down", "home", "end", "up", "down", "left", "right", "backspace"}
SITES = {"youtube", "gmail", "google", "github", "linkedin", "facebook", "instagram", "google drive", "google calendar"}
# Said about HoloDesk itself. These run at once, also while a task runs, and never reach a model.
_CONTROL = (
    ("/status", r"status|laptop status|how(?:'s| is) (?:the|my) laptop|are you (?:there|up|awake|alive|online|working)"),
    ("/cost", r"costs?|spending|how much (?:have (?:you|we|i) )?(?:spent|did (?:it|that|you|we) (?:cost|spend))(?: today)?|what did (?:it|that|today) cost"),
    ("/tasks", r"tasks|queue|what are you (?:doing|working on)(?: now| right now)?|what(?:'s| is) (?:running|next|waiting)|\?+"),
    ("/pause", r"pause|hold on|wait|(?:wait|hold on|just|give me) (?:a|one) (?:second|sec|minute|moment)|one (?:second|sec|minute|moment)"),
    ("/continue", r"continue|go on|carry on|keep going|unpause"),
    ("/skip", r"skip(?: (?:this|it|that))?(?: one)?|next task"),
    ("/tabs", r"(?:open )?(?:tabs|applications)|(?:is |are )?(?:the |my |that )?(?:form|application)s? (?:is |are )?(?:filled|ready|done|open)(?: out)?|"
              r"(?:how many|what|which) (?:applications?|forms?|tabs?) (?:are|is|do you have) (?:open|filled|active)(?: now| right now)?|"
              r"(?:what|which) (?:application|form|company|job|one) are you (?:filling|working on|on)(?: now| right now)?"),
    ("/today", r"(?:today'?s|elevate ?u(?:'s)?) (?:jobs|queue|list)(?: today)?"),
    ("/receipt", r"(?:show (?:me )?)?(?:the |a )?(?:receipt|proof)s?"),
)
_PRESS = {"page up": "pageup", "page down": "pagedown", "zoom in": "ctrl+=", "zoom out": "ctrl+-"}
# These keys mean something else outside a browser, so they need one in front.
_BROWSER_PRESS = {"go back": "alt+left", "go forward": "alt+right", "reload": "ctrl+r", "refresh": "ctrl+r",
                  "reload the page": "ctrl+r", "refresh the page": "ctrl+r", "new tab": "ctrl+t", "open a new tab": "ctrl+t"}
_SIZE = re.compile(r"^(?:make\s+(?:it|this|that|(?:the\s+|my\s+)?(?P<a>.+?))\s+(?P<how>full\s?-?screen|bigger|small|smaller)|(?P<do>maximi[sz]e|minimi[sz]e|restore)"
                   r"(?:\s+(?:it|this|that|(?:the\s+|my\s+)?(?P<b>.+?)))?(?:\s+window)?)$", re.I)
_BROWSER = re.compile(r"(google chrome|chromium|microsoft.? edge|mozilla firefox|brave)$", re.I)


def _plain(text: str) -> str:
    s = _PLEASE.sub("", _POLITE.sub("", (text or "").strip()).rstrip(" .!"))
    return " ".join(s.lower().split())


def control(text: str) -> str:
    """The command about HoloDesk itself that these words mean, or ''."""
    low = _plain(text)
    low = low.rstrip(" ?") or low
    return "/screenshot" if _SCREENSHOT.match(low) else next((c for c, words in _CONTROL if re.fullmatch(words, low)), "")


def match(text: str, apps, front_title=lambda: "", windows=lambda: ()) -> tuple[str, dict] | None:
    """(tool name, arguments), or None for the model. `apps` are the names
    open_app knows for certain; `front_title` reads the window in front and
    `windows` the titles of all open ones."""
    low = _plain(text)
    if m := _OPEN.match(low):
        if m[1] in apps:
            return "open_app", {"name": m[1]}
        if m[1] in SITES:
            return "open_website", {"target": m[1]}
    if m := _FOLDER.match(low):
        return "open_path", {"path": "resume" if m[1].startswith("resume") else "~/" + {"d": "Desktop", "p": "Pictures"}.get(m[1][0] if m[1] in ("desktop", "pictures") else "",
                                                                                      "Downloads" if m[1].startswith("down") else "Documents")}
    if (m := _NAMED_TAB.match(low)) and not _TAB.match(low):
        return "browser_switch_tab", {"name": m[1]}
    if (m := _WINDOW.match(low)) and any(m[1] in title.lower() for title in windows()):
        return "focus_window", {"title": m[1]}
    if (m := _CLICK.match(low)) and not _MORE.search(m[1]):
        return ("press_keys", {"keys": m[1].replace(" ", "")}) if m[1] in _KEYS else ("click", {"named": m[1]})
    if m := _SAVED.match(low):
        return "type", {"saved": m[1]}
    if (m := _TYPE.match(" ".join(text.split()).rstrip())) and not _MORE.search(m[1]) and len(m[1]) <= 200:
        return "type", {"text": m[1].strip("\"'")}
    if m := _SIZE.match(low):
        name = re.sub(r"\s*window$", "", m["a"] or m["b"] or "")
        if not name or any(name in title.lower() for title in windows()):
            how = (m["how"] or m["do"]).lower()
            return "window_action", {"action": "minimize" if how.startswith(("small", "min")) else "restore" if how == "restore" else "maximize", "title": name}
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
