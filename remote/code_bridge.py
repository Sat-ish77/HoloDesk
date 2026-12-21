"""
Claude Code and Codex from the phone, in one of your repos.

    /claude <repo> <task>     start       /claude resume [more]   continue the last session
    /claude                   status      /claude stop | log      (/codex works the same)

Reading the repo and editing files in it run straight away (git can undo
them). Every other step is held until you tap /yes_N: commands that are not
read-only, files outside the repo, secrets files, the web. The "blocked" shell
list of brain/policy.py is refused outright.

The child process gets none of HoloDesk's keys, so each runs on your own
sign-in (Claude Code, ChatGPT), not on the API keys in .env.
"""

from __future__ import annotations

import itertools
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
from brain.policy import ONE_SHOT, Risk, classify_shell, plain_list, shell_effects

logger = logging.getLogger(__name__)

LOG = Path(__file__).resolve().parent.parent / "data" / "code_sessions.jsonl"
APPROVAL_TIMEOUT_SEC = 600
_PROGRESS_EVERY_SEC = 3
_PRIVATE_ENV = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|^TWILIO|^CLAUDE|^ANTHROPIC", re.I)
_SECRET_FILE = re.compile(r"(^|[\\/\s\"'=])\.env\b(?!\.example)|credentials|id_rsa|\.pem\b|\.key\b", re.I)
_ON_PLAN = "Coding only runs on your plan here. Sign out, then sign in with your Claude or ChatGPT account."
# Bash syntax classify_shell (written for PowerShell) does not split on.
_SHELL_TRICKS = re.compile(r"""[<>(){}$`]|(?<!&)&(?!&)|\\["']""")
_READ_TOOLS = {"Read", "Glob", "Grep", "LS", "NotebookRead"}
_EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
# Not from 1: after a restart an old "/yes_1" in the chat would answer a new question.
_question_numbers = itertools.count(int(time.time()) % 90000 + 10000)
_HARMLESS_TOOLS = {"TodoWrite", "TaskCreate", "TaskUpdate", "TaskList", "TaskGet", "ToolSearch"}

# "ask" outranks any allow rule in the repo's own settings, so nothing skips judge().
_SETTINGS = json.dumps({"permissions": {
    "ask": ["Bash", "PowerShell", "WebFetch", "WebSearch", "Agent", "Skill"],
    "deny": ["Read(**/.env)", "Read(**/.env.local)"]}})


def resets_at(text: str) -> float:
    """When a used-up plan opens again, from the tool's own words, or 0."""
    if not re.search(r"limit", text, re.I):
        return 0
    if m := re.search(r"limit reached\|(\d{10})", text):
        return float(m[1])
    now = datetime.now()
    if m := re.search(r"(?:resets|try again)(?: at)? (\d{1,2})(?::(\d\d))?\s*([ap]m)", text, re.I):
        at = now.replace(hour=int(m[1]) % 12 + 12 * (m[3].lower() == "pm"), minute=int(m[2] or 0), second=0, microsecond=0)
        return at.timestamp() + 86400 * (at <= now)
    if m := re.search(r"try again in (?:(\d+) days?)?[ ,]*(?:(\d+) hours?)?[ ,]*(?:(\d+) min\w*)?", text, re.I):
        return time.time() + int(m[1] or 0) * 86400 + int(m[2] or 0) * 3600 + int(m[3] or 0) * 60 if any(m.groups()) else 0
    return 0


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


def effects(tool: str, args: dict) -> set[str]:
    """What a step does, in everyday words. The exact command is in the log file."""
    if tool in ("Bash", "PowerShell"):
        return shell_effects(str(args.get("command") or ""))
    if tool in _READ_TOOLS | _EDIT_TOOLS:
        name = Path(str(args.get("file_path") or args.get("notebook_path") or args.get("path") or ".")).name
        return {f"{'change' if tool in _EDIT_TOOLS else 'read'} the private or outside file {name}"}
    return {"look something up online" if tool in ("WebFetch", "WebSearch") else f"use its {tool} tool"}


def describe(tool: str, args: dict) -> str:
    if tool in ("Bash", "PowerShell", "Shell"):
        command = str(args.get("command") or "")
        return "Look something up" if classify_shell(command) == Risk.SAFE else plain_list(shell_effects(command)).capitalize()
    what = next((args[k] for k in ("command", "file_path", "notebook_path", "pattern", "path", "url", "query",
                                   "description") if args.get(k)), "")
    if tool in _READ_TOOLS | _EDIT_TOOLS and ("/" in str(what) or "\\" in str(what)):
        what = Path(str(what)).name
    return redact(f"{tool} {what}".strip())


class CodeBridge:
    command, name = "claude", "Claude"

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
        self._later: threading.Timer | None = None      # ponytail: lost when the daemon restarts; /claude resume does the same by hand
        self.repo: Path | None = None
        self.session = ""

    # ---------------------------------------------------------------- commands
    def handle(self, chat_id: int, text: str) -> None:
        rest = text.split(None, 1)[1].strip() if len(text.split(None, 1)) > 1 else ""
        word, _, more = rest.partition(" ")
        if not rest:
            return self._send(chat_id, self._status())
        if rest.lower() == "stop" and self._later:
            self._later.cancel()
            self._later = None
            return self._send(chat_id, f"I won't carry on by myself. /{self.command} resume does it.")
        if rest.lower() == "stop":
            return self._send(chat_id, f"Stopped. /{self.command} resume picks it up again." if self.stop() else "Nothing is running.")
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
        self._send(chat_id, f"Which repo? /{self.command} <repo> <task>\n\n" + "\n".join(p.name for p in repos().values()))

    def answer(self, command: str) -> bool:
        """/yes_3 or /no_3. The number ties the tap to one question, so a late
        tap can never approve a different command. False: not my question."""
        word, _, number = command.lstrip("/").partition("_")
        if not self._waiting or number != str(self._ask_id):
            return False
        self._answer = word == "yes"
        self._answered.set()
        return True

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
        exe = shutil.which(self.command) or shutil.which(str(Path.home() / ".local" / "bin" / self.command))
        if not exe:
            return self._send(chat_id, f"{self.name} is not installed on this laptop.")
        with self._lock:
            if self.busy:
                return self._send(chat_id, f"{self.name} is already working. /{self.command} stop ends it.")
            self.busy, self._stopping, self.repo, self.session = True, False, repo, resume
        threading.Thread(target=self._run, args=(chat_id, self._arguments(exe, resume), task), daemon=True,
                         name=f"{self.command}-code").start()

    def _carry_on(self, chat_id: int, repo: Path, session: str) -> None:
        self._later = None
        if not self._halted() and not self.busy:
            self.start(chat_id, repo, "Continue where you stopped.", session)

    def _arguments(self, exe: str, resume: str) -> list[str]:
        command = [exe, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
                   "--permission-mode", "default", "--permission-prompt-tool", "stdio",
                   "--setting-sources", "project", "--strict-mcp-config", "--settings", _SETTINGS]
        if resume:
            command += ["--resume", resume]
        return command

    def _run(self, chat_id: int, command: list[str], task: str) -> None:
        self._steps, self._message, self._shown, self._granted = [], None, 0.0, None
        started = time.time()
        self._log("start", task)
        try:
            self._show(chat_id)
            self._proc = subprocess.Popen(
                command, cwd=self.repo, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                env={k: v for k, v in os.environ.items() if not _PRIVATE_ENV.search(k)},
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            ok, answer = self._talk(chat_id, task)
            self._proc.stdin.close()         # no more turns: lets it exit
            self._proc.wait(timeout=15)
            self._show(chat_id, last=True)
            if self._stopping:
                self._log("stopped", "")
            elif ok:
                self._finish(chat_id, "done", f"✅ {self.repo.name}, {time.time() - started:.0f}s, "
                                              f"{len(self._steps)} steps\n\n{answer}")
            elif (when := resets_at(answer)) and self.session:
                repo, session = self.repo, self.session
                self._later = threading.Timer(max(60, when - time.time() + 60), self._carry_on, (chat_id, repo, session))
                self._later.daemon = True
                self._later.start()
                self._finish(chat_id, "limit", f"⏳ {self.name}'s plan is used up for now. I carry on in {repo.name} by myself at "
                                               f"{time.strftime('%H:%M', time.localtime(when + 60))}. /{self.command} stop cancels that.")
            else:
                self._finish(chat_id, "failed", f"❌ {self.name} failed: {answer[:600]}")
        except Exception as e:
            if self._stopping:               # /stop closed the pipe under us
                self._log("stopped", "")
            else:
                logger.exception("%s run failed", self.name)
                self.stop()
                self._finish(chat_id, "failed", f"❌ {self.name} failed: {e}")
        finally:
            self._proc, self.busy = None, False

    def _events(self):
        """Its JSON lines. Anything else is kept for the error message."""
        self._noise = ""
        for line in self._proc.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                event = None
            if isinstance(event, dict):
                yield event
            else:
                self._noise = line.strip() or self._noise

    def _talk(self, chat_id: int, task: str) -> tuple[bool, str]:
        """One task, start to end: (worked, answer or reason)."""
        self._write({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": task}]}})
        for event in self._events():
            kind = event.get("type")
            self._remember(event.get("session_id"))
            if event.get("subtype") == "init" and event.get("apiKeySource", "none") != "none":
                self.stop()
                return False, f"it is signed in with an API key, which is paid per use. {_ON_PLAN}"
            if kind == "control_request":
                request = event.get("request") or {}
                if request.get("subtype") != "can_use_tool":
                    continue
                tool, args = request.get("tool_name", ""), request.get("input") or {}
                answer = {"behavior": "allow", "updatedInput": args} if self._may(chat_id, tool, args) else {
                    "behavior": "deny", "message": "Not allowed: the user is asked once per task, and their answer did not cover "
                                                   "this step. Do not try it another way; carry on without it or say what is left."}
                self._write({"type": "control_response", "response": {
                    "subtype": "success", "request_id": event.get("request_id"), "response": answer}})
            elif kind == "assistant":
                for block in event.get("message", {}).get("content", []):
                    if block.get("type") == "tool_use":
                        self._step(chat_id, describe(block["name"], block.get("input") or {}))
            elif kind == "result":
                return not event.get("is_error"), str(event.get("result") or "")
        return False, self._noise or "it ended without an answer"

    def _remember(self, session: str | None) -> None:
        if session and session != self.session:
            self.session = session
            self._log("session", "")

    def _step(self, chat_id: int, text: str) -> None:
        self._steps.append(text)
        self._log("step", text)
        self._show(chat_id)

    def _may(self, chat_id: int, tool: str, args: dict) -> bool:
        if self._halted() or self._stopping:
            return False
        verdict = judge(tool, args, self.repo)
        if verdict != "ask":
            return verdict == "allow"
        wants = effects(tool, args)
        if self._granted is None:            # one question per run; its answer covers the kinds of step it named
            ok = self._ask(chat_id, tool, args, wants)
            self._granted = wants - ONE_SHOT if ok else set()
            return ok
        ok = wants <= self._granted
        self._log("covered" if ok else "refused", plain_list(wants))
        return ok

    def _ask(self, chat_id: int, tool: str, args: dict, wants: set[str]) -> bool:
        self._ask_id = next(_question_numbers)
        self._answer = None
        self._answered.clear()
        self._waiting = True
        what = plain_list(wants)
        self._log("ask", what, raw=str(args.get("command") or json.dumps(args, ensure_ascii=False))[:2000])
        once = wants & ONE_SHOT
        self._send(chat_id, f"⚠️ {self.name} wants to {what} in {self.repo.name}.\n\nI only ask once per task. Yes covers "
                            "more steps of the same kind" + (f", but it may {plain_list(once)} only this one time" if once else
                                                             ", but never deleting, publishing or closing programs")
                            + f".\n\n/yes_{self._ask_id}   or   /no_{self._ask_id}")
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

    def _show(self, chat_id: int, last: bool = False) -> None:
        """One message that is edited as work goes on, not one message per step."""
        if not last and time.time() - self._shown < _PROGRESS_EVERY_SEC:
            return
        self._shown = time.time()
        text = f"🛠 {self.name} in {self.repo.name}: {len(self._steps)} steps\n" + "\n".join(
            f"• {s[:90]}" for s in self._steps[-6:])
        try:
            if self._message is None:
                self._message = self._call("sendMessage", chat_id=chat_id, text=text)["message_id"]
            else:
                self._call("editMessageText", chat_id=chat_id, message_id=self._message, text=text)
        except Exception as e:                       # "message is not modified" lands here too
            logger.debug("progress message: %s", e)

    def _finish(self, chat_id: int, event: str, text: str) -> None:
        text = redact(text)
        self._log(event, text[:500])
        self._send(chat_id, text)

    def _status(self) -> str:
        if self.busy:
            return f"{self.name} is working in {self.repo.name}" + (f", waiting for /yes_{self._ask_id}." if self._waiting else ".")
        c = self.command
        return (f"/{c} <repo> <task>\n/{c} resume [more]\n/{c} stop\n/{c} log\n\nRepos: "
                + ", ".join(p.name for p in repos().values()))

    def _log(self, event: str, text: str, raw: str = "") -> None:
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        with self._log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"time": datetime.now().isoformat(timespec="seconds"), "agent": self.command, "repo": self.repo.name,
                                "session": self.session, "event": event, "text": redact(text),
                                **({"raw": redact(raw)} if raw else {})}, ensure_ascii=False) + "\n")

    def _rows(self) -> list[dict]:
        try:
            rows = [json.loads(line) for line in self._log_path.read_text(encoding="utf-8").splitlines()]
        except FileNotFoundError:
            return []
        return [r for r in rows if r.get("agent", "claude") == self.command]


class CodexBridge(CodeBridge):
    """Codex through `codex app-server` (JSON-RPC over stdio): `codex exec`
    has no way to ask for approval. "untrusted" makes it ask before every
    command it does not know to be read-only, and judge() decides from there."""
    command, name = "codex", "Codex"

    def _arguments(self, exe: str, resume: str) -> list[str]:
        self._resume = resume
        return [exe, "app-server"]

    def _talk(self, chat_id: int, task: str) -> tuple[bool, str]:
        try:
            paid = bool(json.loads((Path.home() / ".codex" / "auth.json").read_text(encoding="utf-8")).get("OPENAI_API_KEY"))
        except (OSError, ValueError):
            paid = False
        if paid:
            return False, f"it is signed in with an API key, which is paid per use. {_ON_PLAN}"
        options = {"cwd": str(self.repo), "approvalPolicy": "untrusted", "approvalsReviewer": "user",
                   "sandbox": "workspace-write",
                   # No desktop plugins (computer use, browser): their calls would not come through judge().
                   "config": {"features": {"plugins": False, "apps": False, "computer_use": False,
                                           "browser_use": False, "browser_use_external": False}, "mcp_servers": {}}}
        self._write({"id": 0, "method": "initialize", "params": {
            "clientInfo": {"name": "holodesk", "title": "HoloDesk", "version": "1"}}})
        self._write({"method": "initialized"})
        self._write({"id": 1, "method": "thread/resume" if self._resume else "thread/start",
                     "params": {**options, "threadId": self._resume} if self._resume else options})
        changes: dict[str, list[str]] = {}
        answer = ""
        for event in self._events():
            method, params = event.get("method"), event.get("params") or {}
            if "error" in event and not method:
                return False, str((event["error"] or {}).get("message") or event["error"])
            if event.get("id") == 1 and not method:
                self._remember(event["result"]["thread"]["id"])
                self._write({"id": 2, "method": "turn/start", "params": {
                    "threadId": self.session, "input": [{"type": "text", "text": task}]}})
            elif method == "item/started":
                item = params.get("item") or {}
                if item.get("type") == "commandExecution":
                    self._step(chat_id, describe("Shell", {"command": plain_command(item.get("command") or "")}))
                elif item.get("type") == "fileChange":
                    changes[item["id"]] = [c["path"] for c in item.get("changes") or []]
                    self._step(chat_id, "Edit " + ", ".join(Path(c).name for c in changes[item["id"]]))
            elif method == "item/completed" and (params.get("item") or {}).get("type") == "agentMessage":
                answer = params["item"].get("text") or answer
            elif method == "turn/completed":
                turn = params.get("turn") or {}
                return turn.get("status") == "completed", str((turn.get("error") or {}).get("message") or answer)
            elif method and "id" in event:
                self._write({"id": event["id"], **self._decide(chat_id, method, params, changes)})
        return False, self._noise or "it ended without an answer"

    def _decide(self, chat_id: int, method: str, params: dict, changes: dict) -> dict:
        if method == "item/commandExecution/requestApproval" and params.get("command"):
            ok = self._may(chat_id, "Bash", {"command": plain_command(params["command"])})
        elif method == "item/fileChange/requestApproval" and not params.get("grantRoot"):
            paths = changes.get(params.get("itemId")) or []
            ok = bool(paths) and all(self._may(chat_id, "Edit", {"file_path": p}) for p in paths)
        else:       # wider permissions, sign-in tokens, other tools: not from the phone
            logger.info("Codex asked for %s; refused", method)
            if not method.endswith("requestApproval") or "permissions" in method:
                return {"error": {"code": -32601, "message": "not available here"}}
            ok = False
        return {"result": {"decision": "accept" if ok else "decline"}}


def plain_command(command: str) -> str:
    """The command inside Codex's `powershell.exe -Command '...'` wrapper. Only
    a wrapper that is exactly that: anything else is judged as it stands."""
    m = re.fullmatch(r"""\s*(?:"[^"&|;]*[\\/](?:powershell|pwsh|bash|cmd)(?:\.exe)?"|"""
                     r"""(?:[^\s"'&|;]*[\\/])?(?:powershell|pwsh|bash|cmd)(?:\.exe)?)\s+(?:-NoProfile\s+)?"""
                     r"""(?:-Command|-lc|-c|/c)\s+(['"]?)(.*)\1\s*""", command, re.S | re.I)
    return m[2] if m else command
