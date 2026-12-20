"""
After you applied: the people worth writing to, one Telegram card each.

    /reach_12      find them again      /applied_12   you applied by hand: mark it and find them
    /write_3_1     your yes: send exactly that text      /pass_3   no      /reword_3 ...   change it
    /unpause       LinkedIn works again

The only code that writes to anyone is invite() and mail(), and only _write()
calls them, with the text of the card you tapped. Three people per company at
most. The first sign of a LinkedIn limit stops all of it until you say so.
"""

from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path

from remote.job_apply import ApplyError

from . import kit, muse, people
from .store import FOLLOW_UP_DAYS, job_key

A_COMPANY, SENDS_A_DAY = 3, 9
_SENT = re.compile(r"invitation[^.\n]{0,80}\bsent\b|\bpending\b", re.I)
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def invite(page, person: dict) -> tuple[str, str]:
    """A LinkedIn invitation with the note: ('sent' | 'unclear' | 'limit', what the page said).
    ApplyError means it stopped before pressing Send."""
    slug = re.search(r"/in/([^/?#]+)", person["url"])
    if not slug:
        raise ApplyError("That person has no LinkedIn address I can use.")
    page.goto(f"{people.LINKEDIN}/preload/custom-invite/?vanityName={slug[1]}", wait_until="commit", timeout=30000)
    add = page.get_by_role("button", name="Add a note", exact=True)
    for _ in range(20):
        page.wait_for_timeout(700)
        if said := people.trouble(page):
            return "limit", said
        if add.count():
            break
    else:
        raise ApplyError(f"LinkedIn offers no invitation for {person['name']}: you may be connected already, or one is open. Nothing was sent.")
    if person["name"].lower() not in page.get_by_role("dialog").last.inner_text().lower():
        raise ApplyError(f"LinkedIn's box is not for {person['name']}. Nothing was sent.")
    add.click(timeout=5000)
    note = page.locator("textarea[name=message]")
    note.fill(person["note"], timeout=5000)
    send = page.get_by_role("button", name="Send invitation", exact=True)
    if note.input_value() != person["note"] or send.count() != 1 or not send.is_enabled():
        raise ApplyError("LinkedIn did not take the note as it is. Nothing was sent.")
    send.click(timeout=5000)
    for _ in range(12):
        page.wait_for_timeout(700)
        if said := people.trouble(page):
            return "limit", said
        if not note.count() and _SENT.search(page.evaluate("document.body.innerText")):
            return "sent", ""
    page.goto(person["url"], wait_until="commit", timeout=30000)       # the profile shows Pending once it is out
    for _ in range(8):
        page.wait_for_timeout(1000)
        if page.get_by_role("button", name=re.compile("^Pending")).count():
            return "sent", ""
    return "unclear", ""


def mail(page, person: dict, subject: str) -> tuple[str, str]:
    """The same through Gmail, for someone whose address you gave."""
    from brain.tools.browser import _gmail_draft
    from browser.sites import gmail
    page.goto(gmail.GMAIL_URL, wait_until="domcontentloaded", timeout=30000)
    if "mail.google.com" not in page.url:
        raise ApplyError("Gmail is not signed in on HoloDesk's Chrome. Nothing was sent.")
    for step in (lambda: gmail.compose(page), lambda: gmail.type_to(page, person["email"]), lambda: {"success": page.keyboard.press("Tab") is None},
                 lambda: gmail.fill_subject(page, subject), lambda: gmail.fill_message(page, person["note"])):
        if not (done := step())["success"]:
            raise ApplyError(f"Gmail did not let me write it: {done.get('error')}. Nothing was sent.")
    page.wait_for_timeout(800)
    shown = _gmail_draft(page)
    if [a.lower() for a in shown["to"]] != [person["email"].lower()] or shown["subject"] != subject or shown["body"].split() != person["note"].split():
        raise ApplyError("Gmail's draft is not exactly what you approved, so I left it as a draft. Nothing was sent.")
    if not (done := gmail.click_send(page))["success"]:
        raise ApplyError(f"I could not press Send in Gmail: {done.get('error')}")
    for _ in range(20):
        page.wait_for_timeout(500)
        if page.get_by_text("Message sent").count():
            return "sent", ""
    return "unclear", ""


class Outreach:
    """Part of the job agent; it uses its store, queue and browser."""
    WORDS = {"reach", "applied", "write", "pass", "reword", "unpause"}

    def _submit(self, chat_id: int, number: str) -> None:
        job = self._current(number)["job"]
        super()._submit(chat_id, number)
        done = self.store.find(job)
        if done and done["state"] == "applied":
            command = f"/reach_{done['n']}"
            self.tasks.add("command", command, {"text": command}, chat_id, key=command)

    def _applied(self, chat_id: int, number: str) -> None:
        job = self._card_job(number)
        self.store.applied(job)
        self._send(chat_id, f"Marked as applied: {job['title']} at {job['company']}. I'll look for the right people there.")
        self._reach(chat_id, number)

    # ---------------------------------------------------------------- finding
    def _reach(self, chat_id: int, number: str) -> None:
        job, me = self._card_job(number), kit.master()
        if job["state"] != "applied":
            raise ApplyError(f"First apply to {job['title']} at {job['company']}. If you did it by hand, tap /applied_{number}.")
        firm = job_key(job).split("|")[0]
        if not (ids := [r["id"] for r in self.store.sql("select id from people where job=? and state='draft'", job["n"])]):
            self._not_stopped()
            known = {r["url"]: r["state"] for r in self.store.sql("select url, state from people")}
            room = A_COMPANY - len(self.store.sql("select id from people where company=? and state<>'passed'", firm))
            if room < 1:
                raise ApplyError(f"You already have {A_COMPANY} people at {job['company']}. That is the most I write to.")
            try:
                found = [p for p in people.find(self._in_tab, self.store, job) if p["url"] not in known]
            except people.LinkedInStop as e:
                self._stop_all(chat_id, str(e))
                return
            picked = muse.pick_people(self.mind, me, job, found, room)
            if not picked:
                return self._send(chat_id, f"I found nobody at {job['company']} who is clearly right for this, so there is no one to write to. "
                                           f"Searches today: {self.store.note(people.today()) or 0} of {people.SEARCHES_A_DAY}.")
            for p in picked:
                self.store.sql("insert into people(job, company, url, data) values(?,?,?,?)", job["n"], firm, p["url"], json.dumps(p, ensure_ascii=False))
                ids.append(self.store.sql("select id from people where url=?", p["url"])[0]["id"])
        for name, paper in (("Resume", "resume"), ("Cover letter", "letter")):
            if Path((job.get("kit") or {}).get(paper) or "-").is_file():
                self._file(chat_id, job["kit"][paper], f"{name} for {job['company']}")
        self._send(chat_id, f"📮 {job['title']} at {job['company']}: {len(ids)} to write to. Nothing is sent before your yes.\n{job.get('apply_url') or ''}")
        for number in ids:
            self._note_card(chat_id, self._person(number))

    def _person(self, number) -> dict:
        rows = self.store.sql("select * from people where id=?", int(number))
        if not rows:
            raise ApplyError("I don't have that person any more.")
        return {**json.loads(rows[0]["data"]), **{k: rows[0][k] for k in ("id", "job", "company", "state", "version", "sent_at", "follow_up")}}

    def _note_card(self, chat_id: int, p: dict) -> None:
        job = self._card_job(str(p["job"]))
        self._send(chat_id, (
            f"👤 {p['name']}, {p['role']}\n{p['about']}\n{p['url']}\nFor: {job['title']} at {job['company']}\n"
            + (f"Same school, from their profile: {p['school']}\n" if p.get("school") else "")
            + (f"By email to {p['email']}\n" if p.get("email") else "By LinkedIn invitation\n") + f"\n{p['note']}"),
            buttons=[("Yes, send", f"/write_{p['id']}_{p['version']}"), ("No", f"/pass_{p['id']}"), ("Edit", f"/reword_{p['id']}")])

    # ---------------------------------------------------------------- your answer
    def _pass(self, chat_id: int, number: str) -> None:
        p = self._person(number)
        # Someone already written to stays counted; only the reminder goes.
        self.store.sql("update people set state=case state when 'draft' then 'passed' else state end, follow_up='' where id=?", p["id"])
        self._send(chat_id, f"Okay, nothing goes to {p['name']}." if p["state"] == "draft" else f"Okay, no more reminders about {p['name']}.")

    def _reword(self, chat_id: int, number: str) -> None:
        p, wish = self._person(number), self.rest
        if p["state"] != "draft":
            raise ApplyError(f"That one is closed: {p['state']}.")
        if not wish:
            return self._send(chat_id, f"Send one of these:\n/reword_{number} make it shorter\n/reword_{number} Hi {p['name'].split()[0]}, your own text\n"
                                       f"/reword_{number} name@company.com   to send it by email instead")
        if _EMAIL.fullmatch(wish):
            p["email"] = wish
        elif re.match(r"(hi|hello|hey|dear)\b", wish, re.I):
            p["note"] = re.sub(r"\s*[—–]\s*", ", ", wish)
            if len(p["note"]) > people.NOTE_CHARS and not p.get("email"):
                raise ApplyError(f"LinkedIn takes {people.NOTE_CHARS} letters and this has {len(p['note'])}. Make it shorter.")
        elif note := muse.reword(self.mind, kit.master(), self._card_job(str(p["job"])), p, wish):
            p["note"] = note
        else:
            raise ApplyError(f"I could not change it that way and stay with the facts. Write it yourself: /reword_{number} Hi {p['name'].split()[0]}, ...")
        self.store.sql("update people set data=?, version=version+1 where id=?",
                       json.dumps({k: p.get(k) for k in ("role", "name", "about", "url", "school", "note", "email")}, ensure_ascii=False), p["id"])
        self._note_card(chat_id, self._person(number))

    def _write(self, chat_id: int, number: str) -> None:
        who, _, version = number.partition("_")
        p = self._person(who)
        if p["state"] != "draft":
            raise ApplyError({"sent": f"That already went to {p['name']} on {p['sent_at']}.", "passed": f"You said no to {p['name']}."}.get(
                p["state"], f"I pressed Send for {p['name']} once and could not tell if it went. Look at your sent messages first."))
        if version != str(p["version"]):
            self._send(chat_id, "That card is old. This is the text now:")
            return self._note_card(chat_id, p)
        if not p.get("email"):
            self._not_stopped()
        if len(self.store.sql("select id from people where sent_at=?", str(date.today()))) >= SENDS_A_DAY:
            raise ApplyError(f"{SENDS_A_DAY} messages went out today, which is the most. Tap Yes again tomorrow.")
        if len(self.store.sql("select id from people where company=? and sent_at<>''", p["company"])) >= A_COMPANY:
            raise ApplyError(f"{A_COMPANY} people there have a message from you already. That is the most.")
        job, key = self._card_job(str(p["job"])), f"write:{p['url']}"
        if self.tasks.claim(key):
            raise ApplyError(f"A message to {p['name']} was already started once. Look at your sent messages first.")
        self.store.sql("update people set state='unclear', sent_at=? where id=?", str(date.today()), p["id"])     # true until we know better
        try:
            how, said = self._in_tab((lambda page: mail(page, p, f"{job['title']} at {job['company']}")) if p.get("email") else (lambda page: invite(page, p)), 90)
        except ApplyError as e:
            if not e.transient:             # it stopped before pressing
                self._not_sent(p, key)
            raise ApplyError(str(e) if not e.transient else f"The browser stopped answering while I was sending to {p['name']}, so I can't tell if it went. "
                                                            "Look at your sent messages.") from e
        self.engine.policy.audit({"event": "send_note", "source": "telegram", "tool": "email" if p.get("email") else "linkedin", "ok": how == "sent",
                                  "arguments": {"to": p["name"], "company": job["company"], "url": p["url"]}})
        if how == "limit":
            self._not_sent(p, key)
            return self._stop_all(chat_id, said)
        if how == "unclear":
            raise ApplyError(f"I pressed Send for {p['name']}, but the page did not confirm it. Look at your sent messages; I won't press it again.")
        again = date.today() + timedelta(days=FOLLOW_UP_DAYS)
        self.tasks.settle(key)
        self.store.sql("update people set state='sent', follow_up=? where id=?", str(again), p["id"])
        self._send(chat_id, f"✅ Sent to {p['name']} at {job['company']}. I'll remind you on {again:%d %B}.")

    def _not_sent(self, p: dict, key: str) -> None:
        self.store.sql("update people set state='draft', sent_at='' where id=?", p["id"])
        self.tasks.release(key)

    # ---------------------------------------------------------------- limits
    def _not_stopped(self) -> None:
        if why := self.store.note("linkedin:stopped"):
            raise ApplyError(f"LinkedIn is stopped since {why['day']}: {why['why']}\nLook at LinkedIn yourself first, then /unpause.")

    def _stop_all(self, chat_id: int, why: str) -> None:
        self.store.note("linkedin:stopped", {"day": str(date.today()), "why": why})
        self._send(chat_id, f"⛔ LinkedIn said: {why}\nI stopped all searching and sending there. Look at it yourself, then /unpause.")

    def _unpause(self, chat_id: int, _: str) -> None:
        self.store.sql("delete from notes where key='linkedin:stopped'")
        self._send(chat_id, "LinkedIn is on again.")

    def due_people(self) -> list[str]:
        me = kit.master()["name"]
        return [f"📮 {p['name']}: you wrote on {p['sent_at']}\nDraft, not sent: Hi {p['name'].split()[0]}, I wanted to follow up on my note from last week. "
                f"I'm still very interested and happy to share anything useful. {me}\n/pass_{p['id']} when done"
                for p in (self._person(r["id"]) for r in self.store.sql("select id from people where state='sent' and follow_up<>'' and follow_up<=?", str(date.today())))]
