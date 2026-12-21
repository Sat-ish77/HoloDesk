"""
Who to write to about a job, and what a note may say. It looks people up in your
own LinkedIn, reading only. There is no code here that sends, connects or
clicks: that is in outreach.py, after your yes.
"""

from __future__ import annotations

import json
import re
from datetime import date
from urllib.parse import quote

from .kit import best_proof, master, out_of_date
from .pipeline import OTHER_LANGUAGE
from .store import Store

LINKEDIN = "https://www.linkedin.com"
NOTE_CHARS = 300                # what its invitation takes
SEARCHES_A_DAY = 12             # LinkedIn limits accounts that search like a machine
_PEOPLE = """() => [...document.querySelectorAll('a[href*="/in/"]')].map(a => {
  const card = a.closest('li, [data-view-name], .entity-result, [role=listitem]') || a;
  return {url: a.href.split('?')[0], lines: (card.innerText || '').split('\\n').map(s => s.trim()).filter(Boolean).slice(0, 8)};
})"""


_STOP = re.compile(r"[^\n]*(invitation limit|reached (the|your) [^\n]{0,40}limit|commercial use limit|temporarily restricted|account (is|has been) restricted|"
                   r"unusual activity|quick security check|verify (you're|you are) (a )?human|too many requests|try again (later|tomorrow|next week))[^\n]*", re.I)


class LinkedInStop(RuntimeError):
    """LinkedIn asked to slow down or sign in. Nobody tries again before you looked."""


def today() -> str:
    return f"linkedin:{date.today()}"


def searches(company: str, school: str, title: str) -> list[tuple[str, str]]:
    team = "engineering" if not re.search(r"\bai\b|machine|applied", title, re.I) else "AI engineering"
    return [("recruiter", f"{company} technical recruiter"), ("alumni", f"{company} {school}"), ("hiring manager", f"{company} {team} manager"),
            ("hr", f"{company} human resources")]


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
        if not about:
            continue
        # Cards seldom show a school; find() reads it on the profile.
        alumni = role == "alumni" or bool(_school(school).search(" ".join(lines)))
        out.append({"role": role, "name": name, "about": about[:120], "url": row["url"], "maybe_alumni": alumni})
    return out[:3 if role == "alumni" else 2]


def trouble(page) -> str:
    """What LinkedIn says when it wants you to stop or sign in, or ''."""
    if re.search(r"/login|/authwall|/uas/", page.url):
        return "it is not signed in on HoloDesk's Chrome"
    if "/checkpoint" in page.url:
        return "it wants to check that it is really you"
    try:
        said = _STOP.search(page.evaluate("document.body ? document.body.innerText : ''"))
    except Exception:                   # between two pages
        return ""
    return said[0].strip() if said else ""


def find(on_page, store: Store, job: dict) -> list[dict]:
    """Reads up to four LinkedIn searches, fewer when today's allowance is used up. Reading only."""
    me, found = master(), {}

    def read(url: str, look):
        def job_(page):
            page.goto(url, wait_until="commit", timeout=30000)
            for _ in range(8):
                page.wait_for_timeout(1200)
                if said := trouble(page):
                    return {"stop": said}
                if got := look(page):
                    return {"got": got}
            return {}
        answer = on_page(job_)
        if said := answer.get("stop"):
            raise LinkedInStop(said)
        return answer.get("got")

    for role, words in searches(job["company"], me["school"], job["title"]):
        used = store.note(today()) or 0
        if used >= SEARCHES_A_DAY:
            break
        store.note(today(), used + 1)
        rows = read(f"{LINKEDIN}/search/results/people/?keywords=" + quote(words), lambda page: page.evaluate(_PEOPLE)) or []
        for person in read_people(rows, role, job["company"], me["school"]):
            found.setdefault(person["url"], person)
    for person in found.values():
        if person.pop("maybe_alumni"):
            # A search result can name a school for many reasons. Only their own education section is proof.
            person["school"] = read(person["url"].rstrip("/") + "/details/education/", lambda page: school_line(
                page.evaluate("(document.querySelector('main') || document.body).innerText"), me["school"])) or ""
    return [p for p in found.values() if p["role"] != "alumni" or p.get("school")]


def school_line(text: str, school: str) -> str:
    """'State University, BS Computer Science' from an education section."""
    lines = list(dict.fromkeys(line.strip() for line in text.splitlines() if line.strip()))
    at = next((i for i, line in enumerate(lines) if _school(school).search(line) and len(line) < 90), None)
    return "" if at is None else ", ".join(lines[at:at + 2])[:120]


def _school(school: str):
    return re.compile(rf"\b({re.escape(school)}|{re.escape(master()['school_short'])})\b", re.I)


def draft(me: dict, job: dict, person: dict) -> str:
    """The plain note, from your own facts only: for when Muse is out of reach or wrote something untrue."""
    first = person["name"].split()[0]
    title = re.sub(r"\s*[(\[].*|\s*[—–]\s.*| - .*", "", job["title"]).strip()[:60]
    for_job = f"I applied for {title}" if job.get("state") == "applied" else f"I'm applying for {title}"
    hello = f"Hi {first}, " + (f"I'm also from {me['school_short']} and " if person.get("school") else "") + f"{for_job} at {job['company']}."
    ask = {"alumni": "Could I ask you one quick question about working there?", "hiring manager": "I'd love to hear what matters most in this role."}.get(
        person["role"], "Is there anything else I can share?")
    for proof in sorted(best_proof(me, job)[:3], key=len):
        note = f"{hello} I'm a {me['headline']} and built {proof}. {ask}"
        if len(note) <= NOTE_CHARS:
            return note
    return f"{hello} I'm a {me['headline']}. {ask}"


def check_note(note: str, me: dict, job: dict, person: dict) -> str:
    """What is wrong with a note someone else wrote, or ''."""
    if not 40 <= len(note) <= NOTE_CHARS:
        return f"it has {len(note)} letters"
    if re.search(r"[—–]| - |--", note):
        return "it has a dash"
    if not note.startswith(f"Hi {person['name'].split()[0]},"):
        return "it does not greet them by name"
    if job["company"].split()[0].lower() not in note.lower():
        return "it does not name the company"
    if re.search(r"https?://|www\.|[\[\]{}]", note):
        return "it has a link or a blank"
    if not person.get("school") and re.search(
            rf"\bfellow\b|\balum|same (school|university|college)|{re.escape(me.get('school_nickname') or 'our school')}|\b(also|too)\b[^.]*\b({re.escape(me['school'])}|{re.escape(me['school_short'])})\b", note, re.I):
        return "it claims a shared school without proof"
    if job.get("state") != "applied" and re.search(r"\bI('ve| have)?( just| recently)? applied\b", note, re.I):
        return "it says you applied"
    known = (json.dumps(me, ensure_ascii=False) + job["title"] + job["company"]).lower()
    for word in re.findall(r"\d[\d,.]*\d|\d", note) + [m[0] for m in OTHER_LANGUAGE.finditer(note)]:
        if word.lower().rstrip(".,") not in known:
            return f"'{word}' is not in your facts"
    if m := re.search(r"years of experience|\d+ years|\bsenior engineer|i (managed|led)", note, re.I):
        return f"'{m[0]}' is not in your facts"
    return out_of_date(note, me)
