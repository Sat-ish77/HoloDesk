"""
Which jobs are worth your time. Plain rules, no model: hard_no() drops a job
with a reason you can read, score() ranks what is left out of 100.
"""

from __future__ import annotations

import re
from datetime import date, datetime

TARGETS = ["applied ai engineer", "forward deployed engineer", "backend engineer", "ai engineer", "software engineer new grad"]
MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
_DATE = r"(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?,?\s+|(spring|summer|fall|winter)\s+)?(20[23]\d)"
SEASON = {"spring": 5, "summer": 8, "fall": 12, "winter": 12}

# skill -> (weight, how postings say it)
STACK = {
    "RAG": (9, r"\brag\b|retrieval.augmented"), "AI agents": (8, r"\bagents?\b|agentic|langgraph|langchain"),
    "LLM evaluation": (7, r"\bevals?\b|llm evaluation|evaluation framework"), "LLMs": (6, r"\bllms?\b|large language model|generative ai|gen ?ai|prompt"),
    "Python": (6, r"\bpython\b"), "FastAPI": (4, r"fastapi"), "REST APIs": (5, r"\bapis?\b|\brest(ful)?\b|microservice"),
    "vector search": (5, r"vector|pgvector|embedding|pinecone|chroma"), "SQL": (4, r"\bsql\b|postgres"),
    "cloud": (4, r"\bgcp\b|google cloud|\bazure\b|cloud run|vertex"), "Docker": (3, r"docker|container|kubernetes"),
    "JavaScript": (3, r"javascript|typescript|next\.?js|react"), "ETL": (3, r"\betl\b|data pipeline|databricks|spark"),
    "customer work": (5, r"forward.deployed|customer.facing|solutions? engineer|work (directly|closely) with (customers|clients)"),
}
OTHER_LANGUAGE = re.compile(r"\b(java|golang|go|c#|\.net|ruby|rails|scala|kotlin|swift|php|rust|elixir|cobol|salesforce|abap)\b(?!script)", re.I)


def _when(m, last: bool) -> date:
    month = MONTHS.get((m[0] or "")[:3].lower()) or SEASON.get((m[1] or "").lower()) or (12 if last else 1)
    return date(int(m[2]), month, 1)


def _graduates() -> date:
    from .kit import master        # kit imports this module
    return datetime.strptime(master()["graduates"], "%B %d, %Y").date().replace(day=1)


def _graduation(text: str) -> str:
    """A stated graduation window that your own graduation is outside of."""
    for near in re.finditer(r"[^.\n]{0,160}(?:graduat|class of|degree (?:by|between|in))[^.\n]{0,160}", text, re.I):
        said = near[0]
        found = re.findall(_DATE, said, re.I)
        if not found:
            continue
        first, last = _when(found[0], False), _when(found[-1], True)
        if len(found) == 1 and re.search(r"\b(by|before|no later than|prior to|on or before)\b", said, re.I):
            first = date(2000, 1, 1)
        elif len(found) == 1 and re.search(r"\b(after|or later|onwards?|no earlier than)\b", said, re.I):
            last = date(2100, 1, 1)
        if not first <= _graduates() <= last:
            return f"graduation window {' to '.join(' '.join(p for p in f if p) for f in dict.fromkeys(found))}"
    return ""


def hard_no(job: dict) -> str:
    """Why this job is out, or ''. Reads the title alone when there is no description yet."""
    title, text = job.get("title") or "", job.get("description") or ""
    both = f"{title}\n{text}"

    def has(pattern, where=both):
        return re.search(pattern, where, re.I)
    if has(r"\bph\.?d\b|doctora", title) or has(r"(ph\.?d|doctorate)[^.\n]{0,30}(required|is a must)|(pursuing|completed|hold|have) a (ph\.?d|doctora)", text):
        return "needs a PhD"
    if has(r"(master'?s|m\.?s\.?)( degree)?[^.\n]{0,25}required", text) and not has(r"bachelor|\bb\.?s\.?\b|undergraduate", text):
        return "needs a master's"
    if has(r"\b(intern|internship|co-?op|apprentice)\b", title) or has(r"\b(intern|contract|part|temp)", str(job.get("job_type") or "")):
        return "not full-time direct hire"
    if has(r"\b(contract|contractor|temporary|part.time|c2c|corp.to.corp|w2 only|contract.to.hire)\b", title) or has(
            r"corp.to.corp|\bc2c\b|w-?2 only|contract.to.hire|(this is a|\d+.month) (contract|temporary)|on behalf of our client|our client is (looking|seeking|hiring)", text):
        return "not full-time direct hire"
    if has(r"(must be|only|requires?)[^.\n]{0,30}(u\.?s\.?|united states) citizen|(u\.?s\.?|united states) citizen(ship|s)?[^.\n]{0,20}(required|only|is a must)|"
           r"(active|obtain|maintain|hold|requires?)[^.\n]{0,40}(security )?clearance|\bts/sci\b|green card holders? only", text):
        return "citizens or clearance only"
    if job.get("no_sponsorship_detected") or has(
            r"(not|unable to|cannot|can't|won't|without)[^.\n]{0,40}(provide|offer|sponsor|support|need(ing)?( for)?)[^.\n]{0,30}(sponsor|visa)|"
            r"(no|without)( \w+)? (visa )?sponsorship|sponsorship (is )?not (available|offered|provided)|not eligible for[^.\n]{0,20}sponsorship", text):
        return "says it does not sponsor"
    if has(r"cyber|security (engineer|analyst|operations|architect|researcher)|penetration|\bsoc\b|infosec|threat", title):
        return "cybersecurity"
    if has(r"\b(staff|principal|lead|manager|director|head of|vp|chief)\b", title) or has(
            r"(manage|lead|mentor and manage|build)[^.\n]{0,20}(a )?team of \d+|direct reports|people management", text):
        return "lead or people management"
    training = len(re.findall(r"fine.?tun|pre.?train|train(ing)? (and deploy(ing)? )?(large |deep |neural |foundation |ml |machine.learning )*(models?|networks?)|"
                              r"distributed training|\brlhf\b|model training", both, re.I))
    if has(r"research scientist|machine learning|\bml\b|deep learning", title) and training or training >= 3:
        return "trains models"
    if other := OTHER_LANGUAGE.search(title):
        return f"{other[1]} role"
    counts = {w: len(re.findall(rf"\b{w}\b(?!script)", text, re.I)) for w in ("java", "golang", r"c\+\+", "ruby", "scala", "kotlin")}
    top = max(counts, key=counts.get)
    if counts[top] >= 3 and counts[top] > len(re.findall(r"\bpython\b", text, re.I)):
        return f"mainly {top.replace(chr(92), '')}"
    if m := has(r"(fluent|fluency|native|proficien\w+)[^.\n]{0,20}\b(spanish|german|french|japanese|mandarin|chinese|korean|portuguese|dutch|italian|arabic|hebrew)\b"):
        return f"needs {m[2].title()}"
    return _graduation(both)


def years(text: str) -> int | None:
    """The fewest years of experience asked for."""
    found = [int(m) for m in re.findall(r"(\d{1,2})\s*(?:\+|-\s*\d+|to \d+)?\s*(?:or more )?years?[^.\n]{0,40}(?:experience|building|developing|working)", text, re.I)]
    return min(found) if found else None


def salary(job: dict) -> int | None:
    """The bottom of the stated yearly range."""
    text = " ".join(str(job.get(k) or "") for k in ("salary", "salary_min", "salary_range", "description"))
    found = [int(a.replace(",", "")) * (1000 if k else 1) for a, k in re.findall(r"\$\s?(\d{2,3}(?:,\d{3})|\d{2,3})\s?(k\b)?", text, re.I)]
    real = [f for f in found if 30_000 <= f <= 600_000]
    return min(real) if real else None


def matched(job: dict) -> list[str]:
    text = f"{job.get('title') or ''}\n{job.get('description') or ''}"
    return [s for s, (_, says) in STACK.items() if re.search(says, text, re.I)]


def score(job: dict, taste: int = 0) -> dict:
    """{'total', 'parts', 'stack', 'evidence', 'salary', 'years'}. taste: a small nudge from what you applied to or skipped."""
    text, title, place = job.get("description") or "", job.get("title") or "", (job.get("location") or "").lower()
    stack = matched(job)
    fit = min(40, round(sum(STACK[s][0] for s in stack) * 40 / 45))
    approvals = int(job.get("h1b_approvals_count") or 0)
    evidence = ("The posting offers sponsorship", 25) if job.get("explicitly_sponsors") else \
        (f"{approvals:,} past H-1B approvals", 21 if approvals >= 100 else 15) if approvals else \
        ("Has sponsored before", 13) if job.get("h1b_sponsor_history") else ("No sponsorship record found: ask them", 5)
    where = 10 if re.search(r"dallas|arlington|fort worth|plano|irving|frisco|denton|texas|, tx", place) else 9 if job.get("is_remote") or "remote" in place else 6
    pay = salary(job)
    money = 5 if pay is None else 10 if pay >= 100_000 else 8 if pay >= 80_000 else 3
    asked = years(text)
    new_grad = re.search(r"new grad|university grad|early career|entry.level|junior|associate|\bi\b", title, re.I)
    odds = 15 if new_grad or asked is not None and asked <= 1 else 9 if asked is None else {2: 11, 3: 6, 4: 3}.get(asked, 0)
    if re.search(r"\b(senior|sr\.?)\b", title, re.I):
        odds = min(odds, 2)
    parts = {"stack": fit, "sponsorship": evidence[1], "location": where, "salary": money, "odds": odds}
    return {"total": max(0, min(100, sum(parts.values()) + max(-5, min(5, taste)))), "parts": parts, "stack": stack,
            "evidence": evidence[0], "salary": pay, "years": asked}
