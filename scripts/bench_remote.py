"""Before/after benchmark: the same 5 remote tasks, each with a machine check.

    python scripts\\bench_remote.py --out evals\\bench_after.json
    python scripts\\bench_remote.py --tree C:\\path\\to\\other\\checkout --out before.json

--tree runs another checkout's code with this checkout's .env, so an old
commit and the new one are measured by the same script. The laptop's screen is
in use while it runs. Replies are never printed: the Gmail task would put
private mail in the output.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import unquote_plus

HERE = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tree", default=str(HERE))
    parser.add_argument("--out", required=True)
    parser.add_argument("--runs", type=int, default=2)
    parser.add_argument("--only", default="")
    args = parser.parse_args()
    out = Path(args.out).resolve()

    from dotenv import load_dotenv
    load_dotenv(HERE / ".env")
    tree = Path(args.tree).resolve()
    os.chdir(tree)
    sys.path[:0] = [str(tree), str(tree / "scripts")]
    import live_tasks as live
    from brain.bootstrap import build_engine
    from brain.memory import MemoryStore
    from brain.tools import desktop

    def title_in_front() -> str:
        import win32gui
        return win32gui.GetWindowText(win32gui.GetForegroundWindow())

    def close_calculator(run):
        import win32con
        import win32gui
        for hwnd, title in desktop._visible_windows():
            if title == "Calculator":
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
        time.sleep(1)

    def check_open(run):
        time.sleep(1)
        front = title_in_front()
        return front == "Calculator", "Calculator in front" if front == "Calculator" else "Calculator not in front"

    def check_gmail(run):
        url = unquote_plus(live.page().get("url", "")).lower()
        ok = "mail.google.com" in url and "#search/" in url and "github" in url.split("#search/")[-1]
        return ok, "Gmail shows the search" if ok else f"not on a Gmail search ({url.split('#')[0][:50]})"

    def check_elevateu(run):
        got = live.page("() => [...document.querySelectorAll('input')].map(i => i.value).join('|')")
        url, boxes, text = unquote_plus(got.get("url", "")).lower(), (got.get("value") or "").lower(), got.get("text", "").lower()
        if "elevateu" not in url:
            return False, f"not on ElevateU ({url[:50]})"
        if "login" in url or "signup" in url or "sign-in" in url:
            return False, "stopped at the ElevateU sign-in page"
        searched = "data analyst" in boxes or "data analyst" in url
        return searched and "data analyst" in text, f"searched: {searched}; results mention it: {'data analyst' in text}"

    def check_form(run):
        state = live.page("() => [document.getElementById('country').value, "
                          "document.getElementById('save').textContent].join('|')").get("value")
        return state == "United States|Saved", f"page state {state!r}"

    T = live.Task
    tasks = [
        T(1, "Open app (in front)", ["open calculator"], check_open, setup=close_calculator,
          cleanup=close_calculator, timeout=60),
        T(2, "Gmail search", ["search my Gmail for github"], check_gmail, timeout=90),
        T(3, "ElevateU search", ["go to www.elevateuapp.org and search the jobs for data analyst"],
          check_elevateu, timeout=120),
        T(4, "Form fill", ["on this page choose United States as the country and save the changes"],
          check_form, setup=lambda run: live.open_fixture("form.html"), timeout=90),
    ]
    only = {int(n) for n in args.only.split(",") if n.strip()}
    rows = []

    def record(number, name, run_no, ok, seconds, steps, detail):
        rows.append({"task": number, "name": name, "run": run_no, "ok": ok, "seconds": round(seconds, 1),
                     "steps": steps, "detail": detail})
        out.write_text(json.dumps(rows, indent=1), encoding="utf-8")     # kept if a later task hangs

    engine = build_engine()
    for task in tasks:
        if only and task.id not in only:
            continue
        for run_no in range(1, args.runs + 1):
            engine.memory = MemoryStore(":memory:")
            run = live.Run(marker="bench")
            try:
                ok, detail = live.run_task(engine, task, run)
            except Exception as e:
                ok, detail = False, f"{type(e).__name__}: {str(e)[:120]}"
            record(task.id, task.name, run_no, ok, run.seconds, len(run.tools), detail)

    if not only or 5 in only:
        record(5, "Claude Code task", 1, *claude_code_task(engine))
    return 0


def claude_code_task(engine) -> tuple[bool, float, int, str]:
    """'/claude' sent through the Telegram bridge, in a throwaway repo. The
    check is the file on disk, not what Claude says."""
    import subprocess
    from remote.telegram_bridge import TelegramBridge
    sent = []
    bridge = TelegramBridge(engine, "0:bench", {1}, session=SimpleNamespace(
        post=lambda url, json=None, **k: (sent.append((json or {}).get("text", "")),
                                          SimpleNamespace(json=lambda: {"ok": True, "result": {"message_id": 1}}))[1]))
    bridge.running = True
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo = Path(tmp) / "bench-repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=False)
        os.environ["HOLODESK_CODE_REPOS"] = str(repo)
        started = time.time()
        bridge.process({"chat_id": 1, "voice": None, "command": "/claude",
                        "text": "/claude bench-repo create hello.txt containing exactly the word hi"})
        coder = getattr(bridge, "coders", {}).get("claude")
        while coder is not None and coder.busy and time.time() - started < 150:
            time.sleep(0.5)
        seconds = time.time() - started
        target = repo / "hello.txt"
        ok = target.is_file() and target.read_text(encoding="utf-8", errors="replace").strip() == "hi"
    return ok, seconds, len(sent), "file is there with the right content" if ok else (sent[-1][:110] if sent else "no answer")


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    os._exit(code)      # the browser worker thread would keep the process alive
