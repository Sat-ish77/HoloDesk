"""One-step commands skip the model; everything else still reaches it."""
from brain.instant import control, match
from helpers import make_engine, say

APPS = {"chrome", "calculator", "file explorer"}
CHROME = lambda: "Inbox - Google Chrome"


def test_match():
    assert match("Hey buddy, please open the Calculator app.", APPS) == ("open_app", {"name": "calculator"})
    assert match("scroll down 3 times", APPS) == ("scroll", {"direction": "down", "amount": 3})
    assert match("Take a screenshot and send it to me.", APPS) == ("take_screenshot", {})
    assert match("go to the next tab", APPS, CHROME) == ("press_keys", {"keys": "ctrl+tab"})
    for words in ("open calculator and add 2 and 2", "open my resume", "scroll down to the comments",
                  "go back to the inbox", "what is a screenshot", "mute the meeting"):
        assert match(words, APPS, CHROME) is None, words
    assert match("send me ss", APPS) == ("take_screenshot", {}) and match("open gmail", APPS) == ("open_website", {"target": "gmail"})
    assert match("click the Save button", APPS) == ("click", {"named": "save"}) and match("press enter", APPS) == ("press_keys", {"keys": "enter"})
    assert match("click save and close it", APPS) is None and match("type hello in the search box", APPS) is None
    assert match("type Hello World", APPS) == ("type", {"text": "Hello World"}) and match("type my email", APPS) == ("type", {"saved": "email"})
    assert match("switch to notepad", APPS, windows=lambda: ["notes - Notepad"]) == ("focus_window", {"title": "notepad"}) and match("switch to notepad", APPS) is None
    assert match("go to the gmail tab", APPS) == ("browser_switch_tab", {"name": "gmail"})
    assert match("reload", APPS, lambda: "main.py - Visual Studio Code") is None      # Ctrl+R is something else there


def test_words_about_holodesk_itself():
    for words, command in (("Ss", "/screenshot"), ("status", "/status"), ("how much did it cost", "/cost"), ("pause", "/pause"), ("hold on", "/pause"),
                           ("continue", "/continue"), ("what are you doing?", "/tasks"), ("skip this one", "/skip"), ("?", "/tasks")):
        assert control(words) == command, words
    for words in ("what does the new laptop cost", "continue the email to Asha", "pause the video", "skip to the end of the page"):
        assert control(words) == "", words


def test_a_named_button_is_clicked_only_when_there_is_exactly_one_and_risky_ones_still_ask(monkeypatch):
    from brain.policy import Risk
    from brain.tools import browser, ui
    from brain.tools.registry import Tool
    clicked = []
    engine, _, _ = instant_engine([], extra_tools=[Tool("click", "Click.", lambda a, c: clicked.append(a["ref"]) or {"ok": True, "message": "Clicked."},
                                                        risk=lambda a: Risk.DANGER if a["ref"] == "e3" else Risk.ACT, summarize=lambda a: "click Submit")])
    monkeypatch.setattr(ui, "look", lambda args, ctx: {"view": 'e1 button "Save"\ne2 button "Next"\ne3 button "Submit"\ne4 link "Next"'})
    assert engine.reply("click save").text == "Clicked." and clicked == ["e1"]
    assert engine.reply("click submit").needs_confirmation and clicked == ["e1"]
    engine.reply("no")
    engine.backend.script = [say("There are two.")]
    assert engine.reply("click next").text == "There are two." and clicked == ["e1"]


def test_an_app_named_first_opens_while_you_still_talk_and_only_once(monkeypatch):
    import time
    engine, _, log = instant_engine([])
    assert engine.hear("open notepad and write a") == ["opening notepad"]
    time.sleep(0.2)
    engine.hear("open notepad and write a poem")
    assert log == [("open_app", {"name": "notepad"})]
    assert engine.reply("open notepad").text == "Opened notepad while you were talking." and len(log) == 1
    assert engine.hear("delete my files and open notepad") == []


def instant_engine(script, **kw):
    engine, backend, log = make_engine(script, **kw)
    engine.cfg.instant = True
    return engine, backend, log


def test_instant_runs_without_the_model_and_is_logged():
    engine, _, log = instant_engine([])                      # an empty script: any model call would fail
    reply = engine.reply("open notepad")
    assert log == [("open_app", {"name": "notepad"})] and reply.text == "open_app done"
    assert engine.reply("take a screenshot").photos == ["/tmp/s.png"]


def test_kill_switch_covers_instant_commands():
    engine, _, log = instant_engine([])
    engine.halt("test")
    engine.reply("open notepad")
    assert log == []


def test_a_failed_instant_command_goes_to_the_model():
    engine, _, log = instant_engine([say("The model took over.")])
    engine.registry.get("open_app").handler = lambda args, ctx: {"ok": False, "error": "not found"}
    assert engine.reply("open notepad").text == "The model took over."
