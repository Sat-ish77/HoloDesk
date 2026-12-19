import json

import pytest

from brain.policy import Risk
from brain.tools import build_default_registry
from brain.tools.files import resolve_path
from brain.tools.knowledge import get_datetime
from brain.tools.registry import ToolContext, ToolError, tokenize


@pytest.fixture()
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.delenv("HOLODESK_FILE_ROOTS", raising=False)
    return tmp_path


def test_catalogue_is_valid_for_the_openai_tool_format():
    registry = build_default_registry()
    assert len(registry) >= 30
    for tool in registry.all():
        schema = tool.schema()
        json.dumps(schema)                                   # serialisable
        params = schema["function"]["parameters"]
        assert params["type"] == "object"
        for required in params.get("required", []):
            assert required in params["properties"], (tool.name, required)
        assert len(tool.description) >= 20, tool.name


def test_risk_tiers_of_the_dangerous_tools():
    r = build_default_registry()
    assert r.get("delete_path").risk_for({"path": "~/x"}) == Risk.DANGER
    assert r.get("kill_process").risk_for({"target": "chrome"}) == Risk.DANGER
    assert r.get("power").risk_for({"action": "shutdown"}) == Risk.DANGER
    assert r.get("power").risk_for({"action": "lock"}) == Risk.ACT
    assert r.get("power").risk_for({"action": "cancel_shutdown"}) == Risk.SAFE
    assert r.get("run_powershell").risk_for({"command": "Get-Process"}) == Risk.SAFE
    assert r.get("run_powershell").risk_for({"command": "Remove-Item x"}) == Risk.DANGER
    assert r.get("run_powershell").risk_for({"command": "format c:"}) == Risk.BLOCKED
    assert r.get("system_status").risk_for({}) == Risk.SAFE


def test_tokenizer_keeps_devanagari_words_whole():
    assert tokenize("मेरो ल्यापटप, कस्तो छ?") == ["मेरो", "ल्यापटप", "कस्तो", "छ"]


def test_file_tools_are_confined_to_home(home):
    assert resolve_path("~/notes.txt") == (home / "notes.txt").resolve()
    assert resolve_path("Documents/a.txt") == (home / "Documents" / "a.txt").resolve()
    with pytest.raises(ToolError):
        resolve_path("/etc/passwd")
    with pytest.raises(ToolError):
        resolve_path("~/../outside.txt")


def test_credential_files_are_off_limits(home):
    for bad in ["~/.ssh/id_rsa", "~/project/.env", "~/.aws/credentials"]:
        with pytest.raises(ToolError):
            resolve_path(bad)


def test_file_roundtrip_and_overwrite_needs_confirmation(home):
    r = build_default_registry()
    ctx = ToolContext()
    write, read = r.get("write_text_file"), r.get("read_text_file")
    args = {"path": "~/notes/todo.txt", "content": "दूध किन्ने\nbuy milk"}
    assert write.risk_for(args) == Risk.ACT                      # new file: just do it
    write.handler(args, ctx)
    assert "दूध किन्ने" in read.handler({"path": "~/notes/todo.txt"}, ctx)["content"]
    assert write.risk_for(args) == Risk.DANGER                   # now it would overwrite
    assert write.risk_for({**args, "append": True}) == Risk.ACT

    listing = r.get("list_directory").handler({"path": "~/notes"}, ctx)
    assert listing["entries"][0]["name"] == "todo.txt"
    found = r.get("find_files").handler({"query": "todo"}, ctx)
    assert found["matches"] and found["matches"][0].endswith("todo.txt")

    r.get("move_path").handler({"source": "~/notes/todo.txt", "destination": "~/notes/done.txt"}, ctx)
    r.get("delete_path").handler({"path": "~/notes/done.txt"}, ctx)
    assert not (home / "notes" / "done.txt").exists()


def test_binary_and_missing_files_fail_cleanly(home):
    r = build_default_registry()
    (home / "blob.bin").write_bytes(b"\x00\x01\x02" * 100)
    with pytest.raises(ToolError):
        r.get("read_text_file").handler({"path": "~/blob.bin"}, ToolContext())
    with pytest.raises(ToolError):
        r.get("delete_path").handler({"path": "~/nope.txt"}, ToolContext())
    with pytest.raises(ToolError):
        r.get("delete_path").handler({"path": "~"}, ToolContext())        # never the whole home


def test_datetime_gives_nepal_time_and_bs_conversion():
    out = get_datetime({"convert_ad_to_bs": "2026-11-11", "convert_bs_to_ad": "2083-01-01"}, ToolContext())
    assert "NPT" in out["nepal"]
    pytest.importorskip("nepali_datetime")
    assert out["converted_to_bs"]["bs_date"] == "2083-07-25"
    assert out["converted_to_ad"]["ad_date"] == "2026-04-14"
    assert "nepal_bs_today" in out


def test_memory_tools_roundtrip():
    from brain.memory import MemoryStore
    r = build_default_registry()
    ctx = ToolContext(memory=MemoryStore(":memory:"))
    r.get("remember").handler({"fact": "The user's favourite team is Liverpool.", "branch": "user"}, ctx)
    assert "Liverpool" in r.get("recall_memory").handler({"query": "favourite team"}, ctx)["facts"][0]["fact"]
    assert r.get("forget_memory").handler({"query": "favourite team Liverpool"}, ctx)["removed"] == 1


def test_phone_tools_explain_when_bridge_is_missing():
    r = build_default_registry()
    assert r.get("notify_phone").handler({"message": "hi"}, ToolContext())["ok"] is False
    sent = []
    assert r.get("notify_phone").handler({"message": "hi"}, ToolContext(notify=sent.append))["ok"]
    assert sent == ["hi"]


def test_the_menu_is_fixed_and_rare_tools_sit_on_the_shelf():
    r = build_default_registry()
    menu = {t.name for t in r.menu()}
    assert {"look", "click", "type", "open_app", "gmail_compose", "gmail_send", "find_files", "run_powershell"} <= menu
    assert not {"kill_process", "list_processes", "clipboard", "browser_open_result"} & menu
    assert len(menu) <= 42 and len(r) > len(menu)
    # find_tool reaches the shelf by keyword, in Nepali too.
    assert r.rank("frozen app force quit")[0][1].name == "kill_process"
    for gone in ("social_react", "social_comment", "ask_chatbot", "browser_snapshot", "browser_click_ref",
                 "browser_click_text", "click_ui_element", "mouse_click", "type_text"):
        assert r.get(gone) is None, gone


def test_open_app_waits_for_the_window_and_brings_it_to_the_front(monkeypatch):
    # Live test from Telegram: Notepad opened behind the other windows.
    from types import SimpleNamespace
    from brain.tools import desktop
    windows = {1: "notes.txt - Notepad", 2: "Chrome"}
    launched = SimpleNamespace(open_app=lambda name: (windows.update({3: "Untitled - Notepad"}),
                                                      {"success": True, "response": "Opening notepad."})[1])
    focused = []
    monkeypatch.setattr(desktop, "_visible_windows", lambda: list(windows.items()))
    monkeypatch.setattr(desktop, "_focus", lambda hwnd: focused.append(hwnd) or hwnd == 3)
    open_app, _ = desktop.make_app_tools(lambda: launched)
    out = open_app({"name": "notepad"}, None)
    assert focused == [3] and out["in_front"] and out["window"] == "Untitled - Notepad"    # the new one, not notes.txt


def test_a_floating_helper_is_not_the_window_the_user_works_in(monkeypatch):
    win32gui = pytest.importorskip("win32gui")
    from brain.tools import desktop, ui
    monkeypatch.setattr(desktop, "_visible_windows", lambda: [(1, "Grammarly"), (2, "Settings - Google Chrome")])
    monkeypatch.setattr(win32gui, "IsIconic", lambda hwnd: False)
    monkeypatch.setattr(win32gui, "GetWindowLong", lambda hwnd, index: 0x8 if hwnd == 1 else 0)     # 0x8: always on top
    monkeypatch.setattr(win32gui, "GetForegroundWindow", lambda: 2)
    assert ui._work_window() == (2, "Settings - Google Chrome")
    monkeypatch.setattr(win32gui, "GetForegroundWindow", lambda: 1)                                  # really using it
    assert ui._work_window() == (1, "Grammarly")


def test_start_menu_apps_are_cached_and_codex_finds_its_app(tmp_path, monkeypatch):
    import json
    from types import SimpleNamespace
    from brain import instant
    from brain.tools import desktop
    monkeypatch.setattr(desktop, "_APPS_FILE", tmp_path / "apps.json")
    monkeypatch.setattr(desktop, "_apps", {})
    menu = [{"Name": "ChatGPT", "AppID": "OpenAI.Codex_2p2!App"}, {"Name": "Google Chrome", "AppID": "Chrome"},
            {"Name": "Uninstall Foo", "AppID": "foo"}]
    monkeypatch.setattr(desktop.subprocess, "run", lambda *a, **k: SimpleNamespace(stdout=json.dumps(menu)))
    apps = desktop.refresh_start_apps()
    assert apps["codex"] == apps["chatgpt"] == "OpenAI.Codex_2p2!App" and apps["chrome"] == "Chrome" and "uninstall foo" not in apps
    assert instant.match("open ChatGPT", apps) == ("open_app", {"name": "chatgpt"})
    assert instant.match("RAM audit", apps) == ("ram_audit", {})


def test_ram_audit_closes_nothing_and_only_listed_apps_can_be_closed(monkeypatch):
    from brain.tools import system
    from brain.tools.registry import ToolError
    monkeypatch.setattr(system, "_memory_by_app", lambda: {"chrome": 1700.0, "brave": 300.0, "svchost": 800.0, "spotify": 10.0})
    out = system.ram_audit({}, None)
    assert out["safe_to_close"] == ["brave"] and "Nothing was closed" in out["message"]
    with pytest.raises(ToolError):
        system.close_programs({"names": ["brave", "svchost"]}, None)


def test_free_up_memory_asks_once_and_names_the_apps(monkeypatch):
    from brain.tools import system
    from brain.tools.registry import Tool
    from helpers import make_engine, say
    closed = []
    monkeypatch.setattr(system, "_memory_by_app", lambda: {"brave": 300.0, "spotify": 200.0})
    real = next(t for t in system.build() if t.name == "close_programs")
    engine, _, _ = make_engine([say("Closed both.")], extra_tools=[
        Tool("close_programs", "Close.", lambda a, c: closed.extend(a["names"]) or {"ok": True}, risk=Risk.DANGER, summarize=real.summarize)])
    engine.cfg.instant = True
    first = engine.reply("free up memory")
    assert first.needs_confirmation and "close brave and spotify" in first.text and closed == []
    assert engine.reply("yes").text == "Closed both." and closed == ["brave", "spotify"]
