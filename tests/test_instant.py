"""One-step commands skip the model; everything else still reaches it."""
from brain.instant import match
from helpers import make_engine, say

APPS = {"chrome", "calculator", "file explorer"}
CHROME = lambda: "Inbox - Google Chrome"


def test_match():
    assert match("Hey buddy, please open the Calculator app.", APPS) == ("open_app", {"name": "calculator"})
    assert match("scroll down 3 times", APPS) == ("scroll", {"direction": "down", "amount": 3})
    assert match("Take a screenshot and send it to me.", APPS) == ("take_screenshot", {})
    assert match("go to the next tab", APPS, CHROME) == ("press_keys", {"keys": "ctrl+tab"})
    for words in ("open calculator and add 2 and 2", "open my resume", "open gmail", "scroll down to the comments",
                  "go back to the inbox", "what is a screenshot", "mute the meeting"):
        assert match(words, APPS, CHROME) is None, words
    assert match("reload", APPS, lambda: "main.py - Visual Studio Code") is None      # Ctrl+R is something else there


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
