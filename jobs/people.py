"""
Who to write to about a job, and what to say. It looks people up in your own
LinkedIn and writes drafts. There is no code here that sends, connects or
clicks: you copy a draft and send it yourself.
"""

from __future__ import annotations

import re
from datetime import date
from urllib.parse import quote

from .kit import best_proof, master
from .store import Store

SEARCHES_A_DAY = 12             # LinkedIn limits accounts that search like a machine
_PEOPLE = """() => [...document.querySelectorAll('a[href*="/in/"]')].map(a => {
  const card = a.closest('li, [data-view-name], .entity-result, [role=listitem]') || a;
  return {url: a.href.split('?')[0], lines: (card.innerText || '').split('\\n').map(s => s.trim()).filter(Boolean).slice(0, 8)};
})"""


def searches(company: str, school: str, title: str) -> list[tuple[str, str]]:
    team = "engineering" if not re.search(r"\bai\b|machine|applied", title, re.I) else "AI engineering"
    return [("recruiter", f"{company} technical recruiter"), ("hiring manager", f"{company} {team} manager"), ("alumni", f"{company} {school}")]


def read_people(rows: list[dict], role: str, company: str, school: str) -> list[dict]:
    """The first two real matches: LinkedIn pads its results with other companies' people."""
    out, seen = [], set()
    firm = re.sub(r",?\s+(inc|llc|ltd|corp)\.?$", "", company.strip(), flags=re.I).lower()
    for row in rows:
        name = re.sub(r"\s*[•·].*|\s*View .*|,.*", "", row["lines"][0]).strip() if row["lines"] else ""
        # A card also links to your mutual connections: only its first link is this person.
        if name in seen or not re.match(r"[^\W\d]+( [^\W\d]|$)", name) or name.lower().startswith("linkedin member"):
            continue
        seen.add(name)
        lines = [line for line in row["lines"][1:] if "mutual connection" not in line]
        about = next((line for line in lines if re.search(rf"\b{re.escape(firm)}\b", line.lower())), "")
        if not about or role == "alumni" and not re.search(
                rf"\b({re.escape(school)}|UNT|University of North Texas)\b", " ".join(lines), re.I):
            continue
        out.append({"role": role, "name": name, "about": about[:120], "url": row["url"]})
    return out[:2]


def find(on_page, store: Store, job: dict) -> list[dict]:
    """Reads up to three LinkedIn searches. Fewer when today's allowance is used up."""
    me, found = master(), []
    key = f"linkedin:{date.today()}"
    for role, words in searches(job["company"], me["school"], job["title"]):
        used = store.note(key) or 0
        if used >= SEARCHES_A_DAY:
            break
        store.note(key, used + 1)

        def look(page, words=words):
            page.goto("https://www.linkedin.com/search/results/people/?keywords=" + quote(words), wait_until="commit", timeout=30000)
            for _ in range(8):
                page.wait_for_timeout(1200)
                if re.search(r"/login|/authwall|/checkpoint", page.url):
                    return None
                if rows := page.evaluate(_PEOPLE):
                    return rows
            return []
        rows = on_page(look)
        if rows is None:
            return [{"role": "note", "name": "LinkedIn is not signed in", "about": "Sign in to it in HoloDesk's Chrome once.", "url": ""}]
        found += read_people(rows, role, job["company"], me["school"])
    return [{**p, "draft": draft(me, job, p)} for p in found]


def draft(me: dict, job: dict, person: dict) -> str:
    """A connection note under LinkedIn's 300 characters, from your own facts only."""
    first = person["name"].split()[0]
    title = re.sub(r"\s*[(\[].*", "", job["title"]).strip()[:60]
    hello = {"recruiter": f"Hi {first}, I'm applying for {title} at {job['company']}.",
             "alumni": f"Hi {first}, I'm also from {me['school_short']} and applying for {title} at {job['company']}."}.get(
        person["role"], f"Hi {first}, I'm applying for {title} on your side of {job['company']}.")
    ask = {"recruiter": "Happy to share anything useful.", "alumni": "Could I ask you one quick question about working there?"}.get(
        person["role"], "I'd love to hear what matters most in this role.")
    for proof in sorted(best_proof(me, job)[:3], key=len):
        note = f"{hello} I'm a {me['headline']} graduating {me['graduates']} and built {proof}. {ask}"
        if len(note) <= 300:
            return note
    return f"{hello} I'm a {me['headline']} graduating {me['graduates']}. {ask}"
