"""
The task queue: one thing at a time, saved to disk after every step.

A task is a kind ("chat", "command", "job") and its arguments. Its function gets
a Run and does its work through run.step(), whose results are saved, so a task
cut off by a crash or a reboot carries on after its last finished step.
run.once() is for what must never happen twice (submit, send): if the laptop
died in the middle of one, the task parks and asks instead of trying again.
"""

from __future__ import annotations

import json
import logging
import sqlite3
import threading
import time
from pathlib import Path

from brain.budget import NeedsYes, _usd, meter
from brain.llm import LLMError

from . import receipts

logger = logging.getLogger(__name__)

BACKOFF = (5, 20, 60)               # three retries, then park
BEAT_AFTER, BEAT_EVERY = 300, 600
STALE_SEC = 12 * 3600               # after a long time off, ask before carrying on
MAX_CRASHES = 3
URGENT, NORMAL, BACKGROUND = 0, 1, 2


class Transient(Exception):
    """Worth trying again: network, a slow page, a busy model."""


class Blocked(Exception):
    """Only the user can move this on. The text says how."""


class Stopped(Exception):
    pass


class Yielded(Exception):
    """Background work steps aside for something you asked for."""


RETRY = (Transient, LLMError, ConnectionError, TimeoutError)


class Run:
    """What a task's function works with."""

    def __init__(self, tasks: "Tasks", row: dict):
        self.tasks, self.id, self.chat_id = tasks, row["id"], row["chat_id"]
        self.args, self.saved = json.loads(row["args"]), json.loads(row["saved"])
        self.background = row["priority"] == BACKGROUND
        self.receipt: dict = {}         # what the task wants on its receipt: steps, filled, proof, approval

    def check(self) -> None:
        if not self.tasks.go_on():
            raise Stopped
        if self.background and any(t["priority"] < BACKGROUND for t in self.tasks.listed("queued")):
            raise Yielded

    def step(self, name: str, fn):
        """fn() once; its JSON result is kept, and returned as is after a restart."""
        if name in self.saved:
            return self.saved[name]
        self.tasks.update(self.id, step=name)
        self.tasks.watch(self.tasks.running or {"id": self.id, "title": name, "chat_id": self.chat_id}, "acting", "thinking" if name == "answer" else name)
        for attempt in range(len(BACKOFF) + 1):
            self.check()
            try:
                value = fn()
                break
            except RETRY as e:
                logger.info("task %s, %s: try %d failed: %s", self.id, name, attempt + 1, e)
                if attempt == len(BACKOFF):
                    raise Blocked(f"{e} (tried {attempt + 1} times)") from e
                self.tasks.stopping.wait(self.tasks.backoff[attempt])
        self.save(name, value)
        return value

    def save(self, name: str, value) -> None:
        self.saved[name] = value
        self.tasks.update(self.id, saved=json.dumps(self.saved, ensure_ascii=False))

    def once(self, key: str, fn, unclear: str):
        """For what cannot be undone. Never retried, and never run twice for one key."""
        self.check()
        state = self.tasks.claim(key)
        if state == "done":
            raise Blocked("That was already done before, so I did not do it again.")
        if state == "started":
            raise Blocked(unclear)
        value = fn()
        self.tasks.settle(key)
        return value


class Tasks:
    def __init__(self, path: Path | str = ":memory:", say=lambda chat_id, text, buttons=(): None, halted=lambda: False, backoff=BACKOFF):
        self.say, self.halted, self.backoff = say, halted, backoff
        self.kinds: dict = {}
        self.hold = lambda: False           # True while a question is open: only its answer may run
        self.stopping = threading.Event()
        self.paused = threading.Event()
        self.watch = lambda task, label, text="": None      # shows what is going on: service/live.py
        self.running: dict | None = None
        self.alive = False
        self._lock = threading.RLock()
        self._wake = threading.Event()
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.executescript("""
            create table if not exists tasks(id integer primary key, kind text, title text, args text, chat_id integer,
                priority integer, state text default 'queued', step text default '', saved text default '{}', note text default '',
                crashes integer default 0, key text unique, created real, updated real);
            create table if not exists once(key text primary key, state text, at real);""")

    # --- storage ---
    def _sql(self, sql: str, *args) -> list[dict]:
        with self._lock, self._db:
            return [dict(r) for r in self._db.execute(sql, args).fetchall()]

    def update(self, task_id: int, **fields) -> None:
        fields["updated"] = time.time()
        self._sql(f"update tasks set {', '.join(f'{k}=?' for k in fields)} where id=?", *fields.values(), task_id)

    def get(self, task_id: int) -> dict | None:
        return next(iter(self._sql("select * from tasks where id=?", task_id)), None)

    def listed(self, *states) -> list[dict]:
        return self._sql(f"select * from tasks where state in ({','.join('?' * len(states))}) order by priority, id", *states)

    def claim(self, key: str) -> str:
        """'' when the key is new (and now marked started), else how far it got."""
        with self._lock:
            if seen := self._sql("select state from once where key=?", key):
                return seen[0]["state"]
            self._sql("insert into once values(?, 'started', ?)", key, time.time())
            return ""

    def settle(self, key: str, state: str = "done") -> None:
        self._sql("update once set state=?, at=? where key=?", state, time.time(), key)

    def release(self, key: str) -> None:
        """It certainly did not happen, so it may be tried again."""
        self._sql("delete from once where key=?", key)

    # --- adding and steering ---
    def add(self, kind: str, title: str, args: dict, chat_id: int = 0, priority: int = NORMAL, key: str | None = None,
            state: str = "queued") -> int | None:
        """The new task's number, or None when this key was already queued once."""
        now = time.time()
        with self._lock:
            if key and self._sql("select 1 from tasks where key=?", key):
                return None
            self._sql("insert into tasks(kind, title, args, chat_id, priority, key, created, updated, state) values(?,?,?,?,?,?,?,?,?)",
                      kind, title[:80], json.dumps(args, ensure_ascii=False), chat_id, priority, key, now, now, state)
            task_id = self._sql("select max(id) as id from tasks")[0]["id"]
        self._wake.set()
        return task_id

    def place(self, task_id: int) -> int:
        """1 for the one that runs next, 0 when it is not waiting."""
        return next((i for i, t in enumerate(self.listed("queued"), 1) if t["id"] == task_id), 0)

    def go_on(self) -> bool:
        """Waits while paused. False: you said stop."""
        while self.paused.is_set() and not self.stopping.is_set() and not self.halted():
            time.sleep(0.05)
        return not (self.stopping.is_set() or self.halted())

    def stop_current(self) -> bool:
        if self.running is None:
            return False
        self.stopping.set()
        return True

    def stop_all(self) -> int:
        """The kill switch: nothing that was waiting starts by itself after /resume."""
        waiting = self.listed("queued")
        for task in waiting:
            self.update(task["id"], state="stopped")
        self.stop_current()
        return len(waiting)

    def retry(self, task_id: int) -> bool:
        task = self.get(task_id)
        if not task or task["state"] not in ("parked", "stopped"):
            return False
        self.update(task_id, state="queued", crashes=0, note="")
        self._wake.set()
        return True

    def ask_pay(self, task_id: int, price: NeedsYes) -> None:
        """Parks the task and puts the price to you. Only /pay_N, your tap, lets it go on."""
        task = self.get(task_id)
        self.update(task_id, state="parked", note=f"waits for your yes to paid AI ({price.model})",
                    saved=json.dumps({**json.loads(task["saved"]), "pay": price.model}, ensure_ascii=False))
        self.say(task["chat_id"], price.question(f"#{task_id} {task['title']}"),
                 [(f"Allow, at most {_usd(price.most)}", f"/pay_{task_id}"), ("No", f"/cancel_{task_id}")])

    def pay(self, task_id: int) -> bool:
        """Your tap: this task may use this model. Another task, or another model, asks again."""
        task = self.get(task_id)
        saved = json.loads(task["saved"]) if task and task["state"] == "parked" else {}
        if not (model := saved.pop("pay", "")):
            return False
        meter().allow(_bill(task), model)
        self.update(task_id, saved=json.dumps(saved, ensure_ascii=False))
        return self.retry(task_id)

    def cancel(self, task_id: int) -> bool:
        if self.running and self.running["id"] == task_id:
            return self.stop_current()
        task = self.get(task_id)
        if not task or task["state"] not in ("queued", "parked", "stopped"):
            return False
        self.update(task_id, state="cancelled")
        return True

    def describe(self) -> str:
        lines = []
        if now := self.running:
            step = (self.get(now["id"]) or {}).get("step")
            lines.append(f"▶ #{now['id']} {now['title']}, {_minutes(time.time() - now['began'])}"
                         + (f" ({step})" if step else "") + f"  /cancel_{now['id']}")
        if self.paused.is_set():
            lines.append("⏸ Paused. /continue carries on.")
        lines += [f"{i}. #{t['id']} {t['title']}  /cancel_{t['id']}" for i, t in enumerate(self.listed("queued")[:8], 1)]
        lines += [f"❗ #{t['id']} {t['title']}: {t['note'][:120] or 'stopped'}  /retry_{t['id']}"
                  for t in self.listed("parked", "stopped")[-5:]]
        return "\n".join(lines) or "No tasks."

    # --- running ---
    def start(self) -> None:
        self.alive = True
        self.recover()
        threading.Thread(target=self._work, daemon=True, name="tasks").start()
        threading.Thread(target=self._beats, daemon=True, name="tasks-heartbeat").start()

    def recover(self) -> None:
        """Whatever was running when the process died goes back in the queue."""
        for task in self.listed("running"):
            crashes, old = task["crashes"] + 1, time.time() - task["updated"] > STALE_SEC
            if crashes >= MAX_CRASHES or old:
                why = "it is from a while ago" if old else f"I stopped {crashes} times while doing it"
                self.update(task["id"], state="parked", crashes=crashes, note=why)
                self.say(task["chat_id"], f"❗ #{task['id']} {task['title']} was cut off, and {why}. /retry_{task['id']} carries on.")
            else:
                self.update(task["id"], state="queued", crashes=crashes)
                self.say(task["chat_id"], f"🔁 I was restarted. Carrying on with #{task['id']} {task['title']}.")

    def _next(self) -> dict | None:
        if self.halted() or self.paused.is_set():
            return None
        waiting = self.listed("queued")
        if self.hold():
            waiting = [t for t in waiting if t["priority"] == URGENT]
        return waiting[0] if waiting else None

    def drain(self) -> None:
        while task := self._next():
            self.run_one(task)

    def _work(self) -> None:
        while self.alive:
            try:
                self.drain()
            except Exception:
                logger.exception("the task queue hit an error")
            self._wake.wait(1)
            self._wake.clear()

    def run_one(self, task: dict) -> None:
        self.stopping.clear()
        self.running = {**task, "began": time.time(), "beat": time.time() + BEAT_AFTER - BEAT_EVERY}
        self.update(task["id"], state="running")
        name = f"#{task['id']} {task['title']}"
        meter().task = bill = _bill(task)
        meter().title = task["title"]
        run, result = Run(self, task), "done"
        self.watch(task, "acting", task["title"])
        try:
            final = self.kinds[task["kind"]](run)
            self.update(task["id"], state="done", step="", note=str(final or "")[:500])
            if final:
                cost = meter().line(bill)
                self.say(task["chat_id"], f"✅ {name}\n{final}" + (f"\n\n({cost})" if cost else ""))
        except Yielded:
            result = ""                         # not over: it comes back
            self.update(task["id"], state="queued")
        except Stopped:
            result = "stopped"
            self.update(task["id"], state="stopped")
            self.say(task["chat_id"], f"⏹ Stopped {name}. /retry_{task['id']} carries on where it was.")
        except NeedsYes as e:
            result = f"waiting for you: paid AI ({e.model}) is not allowed yet"
            self.ask_pay(task["id"], e)
        except Exception as e:
            if not isinstance(e, (Blocked, *RETRY)):
                logger.exception("task %s failed", task["id"])
            why = str(e) or type(e).__name__
            result = f"blocked: {why[:200]}"
            self.update(task["id"], state="parked", note=why[:500])
            self.say(task["chat_id"], f"❗ {name} is blocked: {why}\n/retry_{task['id']}   /cancel_{task['id']}")
        finally:
            if result:
                spent, seconds = meter().line(bill), time.time() - self.running["began"]
                result = run.receipt.pop("result", result) if result == "done" else result
                self.watch(task, result.partition(":")[0], f"{seconds:.1f} s, {spent or 'free'}" + result.partition(":")[1] + result.partition(":")[2])
                receipts.write(id=task["id"], task=task["title"], source="telegram" if task["chat_id"] else "laptop", seconds=round(seconds, 2),
                               waited=round(self.running["began"] - task["created"], 2), cost=spent, result=result, **run.receipt)
            self.running = None
            meter().task = meter().title = ""

    def beat(self, now: float) -> None:
        task = self.running
        if task and now - task["beat"] >= BEAT_EVERY:
            task["beat"] = now
            row = self.get(task["id"]) or {}
            self.say(task["chat_id"], f"⏱ Still on #{task['id']} {task['title']}: {_minutes(now - task['began'])}"
                     + (f", now at: {row['step']}" if row.get("step") else "") + f".  /cancel_{task['id']}")

    def _beats(self) -> None:
        while self.alive:
            time.sleep(15)
            self.beat(time.time())


def _bill(task: dict) -> str:
    return f"{task['id']}:{task['created']:.0f}"


def _minutes(seconds: float) -> str:
    return f"{seconds / 60:.0f} min" if seconds >= 90 else f"{seconds:.0f} s"
