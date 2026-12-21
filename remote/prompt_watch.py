"""
Watching a Claude Code or Codex terminal you started yourself.

    /watch <repo>   your yes for that one window: read-only commands and edits inside the repo are allowed
    /watch          what is watched          /watch off   stops it

The window's own text is read, so watching costs nothing. Everything else, and
anything that can't be read for certain, is left untouched: you get a picture of it.
"""

from __future__ import annotations

import logging
import re
import threading
import time
from pathlib import Path

from brain.memory import redact

from .code_bridge import judge, repos, resets_at

logger = logging.getLogger(__name__)
EVERY_SEC, GRANT_SEC = 3, 8 * 3600
_QUESTION = re.compile(r"^(?:Do you want to|Would you like to)\b.*\?$")
_YES = re.compile(r"^[❯›>]?\s*1\. Yes\b")
_FRAME = re.compile(r"[│┃╭╮╰╯─━═║▌▐]+")
# The line under a command that says what it is for. Anything else could be a second command.
_ABOUT = re.compile(r"^(Show|List|Check|Print|Display|Read|View|See|Count|Look)( [\w.,']+)+$")
_FILE = {"edit file": "Edit", "update file": "Edit", "create file": "Write", "write file": "Write", "read file": "Read"}


def read_prompt(text: str) -> dict | None:
    """The question at the end of a terminal: {'tool', 'args', 'shown'}. Without 'tool' it can't be told what it does."""
    lines = [_FRAME.sub("", line).strip() for line in text.rstrip().splitlines()[-60:]]
    at = next((i for i in range(len(lines) - 1, -1, -1) if _QUESTION.match(lines[i])), None)
    if at is None or not any(_YES.match(x) for x in lines[at + 1:at + 3]) or len([x for x in lines[at + 1:] if x]) > 6:
        return None
    before = lines[:at]
    head = next((i for i in range(at - 1, -1, -1) if re.fullmatch(r"(bash|powershell) command|" + "|".join(_FILE), before[i], re.I)), None)
    out = {"shown": "\n".join(x for x in lines[head if head is not None else max(0, at - 12):] if x)[:900]}
    if head is None:
        return out
    kind, body = before[head].lower(), [x for x in before[head + 1:] if x]
    if kind in _FILE:
        return {**out, "tool": _FILE[kind], "args": {"file_path": body[0]}} if body else out
    # One short line, so it can't be the start of a longer command.
    if body and len(body[0]) <= 60 and (len(body) == 1 or len(body) == 2 and _ABOUT.match(body[1])):
        return {**out, "tool": "PowerShell" if "power" in kind else "Bash", "args": {"command": body[0]}}
    return out


class Terminal:
    """The real windows. Tests use a stand-in."""
    CLASSES = ("CASCADIA_HOSTING_WINDOW_CLASS", "ConsoleWindowClass")

    def windows(self) -> dict[int, str]:
        import win32gui
        found: dict[int, str] = {}

        def look(handle, _):
            if win32gui.IsWindowVisible(handle) and win32gui.GetClassName(handle) in self.CLASSES:
                found[handle] = win32gui.GetWindowText(handle)
        win32gui.EnumWindows(look, None)
        return found

    def text(self, handle: int) -> str:
        """What the window shows, from Windows itself: no picture, no model."""
        import uiautomation as auto
        with auto.UIAutomationInitializerInThread():
            window = auto.ControlFromHandle(handle)
            for control, _ in auto.WalkControl(window, includeTop=True, maxDepth=8):
                try:
                    pattern = control.GetPattern(auto.PatternId.TextPattern)
                    if pattern and (text := pattern.DocumentRange.GetText(-1)).strip():
                        return text[-8000:]
                except Exception:
                    continue
        return ""

    def press_yes(self, handle: int) -> bool:
        import pyautogui
        import win32gui
        from brain.tools.desktop import _focus
        _focus(handle)
        if win32gui.GetForegroundWindow() != handle:
            return False
        pyautogui.press("1")
        return True

    def picture(self, handle: int) -> str:
        import win32gui
        from PIL import ImageGrab
        from brain.tools.desktop import _focus
        from service.receipts import picture
        _focus(handle)
        time.sleep(0.3)
        path = picture("prompt")
        ImageGrab.grab(win32gui.GetWindowRect(handle), all_screens=True).convert("RGB").save(path, quality=85)
        return str(path)


class PromptWatch:
    def __init__(self, send, photo, halted=lambda: False, terminal=None):
        self._send, self._photo, self._halted, self._terminal = send, photo, halted, terminal or Terminal()
        self.granted: dict | None = None        # {'handle', 'repo', 'chat', 'until'}
        self._told, self.log = "", []
        self._thread: threading.Thread | None = None

    def handle(self, chat_id: int, rest: str) -> None:
        rest = rest.strip()
        if rest.lower() == "off":
            self.granted = None
            return self._send(chat_id, "I stopped watching.")
        if not rest:
            return self._send(chat_id, f"I'm watching {self.granted['repo'].name}. {len(self.log)} step(s) allowed. /watch off stops it." if self.granted
                              else "I'm not watching any window. /watch <repo> starts it.")
        repo = repos().get(rest.lower())
        if not repo:
            return self._send(chat_id, "Which repo? " + ", ".join(p.name for p in repos().values()))
        found = [h for h, title in self._terminal.windows().items()
                 if re.search(rf"(?<![\w-]){re.escape(repo.name)}(?![\w-])", title + "\n" + self._terminal.text(h), re.I)]
        if len(found) != 1:
            return self._send(chat_id, f"I see {len(found)} terminal windows for {repo.name}; I need exactly one.")
        self.granted = {"handle": found[0], "repo": repo, "chat": chat_id, "until": time.time() + GRANT_SEC}
        self._told, self.log = "", []
        self._send(chat_id, f"👀 Watching {repo.name} for 8 hours at most. I allow looking things up and edits inside that folder. Anything else I leave alone and show you.")
        if self._thread is None or not self._thread.is_alive():
            self._thread = threading.Thread(target=self._work, daemon=True, name="prompt-watch")
            self._thread.start()

    def _work(self) -> None:
        while self.granted:
            try:
                self.look()
            except Exception as e:
                logger.info("watching the terminal: %s", e)
            time.sleep(EVERY_SEC)

    def look(self) -> str:
        """One look: 'allowed', 'shown' or ''."""
        now = self.granted
        if not now or self._halted():
            return ""
        if time.time() > now["until"] or now["handle"] not in self._terminal.windows():
            self.granted = None
            self._send(now["chat"], f"I stopped watching {now['repo'].name}: the window is gone or the 8 hours are over.")
            return ""
        text = self._terminal.text(now["handle"])
        prompt = read_prompt(text)
        if not prompt:
            if (when := resets_at("\n".join(text.splitlines()[-15:]))) and self._told != "limit":
                self._told = "limit"
                self._send(now["chat"], f"⏳ {now['repo'].name} has used up its plan for now. It opens again at {time.strftime('%H:%M', time.localtime(when))}.")
            elif not when:
                self._told = ""
            return ""
        if prompt["shown"] == self._told:
            return ""
        # Asked again right before the key, in case the window moved on.
        if prompt.get("tool") and judge(prompt["tool"], prompt["args"], now["repo"]) == "allow" and read_prompt(self._terminal.text(now["handle"])) == prompt \
                and self._terminal.press_yes(now["handle"]):
            self._told = prompt["shown"]
            self.log.append(prompt["shown"])
            return "allowed"
        self._told = prompt["shown"]
        self._photo(now["chat"], self._terminal.picture(now["handle"]), f"✋ {now['repo'].name} asks for something I may not allow. I touched nothing.")
        self._send(now["chat"], redact(prompt["shown"]) + "\n\nPlease answer it on the laptop.")
        return "shown"
