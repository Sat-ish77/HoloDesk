"""Costs, habits, the night shift, and hands and wake words without a camera or microphone."""
import subprocess
from datetime import datetime, timedelta
from types import SimpleNamespace as NS

import pytest

from brain import budget
from brain.llm import LLMResponse, OpenAICompatibleBackend
from helpers import call, make_engine, say
from jobs.store import Store
from service import night as night_module
from service.night import Night, used_percent
from service.planner import Planner
from service.tasks import BACKGROUND, Tasks
from speech.wake import is_wake
from vision.hand_control import HandControl


class Http:
    def __init__(self):
        self.bodies = []

    def post(self, url, headers=None, json=None, timeout=None):
        self.bodies.append(json)
        return NS(status_code=200, headers={}, json=lambda: {
            "choices": [{"message": {"content": "hi"}}], "usage": {"prompt_tokens": 100_000, "completion_tokens": 1000, "prompt_tokens_details": {"cached_tokens": 50_000}}})


# ---------------------------------------------------------------- costs
def test_calls_are_priced_and_a_task_and_a_day_stop_at_their_limit(monkeypatch):
    m = budget.Meter(":memory:", day_usd=1.0, task_usd=0.5, task_calls=60)
    monkeypatch.setattr(budget, "_meter", m)
    http = Http()
    llm = OpenAICompatibleBackend("https://api.openai.com/v1", "k", "gpt-5.5", session=http)
    m.task = "1:1"
    llm.chat([{"role": "user", "content": "a"}])
    assert m.line("1:1") == "1 AI call, $0.30"                       # 50k at $5, 50k cached at $0.50, 1k out at $30, per million
    llm.chat([{"role": "user", "content": "a"}])
    assert len(http.bodies) == 1                                     # the same question again is free
    llm.chat([{"role": "user", "content": "b"}])
    with pytest.raises(budget.OverBudget, match="this task"):
        llm.chat([{"role": "user", "content": "c"}])
    m.task = "2:1"
    for text in "de":
        llm.chat([{"role": "user", "content": text}])
    with pytest.raises(budget.OverBudget, match="today's AI budget"):
        llm.chat([{"role": "user", "content": "f"}])
    assert budget.price("gpt-9-new", 1000, 0, 0) == budget.price("gpt-5.5", 1000, 0, 0)


def test_a_task_over_its_limit_ends_with_a_plain_message():
    engine, backend, log = make_engine([call("open_app", name="chrome"), lambda m, t: (_ for _ in ()).throw(budget.OverBudget("I stopped this task: limit"))])
    reply = engine.reply("do a long thing")
    assert reply.text == "I stopped this task: limit" and not reply.transient and len(log) == 1


def test_the_strong_model_plans_and_comes_back_when_a_step_fails():
    engine, backend, _ = make_engine([call("system_status"), call("open_app", name="a"), call("broken"), call("open_app", name="b"), say("Done.")])
    engine.cfg.chat_model, engine.cfg.fast_model, engine.cfg.vision_model = "strong", "fast", "v"
    engine.reply("do several things please")
    assert [c["model"] for c in backend.calls] == ["strong", "fast", "fast", "strong", "strong"]


# ---------------------------------------------------------------- habits
def planner(**more):
    store, tasks = Store(":memory:"), Tasks()
    opened = []
    return Planner(store, tasks, 1, open_app=opened.append, front=lambda: "code.exe", idle=lambda: 0, **more), store, tasks, opened


def test_three_days_make_a_habit_and_it_only_opens_programs_while_you_are_away(monkeypatch):
    import psutil
    monkeypatch.setattr(psutil, "virtual_memory", lambda: NS(available=4e9))
    monkeypatch.setattr(psutil, "process_iter", lambda fields: [])
    p, store, _, opened = planner()
    monday = datetime(2026, 12, 21, 9, 10)
    for back in (3, 4, 5):                                           # Friday, Thursday, Wednesday
        p.learn(monday - timedelta(days=back), "code.exe")
    p.learn(monday - timedelta(days=3), "spotify.exe")
    assert p.usual(monday) == ["code.exe"] and p.usual(monday.replace(hour=15)) == [] and p.usual(monday + timedelta(days=5)) == []
    p.tick(monday)                                                   # you are typing: nothing opens
    assert opened == []
    assert p.prepare(monday) == ["code.exe"] and p.prepare(monday) == [] and opened == ["visual studio code"]
    monkeypatch.setattr(psutil, "virtual_memory", lambda: NS(available=0.6e9))
    assert p.prepare(monday + timedelta(days=1)) == []               # too little memory


def test_daily_work_is_queued_once_a_day_and_steps_aside_for_you():
    p, store, tasks, _ = planner()
    day = datetime(2026, 12, 21, 6, 30)
    for minute in (0, 1, 2):
        p.tick(day + timedelta(minutes=minute))
    assert [t["title"] for t in tasks.listed("queued")] == ["/hunt"] and tasks.listed("queued")[0]["priority"] == BACKGROUND
    order = []

    def hunt(run):
        run.step("one", lambda: order.append("one"))
        if len(order) == 1:
            tasks.add("chat", "you", {})
        run.step("two", lambda: order.append("two"))
    tasks.kinds.update(command=hunt, chat=lambda run: order.append("you"))
    tasks.drain()
    assert order == ["one", "you", "two"]


# ---------------------------------------------------------------- the night shift
@pytest.fixture
def shift(tmp_path, monkeypatch):
    repo = tmp_path / "demo"
    repo.mkdir()
    for command in ("init -q", "config user.email a@b.c", "config user.name a", "commit -q --allow-empty -m start"):
        subprocess.run(["git", *command.split()], cwd=repo, check=True)
    monkeypatch.setattr(night_module, "COPIES", tmp_path / "copies")
    monkeypatch.setattr(night_module, "repos", lambda: {"demo": repo})
    done = []

    class Worker:
        used = 10.0
        write = "print('ok')"

        def work(self, copy, task):
            done.append(task)
            (copy / "a.py").write_text(self.write)
            return True, "did it"
    night = Night(Store(":memory:"), workers=[Worker], path=tmp_path / "backlog.md")
    run = NS(step=lambda name, fn: fn(), background=False)
    return night, run, repo, Worker, done


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True).stdout


def test_night_work_lands_on_its_own_branch_only_when_the_test_passes(shift):
    night, run, repo, worker, done = shift
    assert "Write it like this" in night.handle("/night add nowhere: x")
    night.handle("/night add demo: add a greeting | test: python a.py")
    night.handle("/night add demo: break it | test: python missing.py")
    text = night.handle("/night run", run)
    assert text.count("✅") == 1 and text.count("❌") == 1 and "the test fails" in text and "Plan used: 10%" in text
    assert git(repo, "branch", "--list", "night/*").count("night/") == 2 and git(repo, "log", "--oneline", "HEAD").count("\n") == 1
    assert not (repo / "a.py").exists() and night.open() == [] and night.report() == text


def test_night_stops_before_the_limit_and_never_commits_a_key(shift):
    night, run, repo, worker, done = shift
    worker.write = "key = 'sk-" + "a1B2" * 8 + "'"
    night.handle("/night add demo: one")
    assert "something like a key" in night.handle("/night run", run)
    worker.write, worker.used = "print(1)", 75.0
    night.handle("/night add demo: two")
    night.handle("/night add demo: three")
    text = night.handle("/night run", run)
    assert "Stopped early" in text and len(done) == 2 and [t["task"] for t in night.open()] == ["three"]
    assert used_percent({"params": {"rateLimits": {"primary": {"usedPercent": 41}, "secondary": {"usedPercent": 12}}}}) == 41
    assert used_percent({"rate_limit_info": {"utilization": 0.82}}) == 82


def test_nobody_is_asked_at_night():
    worker = night_module.QuietClaude(lambda: False)
    assert worker._ask(0, "Bash", {"command": "git push"}, {"publish something online"}) is False


# ---------------------------------------------------------------- hands and ears
def hand(up, tip=(0.5, 0.5), thumb=(0.9, 0.9)):
    """Landmarks with these fingers up (index, middle, ring, pinky)."""
    points = [NS(x=0.5, y=0.9) for _ in range(21)]
    for finger, (end, base) in enumerate(((8, 5), (12, 9), (16, 13), (20, 17))):
        points[base] = NS(x=tip[0], y=tip[1] + 0.1)
        points[end] = NS(x=tip[0], y=tip[1] if up[finger] else tip[1] + 0.2)
    points[4] = NS(x=thumb[0], y=thumb[1])
    return NS(landmark=points)


def test_pointing_moves_pinching_clicks_once_and_other_hands_do_nothing():
    c, point = HandControl(), (1, 0, 0, 0)
    assert c.update(hand(point, (0.5, 0.5)), 0) == [("move", 0.5, 0.5)]
    assert c.update(hand(point, (0.99, 0.5)), 0.1)[0][1] < 0.75             # smoothed, no jump
    pinch = hand(point, (0.5, 0.5), thumb=(0.51, 0.52))
    assert [c.update(pinch, t) for t in (0.2, 0.3, 0.4)] == [[("click",)], [], []]
    c.update(hand(point), 0.5)
    assert c.update(pinch, 0.6) == [("click",)]
    for pose in ((1, 1, 1, 1), (1, 1, 0, 0), (0, 0, 0, 0)):                 # palm, peace sign and fist keep their old meaning
        assert c.update(hand(pose), 1) == []
    assert c.update(None, 2) == []


def test_three_fingers_change_tabs_and_volume():
    c, three = HandControl(), (1, 1, 1, 0)
    c.update(hand(three, (0.3, 0.5)), 0)
    assert c.update(hand(three, (0.5, 0.5)), 0.2) == [("tab", "next")] and c.update(hand(three, (0.7, 0.5)), 0.4) == []
    c.reset()
    c.update(hand(three, (0.5, 0.5)), 0)
    assert c.update(hand(three, (0.5, 0.42)), 0.2) == [("volume", "up")] and c.update(hand(three, (0.5, 0.5)), 0.4) == [("volume", "down")]


def test_both_wake_phrases_work_the_way_they_are_heard():
    for text in ("hey desk", "Hey, Holo.", "hey hollow open chrome", "hey halo", "ok holodesk"):
        assert is_wake(text), text
    for text in ("the desk is here", "hello there", "they hold on", "hey man", ""):
        assert not is_wake(text), text
