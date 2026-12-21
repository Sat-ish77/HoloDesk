"""Known things are instant and free, a stop is heard at once, nothing is merged, and proof is kept."""
import threading
import time
from types import SimpleNamespace as NS

import pytest
from PIL import Image, ImageDraw

from brain.llm import LLMResponse
from brain.tools import frames, ui
from brain.tools.registry import ToolContext
from helpers import call, make_engine, say
from remote.code_bridge import resets_at
from remote.prompt_watch import PromptWatch, read_prompt
from service import live, receipts
from service.monitors import Monitors
from speech.listen import Listener
from test_remote import drain, make_bridge, update


def running(bridge, seconds=3):
    """The queue on its own thread, as in the daemon."""
    thread = threading.Thread(target=drain, args=(bridge,), daemon=True)
    thread.start()
    return thread


def until(true, seconds=3):
    end = time.time() + seconds
    while time.time() < end and not true():
        time.sleep(0.01)
    assert true()


# ---------------------------------------------------------------- queue, stop, pause, steering
def test_stop_cuts_off_a_model_that_is_still_thinking_and_the_next_task_runs():
    gate = threading.Event()
    bridge, http, log, _ = make_bridge([lambda m, t: gate.wait(5) and say("late"), say("Second.")])
    bridge.handle_update(update("write me a long plan"))
    thread = running(bridge)
    until(lambda: bridge.tasks.running)
    time.sleep(0.1)
    bridge.handle_update(update("tell me a joke"))
    assert "Queued as #2, place 1. Now: #1" in http.messages()[-1]
    began = time.time()
    bridge.handle_update(update("stop"))
    until(lambda: bridge.tasks.get(1)["state"] != "running")
    assert time.time() - began < 0.5
    gate.set()
    thread.join(3)
    assert http.messages()[-1] == "Second." and "late" not in " ".join(http.messages())
    assert [r["result"] for r in receipts.last(2)] == ["stopped", "done"]


def test_pause_holds_the_next_step_and_continue_carries_on():
    first = threading.Event()
    bridge, http, log, _ = make_bridge([lambda m, t: first.wait(5) and call("open_app", name="paint"), say("Done.")])
    bridge.handle_update(update("get paint ready for me please"))
    thread = running(bridge)
    until(lambda: bridge.tasks.running)
    bridge.handle_update(update("pause"))
    first.set()
    time.sleep(0.3)
    assert "Paused #1" in http.messages()[-1] and "Done." not in http.messages()
    bridge.handle_update(update("continue"))
    thread.join(3)
    assert log == [("open_app", {"name": "paint"})] and http.messages()[-1] == "Done."


def test_only_a_spoken_change_reaches_the_running_task_and_one_too_late_is_its_own_task():
    bridge, http, _, engine = make_bridge([])
    bridge.tasks.running = {"id": 4, "kind": "chat", "title": "x", "chat_id": 111, "began": time.time()}
    bridge.handle_update(update("change the wallpaper"))
    assert engine._steer.empty() and len(bridge.tasks.listed("queued")) == 1
    bridge.handle_update(update("no, the other file"))
    assert engine._steer.queue[0] == "no, the other file" and "Told #4" in http.messages()[-1]
    engine._hand_back("telegram")
    assert [t["title"] for t in bridge.tasks.listed("queued")][-1] == "no, the other file"


def test_status_words_never_reach_a_model_or_the_queue():
    bridge, http, _, engine = make_bridge([])
    for words in ("cost", "what are you doing", "pause", "continue", "proof"):
        bridge.handle_update(update(words))
    assert engine.backend.calls == [] and bridge.tasks.listed("queued") == [] and len(http.messages()) == 5


def test_a_long_task_has_one_status_message_that_changes():
    sent = []
    show = live.Live(lambda method, **p: sent.append((method, p["text"])) or {"message_id": 9})
    task = {"id": 3, "title": "a", "chat_id": 1}
    show.show(task, "acting", "opening Chrome")
    time.sleep(live.QUIET_SEC + 0.2)
    show.show(task, "waiting for you")
    show.show(task, "done", "2.0 s, free")
    time.sleep(live.EVERY_SEC + 0.3)
    assert [m for m, _ in sent] == ["sendMessage", "editMessageText"] and "acting: opening Chrome" in sent[0][1] and "done: 2.0 s, free" in sent[1][1]
    show.show({**task, "id": 4}, "acting")
    show.show({**task, "id": 4}, "done")
    time.sleep(live.QUIET_SEC + 0.2)
    assert len(sent) == 2                               # a quick task gets its answer only
    assert "done" in live.now()


# ---------------------------------------------------------------- the voice
def listen(script, known=lambda t: False):
    """Feeds (words so far, quiet chunks) and says how many quiet chunks passed before the sentence was over."""
    now = [""]
    ear = Listener(lambda frames: now[0], known, lambda t: None)
    frames = []
    for words, quiet in script:
        now[0] = words
        frames += [b"x"] * 10
        for n in range(1, quiet + 1):
            frames.append(b"")
            if ear.tick(frames, n):
                return ear.text, n
            time.sleep(0.002)
        ear._last = 0
    return "", 0


def test_a_known_command_ends_at_once_a_sentence_soon_and_unfinished_words_wait():
    text, quiet = listen([("scroll down", 50)], known=lambda t: True)
    assert text == "scroll down" and quiet <= 6
    text, quiet = listen([("What is the weather today?", 50)])
    assert 12 <= quiet <= 14
    assert listen([("Open the", 40)]) == ("", 0)
    assert listen([("Open the", 20), ("Open the second result.", 50)])[0] == "Open the second result."


# ---------------------------------------------------------------- the screen
def picture(box=None, clock=False):
    img = Image.new("RGB", (1280, 720), "white")
    if box:
        ImageDraw.Draw(img).rectangle(box, fill="black")
    if clock:
        ImageDraw.Draw(img).rectangle((1200, 700, 1260, 715), fill="black")
    return img


def test_an_unchanged_screen_is_not_paid_for_again_and_a_small_change_sends_a_small_picture(monkeypatch):
    assert frames.changed(picture(), picture()) is None and frames.changed(picture(), picture(clock=True)) is None
    x0, y0, x1, y1 = frames.changed(picture(), picture((400, 200, 500, 250)))
    assert x0 <= 400 and y0 <= 200 and x1 >= 500 and y1 >= 250 and (x1 - x0) * (y1 - y0) < 40000
    assert frames.part((0, 0, 1280, 720), (1280, 720)) is None

    now = [picture()]
    screen = NS(grab=lambda: now[0], xy=lambda c: c)
    monkeypatch.setattr(ui, "_Screen", lambda pg: screen, raising=False)
    monkeypatch.setitem(ui._SHOT, "full", None)
    monkeypatch.setitem(ui._SHOT, "task", None)
    from brain.tools import computer, desktop
    monkeypatch.setattr(computer, "_Screen", lambda pg: screen)
    monkeypatch.setattr(desktop, "_private_window_open", lambda: False)
    ctx = ToolContext(offered={"look": 1})
    first, again = ui._screen_view(ctx), ui._screen_view(ctx)
    now[0] = picture((400, 200, 500, 250))
    small = ui._screen_view(ctx)
    assert first["screenshot"] and "screenshot" not in again and "exactly as" in again["message"]
    assert small["part"] and len(small["screenshot"]) < len(first["screenshot"])
    left, top = ui._SHOT["origin"]
    assert ui._point({"x": 10, "y": 10}) == (left + 10, top + 10)           # a click in the small picture lands on the right spot
    assert ui._screen_view(ToolContext(offered={"look": 1}))["screenshot"]   # a new task always gets its own picture


# ---------------------------------------------------------------- watching Claude Code
def prompt(kind, body, question="Do you want to proceed?"):
    rows = ["● I'll check that.", "", "╭" + "─" * 60 + "╮", f"│ {kind} │", "│ │", *[f"│   {b}   │" for b in body], "│ │", f"│ {question} │", "│ ❯ 1. Yes │",
            "│   2. Yes, and don't ask again │", "│   3. No, and tell Claude what to do differently (esc) │", "╰" + "─" * 60 + "╯"]
    return "\n".join(rows)


SAFE = prompt("Bash command", ["git status", "Show working tree status"])
UNSURE = {
    "deletes": prompt("Bash command", ["rm -rf build", "Remove the build folder"]),
    "second line is a command": prompt("Bash command", ["git status", "del secrets.txt"]),
    "second line is a hidden flag": prompt("Bash command", ["git status", "Show x -delete"]),
    "long, may be cut": prompt("Bash command", ["git log " + "a" * 70, "Show the log"]),
    "a secret file": prompt("Read file", [".env"], "Do you want to proceed?"),
    "outside": prompt("Edit file", ["..\\other\\a.py"], "Do you want to make this edit to a.py?"),
    "pushes": prompt("Bash command", ["git push", "Show the push"]),
    "no heading": "Do you want to proceed?\n❯ 1. Yes\n  2. No",
}


def watching(tmp_path, monkeypatch, text):
    from remote import prompt_watch
    repo = tmp_path / "demo"
    repo.mkdir()
    monkeypatch.setattr(prompt_watch, "repos", lambda: {"demo": repo})
    seen = NS(text=text, pressed=0, sent=[], photos=[])
    terminal = NS(windows=lambda: {5: "claude demo"}, text=lambda h: seen.text, picture=lambda h: "shot.jpg",
                  press_yes=lambda h: setattr(seen, "pressed", seen.pressed + 1) or True)
    watch = PromptWatch(lambda c, t: seen.sent.append(t), lambda c, p, cap: seen.photos.append(cap), terminal=terminal)
    monkeypatch.setattr(watch, "_work", lambda: None)
    return watch, seen


def test_nothing_is_allowed_before_you_grant_the_window(tmp_path, monkeypatch):
    watch, seen = watching(tmp_path, monkeypatch, SAFE)
    assert watch.look() == "" and seen.pressed == 0
    watch.handle(1, "demo")
    assert watch.look() == "allowed" and seen.pressed == 1
    assert watch.look() == "" and seen.pressed == 1             # the same question is answered once
    watch.handle(1, "off")
    seen.text = SAFE.replace("git status", "git diff")
    assert watch.look() == "" and seen.pressed == 1


@pytest.mark.parametrize("name", UNSURE)
def test_anything_else_is_shown_and_left_alone(tmp_path, monkeypatch, name):
    watch, seen = watching(tmp_path, monkeypatch, UNSURE[name])
    watch.handle(1, "demo")
    assert watch.look() == "shown" and seen.pressed == 0 and "touched nothing" in seen.photos[0]
    assert watch.look() == "" and len(seen.photos) == 1


def test_an_old_question_further_up_is_not_answered():
    assert read_prompt(SAFE + "\n" + "\n".join(f"line {i}" for i in range(12))) is None


def test_when_a_used_up_plan_opens_again():
    assert resets_at("Claude AI usage limit reached|1790000000") == 1790000000
    assert 0 < resets_at("You've hit your limit · resets 3pm (America/Chicago)") - time.time() <= 86400
    assert 7000 < resets_at("You've hit your usage limit. Please try again in 2 hours 3 minutes.") - time.time() < 7500
    assert resets_at("it failed at 3pm") == 0 and resets_at("no limit here") == 0


# ---------------------------------------------------------------- receipts and health
def test_every_task_leaves_a_receipt():
    bridge, http, _, engine = make_bridge([call("delete_path", path="~/a.txt"), say("Deleted.")])
    engine.proof = lambda name: name + ".jpg"
    bridge.handle_update(update("delete a.txt"))
    drain(bridge)
    asked = receipts.last(1)[0]
    assert asked["result"] == "waiting for you" and "not answered" in asked["approval"]
    bridge.handle_update(update("yes"))
    drain(bridge)
    done = receipts.last(1)[0]
    assert done["result"] == "done" and done["approval"] == "you answered yes" and done["steps"] == ["delete_path ok"] and done["proof"] == ["before.jpg", "after.jpg"]
    assert {"at", "seconds", "waited", "cost"} <= set(done)
    bridge.handle_update(update("/receipt"))
    assert "delete_path ok" in http.messages()[-1] and "2 proof picture(s)" in http.messages()[-1]


def test_heat_is_reported_once_after_three_hot_checks():
    m = Monitors(notify=lambda _: None)
    assert m.check_once({"temperature_c": 95}) == m.check_once({"temperature_c": 95}) == []
    assert "95 °C" in m.check_once({"temperature_c": 95})[0] and m.check_once({"temperature_c": 95}) == []


def test_old_form_tabs_are_closed_only_on_your_tap_and_only_those_shown(monkeypatch):
    from remote import job_apply as ja
    tabs = [{"id": "a", "url": "https://jobs.lever.co/x/1/apply", "title": "X"}, {"id": "b", "url": "https://mail.google.com/", "title": "Mail"}]
    closed, sent = [], []
    monkeypatch.setattr(ja, "open_tabs", lambda: tabs)
    monkeypatch.setattr(ja, "close_tab", closed.append)
    monkeypatch.setattr(ja, "read_tab", lambda tab: [])
    jobs = ja.JobApply(make_engine([])[0], lambda c, t, buttons=(): sent.append((t, buttons)), None, on_page=lambda job: job(None))
    jobs.handle(1, "/tabs")
    assert closed == [] and "Company: X" in sent[-1][0] and sent[-1][1] == [("Close the 1 inactive", "/tabs close")]
    tabs.append({"id": "c", "url": "https://jobs.lever.co/x/2/apply", "title": "New"})
    jobs.handle(1, "/tabs close")
    assert closed == ["a"]
