"""
What the AI costs, and where it stops. No paid call leaves without passing here,
and none passes without your tap: a yes covers one model in one task.

Before a call the most it can cost is booked in data/usage.db, which the overlay
and the daemon share; a call that does not fit is not made. The booking becomes
the real price when the answer is in, and stays when nobody can tell.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import threading
import time
from contextlib import contextmanager
from datetime import date
from pathlib import Path

# The limits, in US dollars. .env can lower them, never raise them.
DAY_USD, CEILING_USD, TASK_USD, MONTH_USD, TASK_CALLS = 0.25, 1.00, 0.10, 7.00, 60
WARN_AT = 0.8

# US dollars per million tokens: input, cached input, output (looked up December 2026).
PRICES = {"gpt-5.5": (5.0, 0.5, 30.0), "gpt-5.4-mini": (0.75, 0.075, 4.5), "gpt-4o": (2.5, 1.25, 10.0), "gpt-4o-mini": (0.15, 0.075, 0.6),
          "muse-spark-1.3": (1.25, 0.15, 4.25), "muse-wonder-1.0": (4.0, 0.2, 20.0),
          "claude-opus-5-5": (4.0, 0.2, 20.0), "claude-sonnet-5-5": (2.0, 0.1, 10.0), "claude-haiku-5-5": (0.1, 0.01, 0.5)}
_PICTURE = re.compile(r"(?:data:image/\w+;base64,)?[A-Za-z0-9+/=]{2000,}")
PICTURE_TOKENS = 3000


class OverBudget(RuntimeError):
    """Not an LLMError on purpose: trying again would spend more."""


class NeedsYes(OverBudget):
    """A paid call you have not allowed. Nothing was sent and nothing is paid."""

    def __init__(self, model: str, usd: float, most: float, left: str):
        super().__init__(f"This needs paid AI ({model}), and you have not allowed it for this task. Nothing was paid.")
        self.model, self.usd, self.most, self.left = model, usd, most, left
        self.why = "none of my free commands does this, so a paid model would work out the steps"

    def question(self, title: str) -> str:
        return (f"💵 This needs paid AI. Nothing is paid yet.\n\nTask: {title[:200]}\nModel: {self.model}\nWhy: {self.why}\n"
                f"Cost: the first question at most {_usd(self.usd)}, the whole task never more than {_usd(self.most)}\n{self.left}")


def price(model: str, tokens_in: int, cached: int, tokens_out: int) -> float:
    # An unknown model counts as the dearest one, so a new name cannot slip under the limit.
    known = next((p for name, p in sorted(PRICES.items(), key=lambda kv: -len(kv[0])) if model.startswith(name)), max(PRICES.values(), key=lambda p: p[2]))
    return ((tokens_in - cached) * known[0] + cached * known[1] + tokens_out * known[2]) / 1e6


def most_tokens(*sent) -> int:
    """More than these messages can be: English is about 4 letters a token, counted here as 2.5."""
    text, pictures = _PICTURE.subn("", json.dumps(sent, ensure_ascii=False, default=str))
    plain = sum(c < "\x80" for c in text)
    return int(plain / 2.5) + len(text) - plain + pictures * PICTURE_TOKENS + 50


def _tokens(usage) -> tuple[int, int, int]:
    """OpenAI's and Anthropic's way of counting, as a dict or an SDK object."""
    u = usage if isinstance(usage, dict) else usage.model_dump()
    if "input_tokens" in u:
        cached = int(u.get("cache_read_input_tokens") or 0)
        return int(u["input_tokens"] or 0) + cached + int(u.get("cache_creation_input_tokens") or 0), cached, int(u.get("output_tokens") or 0)
    return int(u.get("prompt_tokens") or 0), int((u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0), int(u.get("completion_tokens") or 0)


class Meter:
    def __init__(self, path: Path | str):
        def limit(name, most):
            return min(float(os.getenv(name) or most), most)
        self.day_usd, self.task_usd = limit("HOLODESK_DAILY_USD", DAY_USD), limit("HOLODESK_TASK_USD", TASK_USD)
        self.month_usd, self.task_calls = limit("HOLODESK_MONTHLY_USD", MONTH_USD), limit("HOLODESK_TASK_CALLS", TASK_CALLS)
        self.task = self.title = ""     # set by the queue
        self._own = threading.local()   # set by billing(), for the thread that asks
        self._lock = threading.RLock()
        self._db = sqlite3.connect(str(path), check_same_thread=False, timeout=10, isolation_level=None)
        self._db.execute("create table if not exists calls(at real, day text, task text, model text, tokens_in int, cached int, tokens_out int, usd real)")
        if "title" not in [c[1] for c in self._db.execute("pragma table_info(calls)")]:
            self._db.execute("alter table calls add column title text default ''")
        if "ms" not in [c[1] for c in self._db.execute("pragma table_info(calls)")]:
            self._db.execute("alter table calls add column ms int default 0")
        self._db.execute("create table if not exists approved(day text primary key)")
        self._db.execute("create table if not exists yes(task text, model text, primary key(task, model))")
        self._db.execute("create table if not exists news(key text primary key, text text, sent int default 0)")

    # ---------------------------------------------------------------- who pays
    @contextmanager
    def billing(self, task: str, title: str):
        before = getattr(self._own, "who", None)
        self._own.who = (task, title)
        try:
            yield
        finally:
            self._own.who = before

    def _who(self) -> tuple[str, str]:
        # Nothing is free of the task limit: what belongs to no task shares one a day.
        return getattr(self._own, "who", None) or (self.task or f"background:{date.today()}", self.title or "background")

    # ---------------------------------------------------------------- your yes
    def allow(self, task: str, model: str) -> None:
        """Called by your own tap on Telegram and nothing else."""
        if not task.startswith("background"):
            with self._lock:
                self._db.execute("insert or ignore into yes values(?,?)", (task, model))

    def allowed(self, model: str) -> bool:
        with self._lock:
            return self._db.execute("select 1 from yes where task=? and model=?", (self._who()[0], model)).fetchone() is not None

    def _needs_yes(self, model: str, usd: float) -> NeedsYes:
        month, day = ((name, limit, max(0.0, limit - spent)) for name, _, spent, limit in self._periods())
        most = min(self.task_usd - self._sum("task=?", self._who()[0])[1], day[2], month[2])
        return NeedsYes(model, usd, most, f"Left today: {_usd(day[2])} of ${day[1]:.2f}. Left this month: {_usd(month[2])} of ${month[1]:.2f}")

    # ---------------------------------------------------------------- the limits
    def _sum(self, where: str, *args) -> tuple[int, float]:
        with self._lock:
            return self._db.execute(f"select count(*), coalesce(sum(usd), 0) from calls where {where}", args).fetchone()

    def day_limit(self) -> float:
        with self._lock:
            return CEILING_USD if self._db.execute("select 1 from approved where day=?", (str(date.today()),)).fetchone() else self.day_usd

    def allow_more(self) -> None:
        """Up to the ceiling, today only. Called by your own tap on Telegram and nothing else."""
        with self._lock:
            self._db.execute("insert or ignore into approved values(?)", (str(date.today()),))

    def _periods(self):
        day = date.today()
        return (("month", f"{day:%Y-%m}", self._sum("day like ?", f"{day:%Y-%m}-%")[1], self.month_usd),
                ("day", str(day), self._sum("day=?", str(day))[1], self.day_limit()))

    def _refusal(self, usd: float) -> tuple[str, str]:
        """(which limit, what to say), or two empty texts when it fits."""
        for name, when, spent, limit in self._periods():
            if spent + usd > limit:
                more = ("It starts again on the 1st." if name == "month" else "It starts again tomorrow." if limit >= CEILING_USD
                        else f"It starts again tomorrow, or /cost_more on Telegram allows up to ${CEILING_USD:.2f} for today only.")
                return f"{name}:{when}:{limit}", (f"The AI is stopped for this {name}: ${spent:.2f} of ${limit:.2f} is used"
                        + (f", and the next step could cost ${usd:.2f}" if spent < limit else "") + f". Simple commands still work and cost nothing. {more}")
        calls, spent = self._sum("task=?", self._who()[0])
        if calls >= self.task_calls or spent + usd > self.task_usd:
            return "task", f"I stopped this task at its limit of ${self.task_usd:.2f}: {calls} AI calls, ${spent:.2f}. What was done so far is kept."
        return "", ""

    def fits(self, model: str, *sent, max_out: int = 700) -> bool:
        return self.allowed(model) and not self._refusal(price(model, most_tokens(*sent), 0, max_out))[0]

    def reserve(self, model: str, tokens_in: int, max_out: int, usd: float | None = None) -> int:
        """Books the most this call can cost, or raises OverBudget (NeedsYes when only your tap is missing)."""
        usd = price(model, tokens_in, 0, max_out) if usd is None else usd
        task, title = self._who()
        with self._lock:
            self._db.execute("begin immediate")         # the overlay and the daemon never book the same cents
            try:
                key, why = self._refusal(usd)
                if not why and not self.allowed(model):
                    raise self._needs_yes(model, usd)
                if not why:
                    return self._db.execute("insert into calls(at, day, task, model, tokens_in, cached, tokens_out, usd, title) values(?,?,?,?,?,0,?,?,?)",
                                            (time.time(), str(date.today()), task, model, tokens_in, max_out, usd, title[:60])).lastrowid
                if key != "task":
                    self._db.execute("insert or ignore into news(key, text) values(?,?)", (f"stop:{key}", f"🔴 {why}"))
            finally:
                self._db.execute("commit")
        raise OverBudget(why)

    def settle(self, booking: int, usage) -> None:
        """The real price. Without a count from the provider the booking stays as it is."""
        with self._lock:
            self._db.execute("update calls set ms=(?-at)*1000 where rowid=?", (time.time(), booking))
            if usage and any(tokens := _tokens(usage)):
                model = self._db.execute("select model from calls where rowid=?", (booking,)).fetchone()[0]
                self._db.execute("update calls set tokens_in=?, cached=?, tokens_out=?, usd=? where rowid=?", (*tokens, price(model, *tokens), booking))
            for name, when, spent, limit in self._periods():
                if spent >= WARN_AT * limit:
                    self._db.execute("insert or ignore into news(key, text) values(?,?)", (
                        f"warn:{name}:{when}:{limit}", f"🟡 AI spending is at {spent / limit:.0%} of this {name}'s limit: ${spent:.2f} of ${limit:.2f}. /cost shows what used it."))

    def release(self, booking: int) -> None:
        """The provider refused it or was never reached: nothing to pay."""
        with self._lock:
            self._db.execute("delete from calls where rowid=?", (booking,))

    def pay(self, model: str, messages, max_out: int, send):
        """send() through an SDK, booked before and priced after."""
        booking = self.reserve(model, most_tokens(messages), max_out)
        try:
            reply = send()
        except Exception as e:
            if getattr(e, "status_code", None) or "Connection" in type(e).__name__:     # a timeout may still be charged
                self.release(booking)
            raise
        self.settle(booking, getattr(reply, "usage", None))
        return reply

    # ---------------------------------------------------------------- what you see
    def news(self) -> list[str]:
        """Warnings and stops you have not been told about, from either program. Each comes once."""
        with self._lock:
            rows = self._db.execute("select key, text from news where sent=0").fetchall()
            self._db.executemany("update news set sent=1 where key=?", [(key,) for key, _ in rows])
        return [text for _, text in rows]

    def line(self, task: str) -> str:
        """'4 AI calls, $0.03', or '' when there were none."""
        calls, usd = self._sum("task=?", task)
        return f"{calls} AI call{'s' * (calls != 1)}, {_usd(usd)}" if calls else ""

    def report(self) -> str:
        (_, _, month, month_limit), (_, today, day, limit) = self._periods()
        left = max(0.0, min(limit - day, month_limit - month))
        out = [f"💵 AI today: {_usd(day)} of ${limit:.2f}" + (" (stopped)" if day >= limit else f", {_usd(left)} left"),
               f"This month: {_usd(month)} of ${month_limit:.2f}. One task: at most ${self.task_usd:.2f}",
               "Paid AI runs only after your tap, one task at a time."]
        for head, name, group, also in (("Per task today", "title", "task", "group_concat(distinct model)"), ("Per model today", "model", "model", "''")):
            with self._lock:
                rows = self._db.execute(f"select max({name}), {also}, count(*), sum(usd), sum(tokens_in), sum(tokens_out), avg(nullif(ms, 0)) from calls "
                                        f"where day=? group by {group} order by sum(usd) desc limit 8", (today,)).fetchall()
            if rows:
                out += ["", head] + [
                    f"{_usd(usd)}  {said or 'no task name'}: {calls} call{'s' * (calls != 1)}" + (f" to {models.replace(',', ', ')}" if models else "")
                    + f", {_k(sent)} tokens read, {_k(back)} written" + (f", {ms / 1000:.1f} s each" if ms else "") for said, models, calls, usd, sent, back, ms in rows]
        return "\n".join(out)


def _usd(usd: float) -> str:
    return f"${usd:.2f}" if usd >= 0.1 or not usd else f"${usd:.4f}"


def _k(tokens: int) -> str:
    return f"{tokens / 1000:.1f}k" if tokens >= 1000 else str(tokens)


_meter: Meter | None = None


def meter() -> Meter:
    global _meter
    if _meter is None:
        path = Path(__file__).resolve().parent.parent / "data" / "usage.db"
        path.parent.mkdir(parents=True, exist_ok=True)
        _meter = Meter(path)
    return _meter
