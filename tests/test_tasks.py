import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

from service.tasks import BEAT_AFTER, Blocked, Tasks, Transient

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def rig():
    said = []
    return Tasks(say=lambda chat, text: said.append(text), backoff=(0, 0, 0)), said


def test_a_killed_process_carries_on_after_its_last_finished_step(tmp_path):
    # A real second process, killed the hard way in the middle of step two.
    db, log = tmp_path / "t.db", tmp_path / "log.txt"
    worker = textwrap.dedent(f"""
        import os, sys
        sys.path.insert(0, r"{ROOT}")
        from service.tasks import Tasks
        from pathlib import Path; from service import receipts; receipts.FILE = Path({str(tmp_path / 'receipts.jsonl')!r})
        die = sys.argv[1] == "die"
        def write(word):
            with open(r"{log}", "a") as f: f.write(word + " ")
            return word
        def job(run):
            run.step("one", lambda: write("one"))
            run.step("two", lambda: os._exit(9) if die else write("two"))
            return "finished"
        t = Tasks(r"{db}", say=lambda c, m: write(m.split()[0].encode("ascii", "ignore").decode() or "msg"))
        t.kinds["job"] = job
        if die: t.add("job", "demo", {{}}, key="k")
        else:
            t.recover(); assert t.add("job", "demo", {{}}, key="k") is None
        t.drain()
    """)
    assert subprocess.run([sys.executable, "-c", worker, "die"]).returncode == 9
    subprocess.run([sys.executable, "-c", worker, "live"], check=True)
    words = log.read_text().split()
    assert words.count("one") == 1 and words.count("two") == 1
    assert Tasks(db).get(1)["state"] == "done"


def test_a_passing_fault_is_retried_three_times_then_parked_with_the_reason(rig):
    tasks, said = rig
    tries = []

    def flaky(run):
        def go():
            tries.append(1)
            if len(tries) < run.args["good_at"]:
                raise Transient("Wi-Fi is down")
            return "ok"
        return run.step("fetch", go)
    tasks.kinds["job"] = flaky
    tasks.add("job", "second try", {"good_at": 4})
    tasks.drain()
    assert len(tries) == 4 and said[-1].startswith("✅")
    tries.clear()
    number = tasks.add("job", "never", {"good_at": 99})
    tasks.drain()
    assert len(tries) == 4 and "blocked: Wi-Fi is down (tried 4 times)" in said[-1] and tasks.get(number)["state"] == "parked"
    assert tasks.retry(number) and tasks.listed("queued")


def test_what_cannot_be_undone_runs_once_and_an_unclear_one_is_never_repeated(rig):
    tasks, said = rig
    sent = []

    def send(run):
        return run.once("send:asha", lambda: sent.append(1) or run.args["die"] and 1 / 0 or "sent", "Check the Sent folder first.")
    tasks.kinds["job"] = send
    tasks.add("job", "a", {"die": False})
    tasks.add("job", "b", {"die": False})
    tasks.drain()
    assert len(sent) == 1 and "already done" in said[-1]
    tasks.release("send:asha")
    tasks.add("job", "c", {"die": True})              # dies after the send, before it is marked done
    tasks.add("job", "d", {"die": False})
    tasks.drain()
    assert len(sent) == 2 and "Check the Sent folder first." in said[-1]


def test_the_kill_switch_parks_waiting_tasks_so_resume_starts_nothing(rig):
    tasks, said = rig
    ran = []
    tasks.kinds["job"] = lambda run: ran.append(run.id)
    tasks.add("job", "a", {})
    assert tasks.stop_all() == 1
    tasks.drain()
    assert ran == [] and "/retry_1" in tasks.describe()


def test_a_long_run_says_so_now_and_then_and_repeated_crashes_park_it(rig):
    tasks, said = rig
    began = time.time()

    def long(run):
        tasks.beat(began + 60)
        assert said == []
        tasks.beat(began + BEAT_AFTER + 5)
        tasks.beat(began + BEAT_AFTER + 60)
        assert len(said) == 1 and "Still on #1 long" in said[0]
        raise Blocked("needs a login")
    tasks.kinds["job"] = long
    tasks.add("job", "long", {})
    tasks.drain()
    assert "needs a login" in said[-1]
    for _ in range(3):
        tasks.update(1, state="running")
        tasks.recover()
    assert tasks.get(1)["state"] == "parked" and "stopped 3 times" in said[-1]
