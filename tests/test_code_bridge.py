"""Claude Code from Telegram: what runs, what is held, and who may answer."""
import json
import re
import subprocess
import sys
import time

import pytest

from brain.policy import Risk, classify_shell
from remote import code_bridge
from remote.code_bridge import CodeBridge, CodexBridge, judge, plain_command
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


# Speaks Codex's app-server protocol: same one command, then an edit outside the repo.
FAKE_CODEX = r'''
import json, sys
def out(o): print(json.dumps(o), flush=True)
def read():
    while True:
        m = json.loads(sys.stdin.readline())
        if m.get("method") != "initialized": return m
assert read()["method"] == "initialize"; out({"id": 0, "result": {}})
start = read(); assert start["params"]["approvalPolicy"] == "untrusted"
out({"id": 1, "result": {"thread": {"id": start["params"].get("threadId") or "t-1"}}})
task = read()["params"]["input"][0]["text"]
cmd = "powershell.exe -Command 'npm install'"
out({"method": "item/started", "params": {"item": {"id": "c1", "type": "commandExecution", "command": cmd}}})
out({"id": 50, "method": "item/commandExecution/requestApproval", "params": {"itemId": "c1", "command": cmd}})
got = read()["result"]["decision"]
out({"id": 51, "method": "item/permissions/requestApproval", "params": {}})
wider = "refused" if "error" in read() else "GRANTED"
out({"method": "item/completed", "params": {"item": {"type": "agentMessage", "text": f"{task}: {got}; wider: {wider}"}}})
out({"method": "turn/completed", "params": {"turn": {"status": "completed"}}})
sys.stdin.read()
'''


@pytest.fixture
def rig(tmp_path, monkeypatch):
    repo = tmp_path / "demo"
    repo.mkdir()
    (tmp_path / "claude.py").write_text(FAKE, encoding="utf-8")
    (tmp_path / "codex.py").write_text(FAKE_CODEX, encoding="utf-8")
    monkeypatch.setenv("HOLODESK_CODE_REPOS", str(repo))
    monkeypatch.setenv("OPENAI_API_KEY", "not-for-the-child")
    monkeypatch.setattr(code_bridge.shutil, "which", lambda name: name)
    real, commands = subprocess.Popen, []
    monkeypatch.setattr(code_bridge.subprocess, "Popen", lambda cmd, **kw: (
        commands.append(cmd), real([sys.executable, str(tmp_path / f"{cmd[0]}.py")] if cmd[0] in ("claude", "codex") else cmd, **kw))[1])
    bridge, http, _, engine = make_bridge([])
    for kind in (CodeBridge, CodexBridge):
        bridge.coders[kind.command] = kind(bridge.call, bridge.send_message, lambda: engine.policy.halted, tmp_path / "log.jsonl")
    bridge.coder = bridge.coders["claude"]
    return bridge, http, commands


def question(http):
    """The number of the last question asked, from its /yes_N."""
    found = re.findall(r"/yes_(\d+)", " ".join(http.messages()))
    return found[-1] if found else ""


def until(condition, seconds=15):
    end = time.time() + seconds
    while not condition() and time.time() < end:
        time.sleep(0.02)
    assert condition()


@pytest.mark.parametrize("agent, tap, outcome", [
    ("claude", "yes", "allow; key visible: False"), ("claude", "no", "deny; key visible: False"),
    ("codex", "yes", "accept; wider: refused"), ("codex", "no", "decline; wider: refused")])
def test_a_risky_command_waits_for_the_tap(rig, agent, tap, outcome):
    bridge, http, _ = rig
    coder = bridge.coders[agent]
    bridge.handle_update(update(f"/{agent} demo add a test"))
    until(lambda: question(http))
    assert coder.busy and "install or remove software" in http.messages()[-1] and "npm" not in http.messages()[-1]
    bridge.handle_update(update("/yes_1"))                     # an old question's number
    assert coder.busy and "no longer open" in http.messages()[-1]
    bridge.handle_update(update(f"/{tap}_{question(http)}"))
    until(lambda: not coder.busy)
    assert f"add a test: {outcome}" in http.messages()[-1]


def test_codex_resumes_its_own_session_not_claudes(rig):
    bridge, http, _ = rig
    bridge.handle_update(update("/claude demo one"))
    until(lambda: bridge.coder._waiting)
    bridge.handle_update(update("/codex resume"))
    assert "no session to resume" in http.messages()[-1]
    bridge.coder.stop()


def test_plain_command_unwraps_only_a_bare_wrapper():
    assert plain_command("powershell.exe -Command 'git status'") == "git status"
    assert plain_command('"C:/Program Files/PowerShell/7/pwsh.exe" -NoProfile -Command "ls"') == "ls"
    for odd in ("evil & powershell -Command ls", "evil powershell -Command ls"):
        assert plain_command(odd) == odd


def test_a_stranger_cannot_start_or_approve(rig):
    bridge, http, commands = rig
    bridge.handle_update(update("/claude demo add a test", user=666))
    assert not commands
    bridge.handle_update(update("/claude demo add a test"))
    until(lambda: bridge.coder._waiting)
    bridge.handle_update(update(f"/yes_{question(http)}", user=666))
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
