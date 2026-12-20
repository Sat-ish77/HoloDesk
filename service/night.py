"""
The night shift: small coding tasks from data/backlog.md, done by Claude Code
or Codex while you sleep, with the subscription you already have.

    - [ ] holodesk-main: make the help text shorter | test: python -m pytest -q tests/test_remote.py

The top line goes first. You, or any other assistant, write the list; one
"/night add <repo>: <task> | test: <command>" does it from the phone.

Each task gets its own copy of the repo on its own branch (night/...). Nobody is
awake to ask, so every step that would need a yes is refused. Work is committed
only when its test passes and no key is in it. Nothing is pushed or deployed.
"""

from __future__ import annotations

import logging
import os
import re
import subprocess
from datetime import date, datetime
from pathlib import Path

from remote.code_bridge import _PRIVATE_ENV, CodeBridge, CodexBridge, repos

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
BACKLOG = ROOT / "data" / "backlog.md"
COPIES = Path.home() / ".holodesk-night"
TASKS_A_NIGHT = 3
STOP_AT = 70                    # percent of the plan's limit: the rest is yours for the day
LAST_HOUR = 5
_LINE = re.compile(r"^- \[ \] ([\w.-]+):\s*(.+?)(?:\s*\|\s*test:\s*(.+))?$")
_KEYS = re.compile(r"sk-[A-Za-z0-9_-]{24,}|gsk_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_-]{30,}|\d{9,10}:[A-Za-z0-9_-]{35}|BEGIN [A-Z ]*PRIVATE KEY")
_LIMIT = re.compile(r"(usage|rate|session|weekly|5-hour) limit|limit (reached|will reset)|too many requests", re.I)


def used_percent(event: dict) -> float:
    """How much of the plan's limit an event says is used; 0 when it says nothing."""
    found = [0.0]

    def walk(value, name=""):
        if isinstance(value, dict):
            for k, v in value.items():
                walk(v, k)
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            if name in ("usedPercent", "used_percent"):
                found.append(float(value))
            elif name == "utilization":
                found.append(float(value) * (100 if value <= 1 else 1))
    walk(event)
    return max(found)


class Quiet:
    """A bridge for a run nobody watches: no messages, no questions, and it keeps an eye on the limit."""

    def __init__(self, halted):
        super().__init__(lambda *a, **k: {}, lambda *a, **k: None, halted=halted)
        self.used, self.result = 0.0, (False, "it ended without an answer")

    def _ask(self, chat_id, tool, args, wants) -> bool:
        return False

    def _show(self, chat_id, last=False) -> None:
        pass

    def _events(self):
        for event in super()._events():
            if "limit" in str(event.get("type") or event.get("method") or "").lower():
                self.used = max(self.used, used_percent(event))
            yield event

    def _finish(self, chat_id, event, text) -> None:
        self.result = event == "done", text
        super()._log(event, text)

    def work(self, repo: Path, task: str) -> tuple[bool, str]:
        import shutil
        exe = shutil.which(self.command) or shutil.which(str(Path.home() / ".local" / "bin" / self.command))
        if not exe:
            return False, f"{self.name} is not installed."
        self.busy, self._stopping, self.repo, self.session = True, False, repo, ""
        self._run(0, self._arguments(exe, ""), task)
        return self.result


class QuietClaude(Quiet, CodeBridge):
    pass


class QuietCodex(Quiet, CodexBridge):
    pass


def sh(command, cwd: Path, seconds: int = 60) -> tuple[int, str]:
    try:
        done = subprocess.run(command, cwd=cwd, shell=isinstance(command, str), capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=seconds, env={k: v for k, v in os.environ.items() if not _PRIVATE_ENV.search(k)},
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return done.returncode, (done.stdout + done.stderr).strip()
    except subprocess.TimeoutExpired:
        return 1, f"it took longer than {seconds // 60} minutes"


class Night:
    def __init__(self, store, halted=lambda: False, workers=None, path: Path = BACKLOG):
        self.store, self.halted, self.path = store, halted, path
        self.workers = workers or [lambda: QuietClaude(halted), lambda: QuietCodex(halted)]

    def open(self) -> list[dict]:
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            return []
        return [{"line": line, "repo": m[1], "task": m[2], "test": m[3] or ""} for line in lines if (m := _LINE.match(line))]

    def handle(self, text: str, run=None) -> str:
        """/night, /night add repo: task | test: command, /night run"""
        rest = text.partition(" ")[2].strip()
        if rest.lower().startswith("add "):
            line = "- [ ] " + " ".join(rest[4:].split())
            if not (m := _LINE.match(line)) or m[1].lower() not in repos():
                return "Write it like this: /night add holodesk-main: make the help text shorter | test: python -m pytest -q\nRepos: " + ", ".join(repos())
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(line + "\n")
            return f"Added. {len(self.open())} task(s) for the night."
        if rest.lower() == "run":
            return self.shift(run)
        todo = self.open()
        return ("Tonight, in this order:\n" + "\n".join(f"{n}. {t['repo']}: {t['task'][:100]}" for n, t in enumerate(todo[:8], 1)) if todo else
                "The night list is empty. /night add <repo>: <task> | test: <command>") + (f"\n\nLast night:\n{said}" if (said := self.report()) else "")

    def report(self) -> str:
        last = self.store.note("night") or {}
        return last.get("text", "") if last.get("day") == str(date.today()) else ""

    def shift(self, run) -> str:
        """Used as a saved task: a restart does not repeat a finished item."""
        lines, used = [], 0.0
        for item in self.open()[:TASKS_A_NIGHT]:
            if self.halted() or run.background and datetime.now().hour >= LAST_HOUR:
                lines.append("Stopped: the night is over." if not self.halted() else "Stopped by you.")
                break
            got = run.step(f"{item['repo']}: {item['task'][:50]}", lambda item=item: self.one(item))
            used = max(used, got["used"])
            lines.append(got["text"])
            if got["limit"]:
                lines.append("Stopped early to leave you enough of the plan for today.")
                break
        if not lines:
            return ""
        lines.append(f"Plan used: {used:.0f}%" if used else "Plan used: the tools did not say.")
        left = self.open()
        lines.append("Next: " + (f"{left[0]['repo']}: {left[0]['task'][:80]}" if left else "the list is empty"))
        text = "\n".join(lines)
        self.store.note("night", {"day": str(date.today()), "text": text})
        return text

    def one(self, item: dict) -> dict:
        name = f"{item['repo']}: {item['task'][:70]}"
        repo = repos().get(item["repo"].lower())
        if not repo:
            return self._done(item, f"❌ {name}. I don't know that repo.")
        branch = f"night/{date.today()}-" + "-".join(re.findall(r"[a-z0-9]+", item["task"].lower())[:5])
        copy = COPIES / f"{repo.name}-{branch.split('/')[1]}"
        COPIES.mkdir(exist_ok=True)
        code, said = sh(["git", "worktree", "add", "-b", branch, str(copy), "HEAD"], repo)
        if code:
            return self._done(item, f"❌ {name}. No copy of the repo: {said[-120:]}")
        ask = (f"{item['task']}\n\nKeep it small and finish it. You are in a separate copy of the repo. Nobody can answer questions, so a step that "
               "needs approval is refused: work around it. Do not commit or push; that is done for you." + (f" It must pass: {item['test']}" if item["test"] else ""))
        ok, answer, used, limit = False, "", 0.0, False
        for make in self.workers:               # the second one only when the first has no quota left
            worker = make()
            ok, answer = worker.work(copy, ask)
            used, limit = max(used, worker.used), worker.used >= STOP_AT or not ok and bool(_LIMIT.search(answer))
            if ok or not limit:
                break
        return {**self._review(item, name, repo, copy, branch, ok, answer), "used": used, "limit": limit}

    def _review(self, item: dict, name: str, repo: Path, copy: Path, branch: str, ok: bool, answer: str) -> dict:
        sh(["git", "add", "-A"], copy)
        diff, stat = sh(["git", "diff", "--cached"], copy)[1], sh(["git", "diff", "--cached", "--shortstat"], copy)[1]
        if not diff:
            sh(["git", "worktree", "remove", "--force", str(copy)], repo)
            sh(["git", "branch", "-D", branch], repo)
            return self._done(item, f"{'➖' if ok else '❌'} {name}. Nothing changed. {' '.join(answer.split())[:160]}", keep=not ok)
        if _KEYS.search(diff):
            return self._done(item, f"❌ {name}. Not committed: the change has something like a key in it. It is in {copy}")
        failed, said = sh(item["test"], copy, 600) if item["test"] else (0, "")
        if failed or not ok:
            return self._done(item, f"❌ {name}. Not committed: {'the test fails' if failed else 'it did not finish'}. {said[-160:]}\nIt is in {copy}")
        sh(["git", "commit", "-q", "-m", f"{item['task'][:70]}\n\nMade overnight by HoloDesk's coding queue; review before merging."], copy)
        commit = sh(["git", "rev-parse", "--short", "HEAD"], copy)[1]
        sh(["git", "worktree", "remove", "--force", str(copy)], repo)       # the branch keeps the work
        return self._done(item, f"✅ {name}. {commit} on {branch},{stat}. " + ("Test passed." if item["test"] else "No test was given: read it before you merge."))

    def _done(self, item: dict, text: str, keep: bool = False) -> dict:
        if not keep:
            whole = self.path.read_text(encoding="utf-8")
            mark = "- [x] " if text.startswith(("✅", "➖")) else "- [!] "
            self.path.write_text(whole.replace(item["line"], mark + item["line"][6:], 1), encoding="utf-8")
        return {"text": text, "used": 0.0, "limit": False}
