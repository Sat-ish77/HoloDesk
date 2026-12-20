"""
What the model calls cost, and where they stop.

Every call is written to data/usage.db, which the overlay and the daemon share.
A task or a day over its limit stops with a plain message instead of spending on.
"""

from __future__ import annotations

import os
import sqlite3
import threading
import time
from datetime import date
from pathlib import Path

# US dollars per million tokens: input, cached input, output (looked up December 2026).
PRICES = {"gpt-5.5": (5.0, 0.5, 30.0), "gpt-5.4-mini": (0.75, 0.075, 4.5), "gpt-4o-mini": (0.15, 0.075, 0.6)}


class OverBudget(RuntimeError):
    """Not an LLMError on purpose: trying again would spend more."""


def price(model: str, tokens_in: int, cached: int, tokens_out: int) -> float:
    # An unknown model counts as the dearest one, so a new name cannot slip under the limit.
    known = next((p for name, p in sorted(PRICES.items(), key=lambda kv: -len(kv[0])) if model.startswith(name)), max(PRICES.values(), key=lambda p: p[2]))
    return ((tokens_in - cached) * known[0] + cached * known[1] + tokens_out * known[2]) / 1e6


class Meter:
    def __init__(self, path: Path | str, day_usd: float | None = None, task_usd: float | None = None, task_calls: int | None = None):
        def limit(given, name, default):
            return float(os.getenv(name, default)) if given is None else given
        self.day_usd = limit(day_usd, "HOLODESK_DAILY_USD", "3")
        self.task_usd = limit(task_usd, "HOLODESK_TASK_USD", "0.75")
        self.task_calls = limit(task_calls, "HOLODESK_TASK_CALLS", "60")
        self.task = ""                  # set by the queue; "" for the overlay, which only has the day's limit
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(path), check_same_thread=False, timeout=10)
        self._db.execute("create table if not exists calls(at real, day text, task text, model text, tokens_in int, cached int, tokens_out int, usd real)")

    def _sum(self, where: str, *args) -> tuple[int, float]:
        with self._lock:
            calls, usd = self._db.execute(f"select count(*), coalesce(sum(usd), 0) from calls where {where}", args).fetchone()
        return calls, usd

    def check(self) -> None:
        if self.day_usd and (spent := self._sum("day=?", str(date.today()))[1]) >= self.day_usd:
            raise OverBudget(f"I stopped: today's AI budget is used up (${spent:.2f} of ${self.day_usd:.2f}). Simple commands still work. "
                             "It starts again tomorrow, or raise HOLODESK_DAILY_USD in .env.")
        if self.task:
            calls, usd = self._sum("task=?", self.task)
            if calls >= self.task_calls or usd >= self.task_usd:
                raise OverBudget(f"I stopped this task: it reached its limit ({calls} AI calls, ${usd:.2f}). What was done so far is kept.")

    def add(self, model: str, usage: dict) -> None:
        cached = int((usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)
        tokens = int(usage.get("prompt_tokens") or 0), cached, int(usage.get("completion_tokens") or 0)
        with self._lock, self._db:
            self._db.execute("insert into calls values(?,?,?,?,?,?,?,?)", (time.time(), str(date.today()), self.task, model, *tokens, price(model, *tokens)))

    def line(self, task: str = "") -> str:
        """'4 AI calls, $0.03' for a task, or for today. '' when there were none."""
        calls, usd = self._sum("task=?", task) if task else self._sum("day=?", str(date.today()))
        return f"{calls} AI call{'s' * (calls != 1)}, ${usd:.2f}" + ("" if task else f" of ${self.day_usd:.2f} today") if calls else ""


_meter: Meter | None = None


def meter() -> Meter:
    global _meter
    if _meter is None:
        path = Path(__file__).resolve().parent.parent / "data" / "usage.db"
        path.parent.mkdir(parents=True, exist_ok=True)
        _meter = Meter(path)
    return _meter
