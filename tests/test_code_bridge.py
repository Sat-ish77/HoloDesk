"""Claude Code from Telegram: what runs, what is held, and who may answer."""
import json
import subprocess
import sys
import time

import pytest

from brain.policy import Risk, classify_shell
from remote import code_bridge
from remote.code_bridge import CodeBridge, judge, repos
from test_remote import make_bridge, update

# Speaks Claude Code's stream-json protocol: asks for one command, then reports the answer it got.
FAKE = r'''
import json, sys, os
def out(o): print(json.dumps(o), flush=True)
task = json.loads(sys.stdin.readline())["message"]["content"][0]["text"]
out({"type": "system", "subtype": "init", "session_id": "s-1"})
out({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "npm install"}}]}})
out({"type": "control_request", "request_id": "r1", "request": {"subtype": "can_use_tool", "tool_name": "Bash", "input": {"command": "npm install"}}})
got = json.loads(sys.stdin.readline())["response"]["response"]["behavior"]
out({"type": "result", "session_id": "s-1", "result": f"{task}: {got}; key visible: {'OPENAI_API_KEY' in os.environ}"})
'''


@pytest.fixture
def rig(tmp_path, monkeypatch):
    repo = tmp_path / "demo"
    repo.mkdir()
    (tmp_path / "fake.py").write_text(FAKE, encoding="utf-8")
    monkeypatch.setenv("HOLODESK_CODE_REPOS", str(repo))
    monkeypatch.setenv("OPENAI_API_KEY", "not-for-the-child")
    monkeypatch.setattr(code_bridge.shutil, "which", lambda name: "claude")
    real, commands = subprocess.Popen, []
    monkeypatch.setattr(code_bridge.subprocess, "Popen", lambda cmd, **kw: (
        commands.append(cmd), real([sys.executable, str(tmp_path / "fake.py")] if cmd[0] == "claude" else cmd, **kw))[1])
    bridge, http, _, engine = make_bridge([])
    bridge.coder = CodeBridge(bridge.call, bridge.send_message, lambda: engine.policy.halted, tmp_path / "log.jsonl")
    return bridge, http, commands


def until(condition, seconds=15):
    end = time.time() + seconds
    while not condition() and time.time() < end:
        time.sleep(0.02)
    assert condition()


@pytest.mark.parametrize("tap, outcome", [("/yes_1", "allow"), ("/no_1", "deny")])
def test_a_risky_command_waits_for_the_tap(rig, tap, outcome):
    bridge, http, _ = rig
    bridge.handle_update(update("/claude demo add a test"))
    until(lambda: any("/yes_1" in m for m in http.messages()))
    assert bridge.coder.busy and "npm install" in http.messages()[-1]
    bridge.handle_update(update("/yes_7"))                     # another question's number
    assert bridge.coder.busy and "no longer open" in http.messages()[-1]
    bridge.handle_update(update(tap))
    until(lambda: not bridge.coder.busy)
    assert f"add a test: {outcome}; key visible: False" in http.messages()[-1]


def test_a_stranger_cannot_start_or_approve(rig):
    bridge, http, commands = rig
    bridge.handle_update(update("/claude demo add a test", user=666))
    assert not commands
    bridge.handle_update(update("/claude demo add a test"))
    until(lambda: bridge.coder._waiting)
    bridge.handle_update(update("/yes_1", user=666))
    assert bridge.coder._waiting
    bridge.coder.stop()


def test_stop_ends_it_and_resume_continues_the_same_session(rig):
    bridge, http, commands = rig
    bridge.handle_update(update("/claude demo add a test"))
    until(lambda: bridge.coder._waiting)
    bridge.handle_update(update("/stop"))                      # the kill switch covers Claude too
    until(lambda: not bridge.coder.busy)
    bridge.handle_update(update("/claude resume"))
    assert "Halted" in http.messages()[-1]
    bridge.handle_update(update("/resume"))
    bridge.handle_update(update("/claude resume and run it"))
    until(lambda: bridge.coder._waiting)
    launched = [c for c in commands if c[0] == "claude"]
    assert launched[-1][-2:] == ["--resume", "s-1"]
    bridge.coder.stop()
    until(lambda: not bridge.coder.busy)
    events = [json.loads(line)["event"] for line in bridge.coder._log_path.read_text(encoding="utf-8").splitlines()]
    assert events.count("stopped") == 2 and "ask" in events


def test_judge(tmp_path):
    def shell(command):
        return judge("Bash", {"command": command}, tmp_path)
    assert shell("git status") == shell("git diff && git log") == "allow"
    for risky in ("npm install", "git push", "ls & rm -rf src", "cat .env", "ls $(rm x)", "cat <(rm x)", "git branch -D main"):
        assert shell(risky) == "ask", risky
    assert shell("rm -rf ~") == "deny"
    assert judge("Edit", {"file_path": str(tmp_path / "a.py")}, tmp_path) == "allow"
    for path in ("../other/a.py", ".env", ".git/hooks/pre-commit", ".claude/settings.json", "C:/Windows/x.txt"):
        assert judge("Write", {"file_path": path}, tmp_path) == "ask", path
    assert judge("WebFetch", {"url": "https://example.com"}, tmp_path) == "ask"


def test_git_branch_deletes_are_not_read_only():
    assert classify_shell("git branch") == classify_shell("git branch -a") == Risk.SAFE
    assert classify_shell("git branch -D main") == classify_shell("git diff --output=x") == Risk.DANGER
