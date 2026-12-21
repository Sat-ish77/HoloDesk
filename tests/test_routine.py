"""Costs, habits, the night shift, and hands and wake words without a camera or microphone."""
import subprocess
import threading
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
def paid(monkeypatch, http=None, path=":memory:"):
    m = budget.Meter(path)
    monkeypatch.setattr(budget, "_meter", m)
    http = http or Http()
    return m, http, OpenAICompatibleBackend("https://api.openai.com/v1", "k", "gpt-5.4-mini", session=http, attempts=1)


def ask(llm, text, **more):
    return llm.chat([{"role": "user", "content": text}], **more)


def test_the_limits_are_in_the_code_and_env_can_only_lower_them(monkeypatch):
    for name in ("DAILY", "TASK", "MONTHLY"):
        monkeypatch.setenv(f"HOLODESK_{name}_USD", "50")
    m = budget.Meter(":memory:")
    assert (m.day_usd, m.task_usd, m.month_usd, budget.CEILING_USD) == (0.25, 0.10, 7.00, 1.00)
    monkeypatch.setenv("HOLODESK_DAILY_USD", "0.05")
    assert budget.Meter(":memory:").day_usd == 0.05


def test_a_task_a_day_and_the_approved_dollar_stop_before_the_call(monkeypatch, allowed):
    m, http, llm = paid(monkeypatch)
    spent, bodies = lambda: m._sum("1=1")[1], http.bodies
    m.task, m.title = "1:1", "mail Asha"
    ask(llm, "a")
    assert m.line("1:1") == "1 AI call, $0.0457"                      # 50k at $0.75, 50k cached at $0.075, 1k out at $4.50, per million
    ask(llm, "a")
    assert len(bodies) == 1                                          # the same question again is free
    ask(llm, "b")
    with pytest.raises(budget.OverBudget, match=r"this task at its limit of \$0.10"):
        ask(llm, "c " * 15_000)                                       # 9 cents used: this one could pass 10
    assert len(bodies) == 2 and spent() < 0.10                       # refused before anything was sent
    for task in "234":
        m.task = task
        try:
            for text in "de":
                ask(llm, task + text)
        except budget.OverBudget:
            break
    with pytest.raises(budget.OverBudget, match="stopped for this day.*/cost_more"):
        ask(llm, "f " * 15_000)
    m.allow_more()
    with pytest.raises(budget.OverBudget, match="stopped for this day.*starts again tomorrow"):
        for i in range(60):
            m.task = f"more:{i}"
            ask(llm, str(i))
    assert 0.9 < spent() < 1.05
    assert budget.price("gpt-9-new", 1000, 0, 0) == budget.price("gpt-5.5", 1000, 0, 0)


def test_the_month_stops_even_on_an_approved_day(monkeypatch):
    m, http, llm = paid(monkeypatch)
    first = f"{datetime.now():%Y-%m}-00"                             # any other day of this month
    m._db.execute("insert into calls(at, day, task, model, usd) values(0, ?, 'x', 'm', 6.999)", (first,))
    m.allow_more()
    with pytest.raises(budget.OverBudget, match=r"this month: \$7.00 of \$7.00.*on the 1st"):
        ask(llm, "a" * 5000)
    assert not http.bodies


def test_warning_at_80_percent_and_the_stop_each_reach_the_phone_once(monkeypatch, allowed):
    m, http, llm = paid(monkeypatch)
    for i in range(5):
        m.task = str(i)
        ask(llm, str(i))
    with pytest.raises(budget.OverBudget):
        ask(llm, "x " * 30_000, model="gpt-5.5")
    plan, *_ = planner()
    told = []
    plan.notify = told.append
    night = datetime(2026, 12, 14, 0, 30)
    plan.tick(night), plan.tick(night)
    assert len(told) == 2 and "92% of this day" in told[0] and told[1].startswith("🔴 The AI is stopped for this day")


def test_two_calls_at_the_same_moment_cannot_book_the_same_cents(monkeypatch, tmp_path, allowed):
    """The overlay and the daemon are two programs on one file."""
    meters, won = [budget.Meter(tmp_path / "u.db") for _ in range(2)], []

    def grab(m, i):
        m.task = str(i)
        try:
            won.append(m.reserve("x", 0, 0, usd=0.09))
        except budget.OverBudget:
            pass
    threads = [threading.Thread(target=grab, args=(meters[i % 2], i)) for i in range(2)]
    [t.start() for t in threads], [t.join() for t in threads]
    for i in range(2, 8):
        grab(meters[i % 2], i)
    assert len(won) == 2 and meters[0]._sum("1=1")[1] == 0.18        # a third would make 27 cents


def test_a_refused_call_is_free_and_an_unanswered_one_is_not(monkeypatch, allowed):
    class Bad(Http):
        def post(self, url, **more):
            if self.what == "400":
                return NS(status_code=400, headers={}, text="no")
            raise OSError(self.what)
    m, http, llm = paid(monkeypatch, Bad())
    for what, calls in (("400", 0), ("NewConnectionError: offline", 0), ("Read timed out", 1)):
        http.what = what
        with pytest.raises(Exception):
            ask(llm, "a")
        assert m._sum("1=1")[0] == calls, what


def test_the_other_paid_clients_go_through_the_same_meter(monkeypatch):
    import connectors.openai_client as oc
    from brain.tools import computer
    from speech.stt import CloudSTT
    m = budget.Meter(":memory:")
    monkeypatch.setattr(budget, "_meter", m)
    m._db.execute("insert into calls(at, day, task, model, usd) values(0, ?, 'x', 'm', 0.25)", (f"{datetime.now():%Y-%m-%d}",))
    sent = []
    create = lambda **k: sent.append(k)
    client = oc.OpenAIClient()
    client._client = NS(chat=NS(completions=NS(create=create)))
    with pytest.raises(RuntimeError, match="stopped for this day"):
        client.vision_query("aGk=", "what is this")
    with pytest.raises(budget.OverBudget):
        computer.computer_task({"goal": "x"}, NS(engine=None), client=NS(beta=NS(messages=NS(create=create))), pyautogui=NS(size=lambda: (100, 100)))
    assert CloudSTT(base_url="https://api.openai.com/v1", api_key="k" * 30, session=NS(post=create)).transcribe(b"0" * 9000)["text"] == ""
    assert sent == []


def test_cost_command_and_only_your_tap_lifts_the_day(monkeypatch, allowed):
    from remote.telegram_bridge import TelegramBridge
    m, http, llm = paid(monkeypatch)
    with m.billing("7:1", "mail Asha"):
        ask(llm, "a")
    engine, _, _ = make_engine([])
    sent = []
    bridge = TelegramBridge(engine, "T", {7})
    bridge.send_message = lambda chat, text, buttons=(): sent.append((text, list(buttons)))

    def says(user, text):
        bridge.handle_update({"update_id": 1, "message": {"chat": {"id": user, "type": "private"}, "from": {"id": user}, "text": text, "date": datetime.now().timestamp()}})
    says(7, "/cost")
    assert "AI today: $0.0457 of $0.25, $0.20 left" in sent[0][0] and "$0.0457  mail Asha: 1 call to gpt-5.4-mini, " in sent[0][0] and "tokens read" in sent[0][0]
    assert sent[0][1] == [("Allow up to $1.00 today", "/cost_more")]
    says(8, "/cost_more")
    assert m.day_limit() == 0.25
    says(7, "/cost_more")
    assert m.day_limit() == 1.00 and "of $1.00" in sent[-1][0] and sent[-1][1] == []


def test_a_task_over_its_limit_ends_with_a_plain_message():
    engine, backend, log = make_engine([call("open_app", name="chrome"), lambda m, t: (_ for _ in ()).throw(budget.OverBudget("I stopped this task: limit"))])
    reply = engine.reply("do a long thing")
    assert reply.text == "I stopped this task: limit" and not reply.transient and len(log) == 1


def test_the_small_model_works_and_the_strong_one_only_replans(monkeypatch, allowed):
    m = budget.Meter(":memory:")
    monkeypatch.setattr(budget, "_meter", m)
    script = [call("system_status"), call("broken"), call("open_app", name="a"), call("broken", again=1), call("open_app", name="b"), call("open_app", name="c"), say("Done.")]
    engine, backend, _ = make_engine(script)
    engine.cfg.max_turns = 9
    engine.cfg.chat_model, engine.cfg.fast_model, engine.cfg.vision_model = "gpt-5.4-mini-strong", "fast", "v"
    engine.reply("do several things please")
    assert [c["model"] for c in backend.calls] == ["fast"] * 4 + ["gpt-5.4-mini-strong"] * 2 + ["fast"]
    m._db.execute("insert into calls(at, day, task, model, usd) values(0, ?, 'x', 'm', 0.249)", (f"{datetime.now():%Y-%m-%d}",))
    engine.backend.script, engine.backend.calls = list(script), []
    engine.reply("do several things please")
    assert {c["model"] for c in backend.calls} == {"fast"}           # no money for the strong one


def test_a_picture_only_after_a_cheaper_look_or_when_you_ask_for_it():
    from brain.tools.registry import Tool
    seen = []
    tools = [Tool("look_at_screen", "Picture.", lambda a, c: seen.append(1) or {"ok": True, "answer": "a page"}), Tool("look", "Controls.", lambda a, c: {"ok": True})]
    engine, backend, _ = make_engine([call("look_at_screen"), call("look"), call("look_at_screen"), say("It is open.")], extra_tools=tools)
    engine.reply("is the mail gone")
    refused = next(x["content"] for x in backend.calls[1]["messages"] if x["role"] == "tool")
    assert "costs money" in refused and seen == [1]
    engine, *_ = make_engine([call("look_at_screen"), say("A page.")], extra_tools=tools)
    engine.reply("what's on my screen")
    assert seen == [1, 1]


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
