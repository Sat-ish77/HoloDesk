"""
What the job agent remembers, on this laptop only (data/jobs.db): every job it
looked at and what became of it, the answers you gave on forms, and small notes.
"""

from __future__ import annotations

import json
import re
import sqlite3
import threading
import time
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
FOLLOW_UP_DAYS = 7


def job_key(job: dict) -> str:
    """One role at one company, however the posting spells it."""
    company = re.sub(r"\b(inc|llc|ltd|corp|corporation|co|the)\b", " ", (job.get("company") or "").lower())
    title = re.sub(r"\(.*?\)|\[.*?\]| - .*", " ", (job.get("title") or "").lower())
    return "|".join(" ".join(re.findall(r"[a-z0-9+#]+", part)) for part in (company, title))


class Store:
    def __init__(self, path: Path | str = DATA / "jobs.db"):
        self._lock = threading.RLock()
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.executescript("""
            create table if not exists jobs(id integer primary key, key text unique, state text, data text,
                follow_up text default '', created real, updated real);
            create table if not exists answers(key text primary key, question text, answer text, options text, source text, day text);
            create table if not exists notes(key text primary key, value text);
            create table if not exists people(id integer primary key, job int, company text, url text unique, data text, state text default 'draft',
                version int default 1, sent_at text default '', follow_up text default '');""")

    def sql(self, sql: str, *args) -> list[dict]:
        with self._lock, self._db:
            return [dict(r) for r in self._db.execute(sql, args).fetchall()]

    def note(self, key: str, value=None):
        """Read a note, or write it when a value is given."""
        if value is None:
            rows = self.sql("select value from notes where key=?", key)
            return json.loads(rows[0]["value"]) if rows else None
        self.sql("insert or replace into notes values(?,?)", key, json.dumps(value, ensure_ascii=False))

    # --- jobs ---
    def save(self, job: dict, state: str) -> int:
        """Insert or update by company and title. An applied job never goes back."""
        key, now = job_key(job), time.time()
        data = {k: v for k, v in job.items() if k not in ("n", "state", "follow_up")}
        with self._lock:
            old = self.find(job)
            if old:
                self.sql("update jobs set data=?, state=?, updated=? where id=?",
                         json.dumps({**{k: v for k, v in old.items() if k not in ("n", "state", "follow_up")}, **data}, ensure_ascii=False),
                         "applied" if old["state"] == "applied" else state, now, old["n"])
                return old["n"]
            self.sql("insert into jobs(key, state, data, created, updated) values(?,?,?,?,?)",
                     key, state, json.dumps(data, ensure_ascii=False), now, now)
            return self.sql("select id from jobs where key=?", key)[0]["id"]

    @staticmethod
    def _job(row: dict) -> dict:
        return {**json.loads(row["data"]), "n": row["id"], "state": row["state"], "follow_up": row["follow_up"]}

    def job(self, number: int) -> dict | None:
        return next((self._job(r) for r in self.sql("select * from jobs where id=?", number)), None)

    def find(self, job: dict) -> dict | None:
        return next((self._job(r) for r in self.sql("select * from jobs where key=?", job_key(job))), None)

    def jobs(self, *states, since: float = 0) -> list[dict]:
        return [self._job(r) for r in self.sql(
            f"select * from jobs where state in ({','.join('?' * len(states))}) and updated>=? order by updated desc", *states, since)]

    def applied(self, job: dict) -> None:
        number = self.save(job, "applied")
        self.sql("update jobs set follow_up=? where id=?", str(date.today() + timedelta(days=FOLLOW_UP_DAYS)), number)

    def due(self, day: str) -> list[dict]:
        return [self._job(r) for r in self.sql("select * from jobs where state='applied' and follow_up<>'' and follow_up<=?", day)]
