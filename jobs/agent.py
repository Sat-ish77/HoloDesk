"""
The job agent: finds jobs, gets the papers ready, and shows one card per job.

    /hunt          look for jobs now (also runs by itself each morning)
    /go_12         fill that job's form and show the picture   /drop_12   skip it
    /edit_12 ...   "resume 2", or any wish for the letter      /cards     open the cards on the laptop
    /today         ElevateU's jobs for today                   /prepare_12 write that job's papers again, free
    /sent_12       you wrote to someone there                  /followups what is due
    1 yes 2 no     answers to the questions it asked

Muse's side panel judges (bridge.py), this file does the work on the laptop. It never
submits or writes to anyone by itself: the submit tap is in remote/job_apply.py,
and messages to people are in outreach.py, each behind your yes.
"""

from __future__ import annotations

import base64
import logging
import re
from collections import Counter
from datetime import date, datetime
from urllib.parse import quote_plus

from remote.job_apply import ApplyError, JobApply, applied, load

from . import kit
from .answers import read_reply
from .bridge import Bridge, by_hand
from .desk import ADDRESS, pay
from .outreach import Outreach
from .pipeline import TARGETS, hard_no, score
from .store import FOLLOW_UP_DAYS, job_key

logger = logging.getLogger(__name__)

READS, SEARCHES = 10, 2       # little enough traffic for ElevateU
_KEEP = ("id", "title", "company", "location", "job_type", "is_remote", "h1b_approvals_count", "h1b_sponsor_history", "explicitly_sponsors",
         "no_sponsorship_detected", "overall_score", "autofill", "apply_url", "url", "salary", "salary_min", "salary_range")
_GONE = re.compile(r"no longer (available|accepting|open|active)|position (has been|is) (filled|closed)|job (is )?not found|page not found|"
                   r"posting (has )?(closed|expired)", re.I)


def slim(job: dict) -> dict:
    return {k: job[k] for k in _KEEP if job.get(k) not in (None, "")}


def is_live(url: str) -> bool:
    """False only when the employer's page says the job is gone."""
    import requests
    try:
        r = requests.get(url, timeout=12, headers={"User-Agent": "Mozilla/5.0"})
    except requests.RequestException:
        return True
    return r.status_code not in (404, 410) and "error=true" not in r.url and not _GONE.search(
        re.sub(r"<script.*?</script>", " ", r.text[:200_000], flags=re.S))


class JobAgent(Bridge, Outreach, JobApply):
    live = staticmethod(is_live)
    WORDS = JobApply.WORDS | Outreach.WORDS | Bridge.WORDS | {"hunt", "today", "prepare", "go", "drop", "edit", "answers", "cards", "sent", "followups", "followed", "report"}

    def _step(self, name: str, fn):
        return self.run.step(name, fn) if self.run else fn()

    # ---------------------------------------------------------------- finding
    def _taste(self, job: dict) -> int:
        """You applied to titles like this, or kept skipping them."""
        words = Counter()
        for state, sign in (("applied", 1), ("dropped", -1)):
            for old in self.store.jobs(state)[:40]:
                for w in set(job_key(old).split("|")[1].split()):
                    words[w] += sign
        return sum(words[w] for w in set(job_key(job).split("|")[1].split()))

    def _hunt(self, chat_id: int, _: str) -> str:
        day = date.today().toordinal()
        rows = list(self._step("ElevateU's ranked jobs", lambda: [
            slim(j) for j in self._in_tab(lambda p: load(p, "/job", "/jobs/feed"))["jobs"]]))
        for role in (TARGETS[(day + i) % len(TARGETS)] for i in range(SEARCHES)):
            asked = "role=" + quote_plus(role)
            rows += self._step(f"searching {role}", lambda asked=asked: [slim(j) for j in self._in_tab(
                lambda p: load(p, "/job?" + asked, f"/jobs/search?{asked}&", 80), 120)["jobs"]])
        fresh, out = {}, Counter()
        for job in rows:
            old = self.store.find(job)
            if job_key(job) in fresh or old and old["state"] in ("applied", "dropped", "carded", "filtered"):
                out["seen before"] += 1
            elif why := hard_no(job):
                out[why] += 1
            else:
                fresh[job_key(job)] = job
        good = []
        for job in sorted(fresh.values(), key=lambda j: (j.get("autofill") == "blocked", -(score(j, self._taste(j))["total"] + float(j.get("overall_score") or 0) / 4)))[:READS]:
            full = self._step(f"reading {job['id']}", lambda job=job: self._read(job))
            why = "already applied" if full["applied"] else hard_no(full) or ("" if full.get("apply_url") else "no application link")
            if not why and not self._step(f"checking {job['id']} is open", lambda full=full: self.live(full["apply_url"])):
                why = "closed"
            if why:
                out[why] += 1
                self.store.save({**full, "why": why}, "applied" if full["applied"] else "filtered")
            else:
                good.append({**full, "score": score(full, self._taste(full))})
        if good:
            self._to_muse(chat_id, good)        # it sees only what passed the rules, and only on your tap
        return (f"Looked at {len(rows)} jobs. {len(good)} passed my rules and wait for Muse."
                + ("\nLeft out: " + ", ".join(f"{n} {why}" for why, n in out.most_common(8)) if out else "")
                + (f"\nNot read yet: {len(fresh) - READS}." if len(fresh) > READS else ""))

    def _today(self, chat_id: int, _: str) -> None:
        """ElevateU's own list for today, with the papers it wrote, read from the page you are signed in to."""
        got = self._in_tab(lambda p: load(p, "/job/today?files=1", "/daily-queue", 100), 130)
        self.bank.learn_from_elevateu(got.get("answers"))
        out = []
        for row in got["jobs"]:
            job, draft, old = slim(row), row.get("draft") or {}, self.store.find(row)
            if old and old["state"] in ("applied", "dropped"):
                continue
            if row.get("next") == "fill" and draft.get("resume_pdf") and not draft.get("stale"):
                papers = self._elevateu_papers(job, draft)
            elif old and not kit.stale(old.get("kit")) and not old["kit"].get("source"):
                papers = old["kit"]             # written on this laptop, and still true
            else:                               # no file is taken over, so none can be sent by mistake
                papers = {"stale": draft.get("stale") or "; ".join(draft.get("problems") or ()) or "ElevateU has none ready"}
            job = {**(old or {}), **job, "kit": papers}
            n = self.store.save({**job, "score": score(job, self._taste(job))}, "carded")
            why = kit.stale(papers)
            out.append(f"{len(out) + 1}. {job['title']}\nCompany: {job['company']}\n{job.get('apply_url') or 'no link'}\n" + (
                f"By hand: {by_hand(job).removeprefix('manual: ')}" if by_hand(job) else f"Papers: Prepare again, {why.rstrip('.')}\n/prepare_{n}" if why else f"Papers: fresh\n/go_{n}"))
        self._send(chat_id, f"ElevateU today: {len(out)} open job(s).\n\n" + "\n\n".join(out) if out else "ElevateU has no open jobs for today.")

    @staticmethod
    def _elevateu_papers(job: dict, draft: dict) -> dict:
        folder = kit.OUT / (re.sub(r"[^\w-]", "_", str(job["id"]))[:50] + "_elevateu")
        folder.mkdir(parents=True, exist_ok=True)
        papers = {"folder": str(folder), "letter": "", "letter_text": draft.get("cover_letter") or "", "template": 0, "source": "ElevateU"}
        for name, file, data in (("resume", "resume.pdf", draft["resume_pdf"]), ("letter", "cover_letter.pdf", draft.get("cover_letter_pdf"))):
            if data:
                (folder / file).write_bytes(base64.b64decode(data))
                papers[name] = str(folder / file)
        return papers

    def _prepare(self, chat_id: int, number: str) -> None:
        """New papers from your facts as they are now: free, no model."""
        job = self._card_job(number)
        full = self._read(job)                  # also proves that ElevateU is signed in
        if full.pop("applied") or job["state"] == "applied":
            raise ApplyError(f"You already applied to {job['title']} at {job['company']}.")
        full["score"] = score(full, self._taste(full))
        full["kit"] = kit.build(self.mind, full, self.store.note("layout") or 0)
        self.card(chat_id, {**full, "n": self.store.save(full, "carded")})

    def _read(self, job: dict) -> dict:
        work = self._in_tab(lambda p: load(p, f"/job/{job['id']}", "/workspace"))
        return {**job, **slim(work["job"]), "description": (work["job"].get("description") or "")[:7000],
                "applied": applied(work.get("application") or {})}

    # ---------------------------------------------------------------- the card
    def card(self, chat_id: int, job: dict) -> None:
        n, s, old = job["n"], job["score"], kit.stale(job["kit"])
        if not old:
            self._file(chat_id, job["kit"]["resume"], f"Resume for {job['company']}")
            if job["kit"]["letter"]:
                self._file(chat_id, job["kit"]["letter"], f"Cover letter for {job['company']}")
        self._send(chat_id, (
            f"💼 {job['title']}\n{job['company']} · {job.get('location') or 'location not given'}\n\n"
            f"Match {s['total']}/100 ({', '.join(s['stack'][:6]) or 'no stack match'})\nPay: {pay(job)}\nSponsorship: {s['evidence']}\n"
            + (f"Why: {job['why']}\n" if job.get("why") else "") + (f"⚠ Prepare again: {old}\n" if old else f"Resume: {'from ElevateU' if job['kit'].get('source') else 'layout %s' % job['kit']['template']}\n")
            + (f"Muse on sponsorship: {job['sponsors']}\n" if job.get("sponsors") else "") + ("Apply by hand: this site can't be filled for you.\n" if job.get("autofill") == "blocked" else "") + f"\n{job['apply_url']}"),
            buttons=[("Prepare again", f"/prepare_{n}") if old else ("Apply", f"/go_{n}"), ("Skip", f"/drop_{n}"), ("Edit", f"/edit_{n}"), ("I applied myself", f"/applied_{n}")])

    def _card_job(self, number: str) -> dict:
        job = self.store.job(int(number)) if number.isdigit() else None
        if not job:
            raise ApplyError("I don't have that job. /hunt finds new ones.")
        return job

    def _go(self, chat_id: int, number: str) -> None:
        job = self._card_job(number)
        if job["state"] == "applied":
            raise ApplyError(f"You already applied to {job['title']} at {job['company']}.")
        if self._papers_ok(chat_id, job):
            self._send(chat_id, f"Filling the form for {job['title']} at {job['company']}.")
            self._fill_form(chat_id, job)

    def _drop(self, chat_id: int, number: str) -> None:
        job = self._card_job(number)
        self.store.save(job, "dropped")
        self._send(chat_id, f"Skipped {job['title']} at {job['company']}.")

    def _edit(self, chat_id: int, number: str) -> None:
        job, wish = self._card_job(number), self.rest
        if not wish:
            return self._send(chat_id, (
                f"What should change? Send one of these:\n/edit_{number} resume 1   your own file\n"
                f"/edit_{number} resume 2   plain, for tracking systems\n/edit_{number} resume 3   impact first\n"
                f"/edit_{number} make the letter shorter"))
        layout = re.fullmatch(r"(?:resume|layout|template)\s*([123])", wish, re.I)
        old = job.get("kit") or {}
        if why := kit.stale(old):
            raise ApplyError(f"The papers for {job['title']} at {job['company']} can't be edited, {why.rstrip('.')}. /prepare_{number} writes new ones first.")
        if layout:
            self.store.note("layout", int(layout[1]))       # your choice holds for the next cards too
        job["kit"] = kit.build(self.mind, job, int(layout[1]), old["letter_text"]) if layout else \
            kit.build(self.mind, job, old["template"], wish=wish)
        self.store.save(job, "carded")
        self.card(chat_id, job)

    def _answers(self, chat_id: int, text: str) -> None:
        text = self.rest or text
        asked = (self.store.note("asked") or {}).get("questions")
        if not asked:
            raise ApplyError("No questions are open.")
        job = self.store.note("asked")["job"]
        got = read_reply(text, asked)
        if not got:
            raise ApplyError("I couldn't match that to the questions. One per line, like:\n1 yes\n2 no")
        for i, value in got.items():
            self.bank.remember(asked[i]["label"], value, asked[i]["options"], job["company"])
        self.store.note("asked", {"job": job, "questions": [q for i, q in enumerate(asked) if i not in got]})
        kept = self._save_to_elevateu([{"label": asked[i]["label"], "value": v, "options": asked[i]["options"]} for i, v in got.items()])
        self._send(chat_id, f"Saved for {job['title']} at {job['company']}: " + "; ".join(f"{asked[i]['label'].rstrip('* ')[:40]} = {v}" for i, v in got.items())
                   + ("" if kept else "\n(Saved on this laptop only: ElevateU did not take them.)"))
        self._fill_form(chat_id, job)

    def _cards(self, chat_id: int, _: str) -> None:
        import webbrowser
        webbrowser.open(ADDRESS.read_text(encoding="utf-8"))
        self._send(chat_id, f"{len(self.store.jobs('carded'))} card(s) open on the laptop.")

    # ---------------------------------------------------------------- after applying
    def _sent(self, chat_id: int, number: str) -> None:
        job = self._card_job(number)
        job["outreach"] = [*(job.get("outreach") or []), str(date.today())]
        self.store.save(job, job["state"])
        if job["state"] == "applied":
            self.store.applied(job)             # the week starts again
        self._send(chat_id, f"Noted: you wrote to someone at {job['company']}.")

    def _followed(self, chat_id: int, number: str) -> None:
        self.store.sql("update jobs set follow_up='' where id=?", int(self._card_job(number)["n"]))
        self._send(chat_id, "Done, off the list.")

    def follow_ups(self) -> str:
        due = self.store.due(str(date.today()))
        return "\n\n".join([
            f"📮 {j['title']} at {j['company']}\nDraft, not sent: Hi, I applied for {j['title']} last week and I'm still very interested. "
            f"Is there anything else I can share? {kit.master()['name']}\n/followed_{j['n']}" for j in due] + self.due_people())

    def _followups(self, chat_id: int, _: str) -> None:
        self._send(chat_id, self.follow_ups() or f"Nothing is due. A follow-up comes up {FOLLOW_UP_DAYS} days after you apply.")

    def _report(self, chat_id: int, _: str) -> None:
        since = datetime.combine(date.today(), datetime.min.time()).timestamp()
        lines = [f"📋 Jobs today, {date.today():%d %B}"]
        for state, says in (("applied", "Applied"), ("carded", "Waiting for you"), ("dropped", "Skipped")):
            if rows := self.store.jobs(state, since=0 if state == "carded" else since):
                lines.append(f"{says}: " + "; ".join(f"{j['title'][:45]} at {j['company']}" for j in rows[:8]))
        if wrote := self.store.sql("select id from people where sent_at=?", str(date.today())):
            lines.append("Wrote to: " + "; ".join(f"{p['name']} ({p['company']})" for p in (self._person(r["id"]) for r in wrote)))
        if len(lines) == 1:
            lines.append("Nothing new. /hunt looks now.")
        if (self.store.note("asked") or {}).get("questions"):
            job = self.store.note("asked")["job"]
            lines.append(f"❓ Questions are still open for {job['title']} at {job['company']}.")
        if due := self.follow_ups():
            lines.append(due)
        lines += [said for extra in self.report_lines if (said := extra())]
        self._send(chat_id, "\n".join(lines))
