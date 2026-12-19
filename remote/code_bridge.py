"""
Claude Code from the phone: runs `claude -p` in one of your repos.

    /claude <repo> <task>     start       /claude resume [more]   continue the last session
    /claude                   status      /claude stop | log

Reading the repo and editing files in it run straight away (git can undo
them). Every other step is held until you tap /yes_N: commands that are not
read-only, files outside the repo, secrets files, the web. The "blocked" shell
list of brain/policy.py is refused outright.

The child process gets none of HoloDesk's keys, so it runs on your own Claude
Code sign-in, not on the API key in .env.
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path

from brain.memory import redact
from brain.policy import Risk, classify_shell

logger = logging.getLogger(__name__)

LOG = Path(__file__).resolve().parent.parent / "data" / "code_sessions.jsonl"
APPROVAL_TIMEOUT_SEC = 600
_PROGRESS_EVERY_SEC = 3
_PRIVATE_ENV = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|^TWILIO|^CLAUDE|^ANTHROPIC", re.I)
_SECRET_FILE = re.compile(r"(^|[\\/\s\"'=])\.env\b(?!\.example)|credentials|id_rsa|\.pem\b|\.key\b", re.I)
# Bash syntax classify_shell (written for PowerShell) does not split on.
_SHELL_TRICKS = re.compile(r"[<>(){}$`]|(?<!&)&(?!&)")
_READ_TOOLS = {"Read", "Glob", "Grep", "LS", "NotebookRead"}
_EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
_HARMLESS_TOOLS = {"TodoWrite", "TaskCreate", "TaskUpdate", "TaskList", "TaskGet", "ToolSearch"}

# "ask" outranks any allow rule in the repo's own settings, so nothing skips judge().
_SETTINGS = json.dumps({"permissions": {
    "ask": ["Bash", "PowerShell", "WebFetch", "WebSearch", "Agent", "Skill"],
    "deny": ["Read(**/.env)", "Read(**/.env.local)"]}})


def repos() -> dict[str, Path]:
    """HOLODESK_CODE_REPOS (paths split by ';'), else every git repo on the Desktop."""
    listed = [Path(p.strip()) for p in os.getenv("HOLODESK_CODE_REPOS", "").split(";") if p.strip()]
    if not listed:
        listed = sorted(p.parent for p in (Path.home() / "Desktop").glob("*/.git"))
    return {p.name.lower(): p for p in listed if p.is_dir()}


def judge(tool: str, args: dict, repo: Path) -> str:
    """'allow', 'ask' or 'deny' for one step Claude wants to take."""
    if tool in ("Bash", "PowerShell"):
        command = str(args.get("command") or "")
        risk = classify_shell(command)
        if risk == Risk.BLOCKED:
            return "deny"
        plain = not _SHELL_TRICKS.search(command) and not _SECRET_FILE.search(command)
        return "allow" if risk == Risk.SAFE and plain else "ask"
    if tool in _HARMLESS_TOOLS:
        return "allow"
    if tool in _READ_TOOLS | _EDIT_TOOLS:
        raw = str(args.get("file_path") or args.get("notebook_path") or args.get("path") or ".")
        root = repo.resolve()
        path = (root / raw).resolve()
        inside = path == root or root in path.parents
        # Hooks and settings in these folders run code later, so an edit there is not "just a file".
        config = tool in _EDIT_TOOLS and {".git", ".claude", ".vscode", ".github"} & set(path.parts[len(root.parts):])
        return "allow" if inside and not config and not _SECRET_FILE.search(str(path)) else "ask"
    return "ask"


def describe(tool: str, args: dict) -> str:
    what = next((args[k] for k in ("command", "file_path", "notebook_path", "pattern", "path", "url", "query",
                                   "description") if args.get(k)), "")
    if tool in _READ_TOOLS | _EDIT_TOOLS and ("/" in str(what) or "\\" in str(what)):
        what = Path(str(what)).name
    return redact(f"{tool} {what}".strip())


class CodeBridge:
    def __init__(self, call, send, halted=lambda: False, log: Path = LOG):
        self._call, self._send, self._halted, self._log_path = call, send, halted, log
        self._proc = None
        self._lock = threading.Lock()
        self._stopping = False
        self._ask_id = 0
        self._answer: bool | None = None
        self._answered = threading.Event()
        self._waiting = False
        self.busy = False
        self.repo: Path | None = None
        self.session = ""

    # ---------------------------------------------------------------- commands
    def handle(self, chat_id: int, text: str) -> None:
        rest = text.split(None, 1)[1].strip() if len(text.split(None, 1)) > 1 else ""
        word, _, more = rest.partition(" ")
        if not rest:
            return self._send(chat_id, self._status())
        if rest.lower() == "stop":
            return self._send(chat_id, "Stopped. /claude resume picks it up again." if self.stop() else "Nothing is running.")
        if rest.lower() == "log":
            rows = [r for r in self._rows() if r["event"] != "session"][-10:]
            return self._send(chat_id, "\n".join(f"{r['time'][11:16]} {r['repo']}: {r['event']} {r['text'][:160]}"
                                                 for r in rows) or "No sessions yet.")
        if word.lower() == "resume":
            last = next((r for r in reversed(self._rows()) if r["session"]), None)
            repo = repos().get(last["repo"].lower()) if last else None
            if repo is None:
                return self._send(chat_id, "There is no session to resume.")
            return self.start(chat_id, repo, more.strip() or "Continue where you stopped.", last["session"])
        # Longest name first: "study-helper-ui" before "study-helper".
        for name, repo in sorted(repos().items(), key=lambda kv: -len(kv[0])):
            if rest.lower().startswith(name + " "):
                return self.start(chat_id, repo, rest[len(name):].strip())
        self._send(chat_id, "Which repo? /claude <repo> <task>\n\n" + "\n".join(p.name for p in repos().values()))

    def answer(self, chat_id: int, command: str) -> None:
        """/yes_3 or /no_3. The number ties the tap to one question, so a late
        tap can never approve a different command."""
        word, _, number = command.lstrip("/").partition("_")
        if not self._waiting or number != str(self._ask_id):
            return self._send(chat_id, "That question is no longer open.")
        self._answer = word == "yes"
        self._answered.set()

    def stop(self) -> bool:
        proc, running = self._proc, self.busy
        self._stopping = True
        self._answered.set()
        if proc is not None and proc.poll() is None:
            # /T: a command Claude started must not outlive it.
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) if os.name == "nt" else proc.kill()
        return running

    # ---------------------------------------------------------------- running
    def start(self, chat_id: int, repo: Path, task: str, resume: str = "") -> None:
        if self._halted():
            return self._send(chat_id, "Halted. /resume first.")
        exe = shutil.which("claude") or shutil.which(str(Path.home() / ".local" / "bin" / "claude"))
        if not exe:
            return self._send(chat_id, "Claude Code is not installed on this laptop.")
        with self._lock:
            if self.busy:
                return self._send(chat_id, "Claude is already working. /claude stop ends it.")
            self.busy, self._stopping, self.repo, self.session = True, False, repo, resume
        command = [exe, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
                   "--permission-mode", "default", "--permission-prompt-tool", "stdio",
                   "--setting-sources", "project", "--strict-mcp-config", "--settings", _SETTINGS]
        if resume:
            command += ["--resume", resume]
        threading.Thread(target=self._run, args=(chat_id, command, task), daemon=True, name="claude-code").start()

    def _run(self, chat_id: int, command: list[str], task: str) -> None:
        steps: list[str] = []
        started, result = time.time(), None
        self._log("start", task)
        message = self._progress(chat_id, None, steps)
        shown = time.time()
        try:
            self._proc = subprocess.Popen(
                command, cwd=self.repo, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                env={k: v for k, v in os.environ.items() if not _PRIVATE_ENV.search(k)},
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            self._write({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": task}]}})
            last_line = ""
            for line in self._proc.stdout:
                try:
                    event = json.loads(line)
                except ValueError:
                    last_line = line.strip() or last_line
                    continue
                kind = event.get("type")
                if event.get("session_id") and event["session_id"] != self.session:
                    self.session = event["session_id"]
                    self._log("session", "")
                if kind == "control_request":
                    self._permission(chat_id, event)
                elif kind == "assistant":
                    for block in event.get("message", {}).get("content", []):
                        if block.get("type") == "tool_use":
                            steps.append(describe(block["name"], block.get("input") or {}))
                            self._log("step", steps[-1])
                    if steps and time.time() - shown > _PROGRESS_EVERY_SEC:
                        message, shown = self._progress(chat_id, message, steps), time.time()
                elif kind == "result":
                    result = event
                    self._proc.stdin.close()         # no more turns: lets it exit
            self._proc.wait(timeout=15)
            self._progress(chat_id, message, steps)
            if self._stopping:
                self._log("stopped", "")
            elif result is None or result.get("is_error"):
                why = str((result or {}).get("result") or last_line or "it ended without an answer")
                self._finish(chat_id, "failed", f"❌ Claude failed: {why[:600]}")
            else:
                self._finish(chat_id, "done", f"✅ {self.repo.name}, {time.time() - started:.0f}s, {len(steps)} steps\n\n"
                                              f"{result.get('result') or ''}")
        except Exception as e:
            logger.exception("Claude Code run failed")
            self.stop()
            self._finish(chat_id, "failed", f"❌ Claude failed: {e}")
        finally:
            self._proc, self.busy = None, False

    def _permission(self, chat_id: int, event: dict) -> None:
        request = event.get("request") or {}
        if request.get("subtype") != "can_use_tool":
            return
        tool, args = request.get("tool_name", ""), request.get("input") or {}
        verdict = "deny" if self._halted() or self._stopping else judge(tool, args, self.repo)
        if verdict == "ask":
            verdict = "allow" if self._ask(chat_id, tool, args) else "deny"
        answer = {"behavior": "allow", "updatedInput": args} if verdict == "allow" else {
            "behavior": "deny", "message": "The user said no to this step. Do not try it another way; "
                                           "carry on without it or say what is left."}
        self._write({"type": "control_response", "response": {
            "subtype": "success", "request_id": event.get("request_id"), "response": answer}})

    def _ask(self, chat_id: int, tool: str, args: dict) -> bool:
        self._ask_id += 1
        self._answer = None
        self._answered.clear()
        self._waiting = True
        # The whole input, not a summary: a command cut short could hide what it does.
        what = redact(str(args.get("command") or json.dumps(args, ensure_ascii=False, indent=1)))
        self._log("ask", f"{tool}: {what[:500]}")
        self._send(chat_id, f"⚠️ {self.repo.name}: Claude wants to use {tool}\n\n{what}\n\n"
                            f"/yes_{self._ask_id}   or   /no_{self._ask_id}")
        self._answered.wait(APPROVAL_TIMEOUT_SEC)
        self._waiting = False
        ok = self._answer is True and not self._stopping and not self._halted()
        self._log("answer", "yes" if ok else "no")
        if self._answer is None and not self._stopping:
            self._send(chat_id, "No answer in 10 minutes, so I said no to that step.")
        return ok

    # ---------------------------------------------------------------- output
    def _write(self, obj: dict) -> None:
        self._proc.stdin.write(json.dumps(obj) + "\n")
        self._proc.stdin.flush()

    def _progress(self, chat_id: int, message, steps: list[str]):
        """One message that is edited as work goes on, not one message per step."""
        text = f"🛠 {self.repo.name}: {len(steps)} steps\n" + "\n".join(f"• {s[:90]}" for s in steps[-6:])
        try:
            if message is None:
                return self._call("sendMessage", chat_id=chat_id, text=text)["message_id"]
            self._call("editMessageText", chat_id=chat_id, message_id=message, text=text)
        except Exception as e:                       # "message is not modified" lands here too
            logger.debug("progress message: %s", e)
        return message

    def _finish(self, chat_id: int, event: str, text: str) -> None:
        text = redact(text)
        self._log(event, text[:500])
        self._send(chat_id, text)

    def _status(self) -> str:
        if self.busy:
            return f"Claude is working in {self.repo.name}" + (f", waiting for /yes_{self._ask_id}." if self._waiting else ".")
        return ("/claude <repo> <task>\n/claude resume [more]\n/claude stop\n/claude log\n\nRepos: "
                + ", ".join(p.name for p in repos().values()))

    def _log(self, event: str, text: str) -> None:
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        with self._log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"time": datetime.now().isoformat(timespec="seconds"), "repo": self.repo.name,
                                "session": self.session, "event": event, "text": redact(text)}, ensure_ascii=False) + "\n")

    def _rows(self) -> list[dict]:
        try:
            return [json.loads(line) for line in self._log_path.read_text(encoding="utf-8").splitlines()]
        except FileNotFoundError:
            return []
