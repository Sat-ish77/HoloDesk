"""
Apply to an ElevateU job from the phone.

    /jobs        your ranked jobs        /apply_2     prepare it and show me the filled form
    /jobs <role> search for a role
    /submit_N    send exactly that       /skip_N      don't
    /tabs        every open application, whose it is and what is still empty

One application is worked on at a time: one company, one title, one address
(self.now). Everything said about it is read from there. Works on ElevateU's own pages in HoloDesk's Chrome and reads the data those
pages load, so no login token is ever handled here. Saved facts fill the form
without a model, and what they don't answer is asked. The one Submit click
is in submit(), behind a /submit_N that belongs to one exact set of values:
if the form changed since the picture, a new picture is sent instead.
"""

from __future__ import annotations

import itertools
import json
import logging
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus

from brain.budget import meter
from jobs import kit
from jobs.answers import CONSENT, Answers, ask_text, choose, kind, plain, questions
from jobs.store import Store, job_key
from service.tasks import Tasks, Transient

logger = logging.getLogger(__name__)

BASE = "https://www.elevateuapp.org"
OUT = Path(__file__).resolve().parent.parent / "data" / "applications"
PREVIEW_VALID_SEC = 1800
RESUME = "resume.pdf"
_numbers = itertools.count(int(time.time()) % 90000 + 10000)      # as in code_bridge: an old tap must not match

_SUBMIT = re.compile(r"^\s*(submit|submit (my |your )?application|send application|apply|apply now)\s*$", re.I)
_CONFIRMED = re.compile(r"thank(s| you) for (applying|your (application|interest))|"
                        r"application (has been |was |is )?(successfully )?(submitted|received)|"
                        r"(we have|we've) received your application", re.I)
_NEVER = re.compile(r"social security|\bssn\b|passport|bank|card number|routing|password|driver'?s licen", re.I)

# Every fillable field, with its label and choices. Radios count as one field per group.
_SCAN = r"""() => {
  const text = e => (e ? e.innerText || e.textContent || '' : '').replace(/\s+/g, ' ').trim();
  const title = e => {                           // Lever and Ashby keep the question outside the input's own label
    const box = e.closest('.application-question');
    if (box) return box.querySelector('.application-label');
    for (let up = e.parentElement; up && up.tagName !== 'FORM'; up = up.parentElement) {
      const found = up.querySelectorAll('.ashby-application-form-question-title');
      if (found.length) return found.length === 1 ? found[0] : null;
    }
    return null;
  };
  const asks = e => text(title(e));
  const must = e => /(^|[\s_])required/.test((title(e) || {}).className || '');       // Ashby shows its star with a style only
  const label = e => {
    const by = (e.getAttribute('aria-labelledby') || '').split(' ').map(i => text(document.getElementById(i))).join(' ').trim();
    const own = e.labels && e.labels[0] && e.labels[0].cloneNode(true);       // a label around a select holds its options too
    if (own) own.querySelectorAll('select, textarea, script, style').forEach(x => x.remove());
    return (text(own) || by || e.getAttribute('aria-label') || e.placeholder || e.name || '').slice(0, 300);
  };
  const out = [], groups = {};
  let n = 0;
  for (const e of document.querySelectorAll('input, select, textarea')) {
    const type = e.tagName === 'INPUT' ? (e.type || 'text') : e.tagName.toLowerCase();
    if (['hidden', 'submit', 'button', 'image', 'reset', 'password', 'search'].includes(type) || e.disabled) continue;
    if (!['file', 'radio', 'checkbox'].includes(type) && !e.getClientRects().length) continue;
    if (e.getAttribute('aria-hidden') === 'true' && type !== 'file') continue;
    const id = String(++n);
    e.setAttribute('data-hd', id);
    if (type === 'radio' || type === 'checkbox' && (asks(e) || e.name && document.getElementsByName(e.name).length > 1)) {
      const box = e.closest('fieldset, [role=radiogroup], [role=group]');
      const q = asks(e) || text(box && (box.querySelector('legend') || document.getElementById(box.getAttribute('aria-labelledby')))) || e.name;
      let g = groups[e.name];
      if (!g) {
        g = groups[e.name] = {id, type: type === 'radio' ? type : 'checkboxes', label: q.slice(0, 300), options: [], ids: [], value: '', required: must(e) || /[*\u2731]\s*$/.test(q)};
        out.push(g);
      }
      g.options.push(label(e)); g.ids.push(id);
      if (e.checked) g.value = g.value ? `${g.value}; ${label(e)}` : label(e);
      g.required = g.required || e.required;
      continue;
    }
    const combo = e.getAttribute('role') === 'combobox';
    // Greenhouse labels the resume and the cover letter both "Attach"; only the id tells them apart.
    const name = type === 'file' ? `${label(e)} ${e.id} ${e.name}`.trim() : asks(e).slice(0, 300) || label(e);
    out.push({id, type: combo ? 'combobox' : type, label: name,
      required: e.required || e.getAttribute('aria-required') === 'true' || must(e) || /[*\u2731]\s*$/.test(name),
      options: type === 'select' ? [...e.options].filter(o => o.value).map(text).filter(Boolean) : [],
      value: type === 'checkbox' ? (e.checked ? 'yes' : '') : type === 'file' ? (e.files[0] ? e.files[0].name : '')
        : type === 'select' ? (e.value ? text(e.selectedOptions[0]) : '')
        : combo ? (e.value || [...(e.closest('[class*=control]') || e).querySelectorAll('[class*=single-value], [class*=multi-value__label]')].map(text).join(', ')) : e.value});
  }
  return out;
}"""

_SAVE_ANSWERS = r"""(() => { const real = window.fetch; window.fetch = async (...a) => {
  const answer = await real(...a), url = String(a[0] && a[0].url || a[0]), o = a[1] || {};
  if (/\/ats\/answers$/.test(url) && (o.method || 'GET') === 'GET' && !window.hdSaved) {
    window.hdSaved = 'busy';
    real(url, {...o, method: 'POST', body: JSON.stringify({answers: ANSWERS})}).then(r => r.json()).then(
      r => window.hdSaved = r, e => window.hdSaved = {error: String(e)});
  }
  return answer; }; })()"""


SIGNED_OUT = ("ElevateU is signed out in HoloDesk's Chrome. Please sign in there once yourself, then try again. "
              "I opened no form and used no old tab and no old papers.")


class ApplyError(Exception):
    transient = False
    """Something to tell the user, in plain words."""


# ---------------------------------------------------------------- ElevateU pages
def load(page, path: str, api: str, seconds: int = 30) -> dict:
    """Open an ElevateU page and return the JSON it loads from `api`."""
    box: list = []

    def keep(response):
        if api in response.url and response.request.method == "GET" and response.ok:
            box.append(response)
    page.on("response", keep)
    try:
        page.goto(BASE + path, wait_until="commit", timeout=30000)
        for _ in range(seconds * 2):
            if box:
                try:
                    return box[-1].json()
                except Exception:           # it belonged to the page we just left: wait for the new one
                    box.clear()
            if "/login" in page.url:
                raise ApplyError(SIGNED_OUT)
            page.wait_for_timeout(500)
    finally:
        page.remove_listener("response", keep)
    raise ApplyError("ElevateU did not answer in time. Try again in a minute.")


def click_named(page, name: str) -> bool:
    button = page.get_by_role("button", name=name)
    if not button.count():
        return False
    button.first.click(timeout=10000)
    return True


def mark_applied(page, job_id: str) -> bool:
    """Tracker: True only when ElevateU itself then shows the job as applied."""
    load(page, f"/job/{job_id}", "/workspace")
    page.wait_for_timeout(1000)
    if click_named(page, "Mark applied"):
        page.wait_for_timeout(3000)
    return applied(load(page, f"/job/{job_id}", "/workspace").get("application") or {})


def applied(draft: dict) -> bool:
    return bool(draft.get("applied_at")) or draft.get("status") == "submitted"


# ---------------------------------------------------------------- the employer's form
def form_frame(page):
    """The frame that holds the form: many employers embed it."""
    best, most = page.main_frame, 0
    for frame in page.frames:
        try:
            count = len(frame.evaluate(_SCAN))
        except Exception:
            continue
        if count > most:
            best, most = frame, count
    return best


def scan(frame) -> list[dict]:
    return [f for f in frame.evaluate(_SCAN) if not _NEVER.search(f["label"])]


def fill_one(frame, field: dict, value: str) -> None:
    at = frame.locator(f"[data-hd='{field['id']}']")
    if field["type"] == "select":
        at.select_option(label=value, timeout=5000)
    elif field["type"] == "radio":
        wanted = field["ids"][[o.lower() for o in field["options"]].index(value.lower())]
        frame.locator(f"[data-hd='{wanted}']").check(timeout=5000, force=True)
    elif field["type"] == "checkboxes":
        for option in value.split("; "):
            frame.locator(f"[data-hd='{field['ids'][field['options'].index(option)]}']").check(timeout=5000, force=True)
    elif field["type"] == "checkbox":
        if value.lower() in ("yes", "true"):
            at.check(timeout=5000, force=True)
    elif field["type"] == "combobox":
        at.click(timeout=5000)
        at.fill(value, timeout=5000)
        frame.page.wait_for_timeout(1200)
        options = frame.get_by_role("option")
        texts = [" ".join(t.split()).lower() for t in options.all_inner_texts()]
        # Never "contains": the saved "Asian" was answered as "East Asian".
        same = [i for i, t in enumerate(texts) if t == value.lower()]
        starts = [i for i, t in enumerate(texts) if t.startswith(value.lower())]
        if not same and (len(starts) == 1 or re.search(r"location|city|country", field["label"], re.I)):
            same = starts
        if same:
            options.nth(same[0]).click(timeout=5000)
        else:                                   # a typed word that is not a choice is not an answer
            at.fill("", timeout=5000)
            frame.page.keyboard.press("Escape")
    else:
        at.fill(value, timeout=5000)
        found = frame.locator(".dropdown-results > *")      # Lever's location box only counts a picked place
        if at.evaluate("e => !!e.closest('.application-question')?.querySelector('.dropdown-container')"):
            for turn in range(24):                  # it sometimes ignores the first try, and text that appears all at once
                if turn % 8 == 0:
                    at.fill("", timeout=5000)
                    at.press_sequentially(value, delay=40)
                frame.page.wait_for_timeout(500)
                if texts := [" ".join(t.split()).lower() for t in found.all_inner_texts()]:
                    break
            same = [i for i, t in enumerate(texts) if t.startswith(value.lower())]
            if same:
                found.nth(same[0]).click(timeout=5000)
            else:
                at.fill("", timeout=5000)


def attached(frame) -> bool:
    """The form shows our resume: in the file box, or by name once it is uploaded."""
    return bool(frame.evaluate("""name => [...document.querySelectorAll('input[type=file]')].some(e => e.files[0] && e.files[0].name === name)
        || document.body.innerText.includes(name)""", RESUME))


_FORM_SITE = re.compile(r"^https://[\w.-]*(greenhouse\.io|lever\.co|ashbyhq\.com)/", re.I)


def open_tabs() -> list[dict]:
    """Asked of Chrome itself, which also answers for tabs that are asleep."""
    import requests
    from browser.playwright_controller import _debug_port
    return [t for t in requests.get(f"http://127.0.0.1:{_debug_port()}/json/list", timeout=5).json() if t.get("type") == "page"]


def close_tab(tab: str) -> None:
    import requests
    from browser.playwright_controller import _debug_port
    requests.get(f"http://127.0.0.1:{_debug_port()}/json/close/{tab}", timeout=5)


def wake_tab(tab: str) -> None:
    """Chrome puts tabs to sleep to save memory; in front they wake up."""
    import requests
    from browser.playwright_controller import _debug_port
    requests.get(f"http://127.0.0.1:{_debug_port()}/json/activate/{tab}", timeout=5)
    time.sleep(1.5)


def posting_id(url: str) -> str:
    """The part of an application's address that belongs to one posting only, or ''."""
    m = re.search(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}|\d{6,}", url or "", re.I)
    return m[0].lower() if m else ""


def read_tab(tab: dict) -> list[dict] | None:
    """What this tab's form holds, asked of the tab alone, so one that is asleep can't hold up the rest. None: no answer."""
    import websocket
    ask = f"JSON.stringify([({_SCAN})(), document.body.innerText.includes({json.dumps(RESUME)})])"
    try:
        ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=6, suppress_origin=True)
        try:
            ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": ask, "returnByValue": True}}))
            fields, resume = json.loads(json.loads(ws.recv())["result"]["result"]["value"])
        finally:
            ws.close()
    except Exception as e:
        logger.info("a tab did not answer: %s", type(e).__name__)
        return None
    resume = resume or any(f["value"] == RESUME for f in fields)
    return [{"label": "Resume file", "value": RESUME if resume else "", "required": True}] + [
        f for f in fields if f["type"] != "file" and not _NEVER.search(f["label"])]


def whose(tab: dict, jobs: list[dict]) -> tuple[str, str]:
    """(company, title) of an application tab: from the job record with the same posting, else from the page itself."""
    url, said = tab["url"], " ".join((tab.get("title") or "").split())
    if (number := posting_id(url)) and (job := next((j for j in jobs if posting_id(j.get("apply_url")) == number), None)):
        return job["company"], job["title"]
    if m := re.match(r"Job Application for (.+) at (.+)$", said):
        return m[2], m[1]
    if "lever.co/" in url and " - " in said:            # "Company - Title"
        return tuple(said.split(" - ", 1))
    m = re.search(r"[?&]for=([\w-]+)", url) or re.search(r"(?:greenhouse\.io|lever\.co|ashbyhq\.com)/(?!embed)([\w.-]+)", url)
    return (m[1].replace("-", " ").title() if m else "company not named on the page"), said or "title not given"


# What an employer may ask that only you can answer for. Always shown, also when the form does not ask it.
LEGAL = (("Work permission", r"authori[sz]|eligible to work|right to work|legally|^(?!.*sponsor).*(\bvisa\b|immigration)"), ("Sponsorship", r"sponsor"), ("Citizenship", r"citizen"),
         ("Clearance", r"clearance|export control|\bitar\b"), ("Veteran", r"veteran|armed forces|military"), ("Disability", r"disab"))


def legal_lines(fields: list[dict]) -> list[str]:
    out, shown = [], set()
    for name, asks in LEGAL:
        rows = [f for f in fields if re.search(asks, f["label"], re.I)]
        shown |= {id(f) for f in rows}
        out += [f"🔒 {name}: {f['value'][:200] or ('LEFT EMPTY' if f['required'] else 'left empty, optional')}  (asked: {f['label'][:120]})" for f in rows] or [f"🔒 {name}: this form does not ask"]
    return out + [f"🔒 {f['label'][:120]}: {f['value'][:200]}" for f in fields if id(f) not in shown and f["value"] and kind(f["label"])]


def filled_form(frame) -> list[dict]:
    """What would be sent. The resume is its own line, so a failed upload blocks the submit."""
    return [{"label": "Resume file", "value": RESUME if attached(frame) else "", "required": True}] + [
        f for f in scan(frame) if f["value"] != RESUME]


def fill(frame, fields: list[dict], answers: dict, resume: Path, letter: Path, stopped=lambda: False) -> None:
    for field in fields:
        if stopped():
            raise ApplyError("Stopped. Nothing was sent; the form is still open on the laptop.")
        try:
            if field["type"] == "file" and not field["label"] and any(re.search(r"resume|\bcv\b", f["label"], re.I) for f in fields if f["type"] == "file"):
                continue                        # Ashby's "autofill from resume" box: it would write over the answers
            if field["type"] == "file":
                if re.search(r"cover", field["label"], re.I) and not letter.is_file():
                    continue
                if re.search(r"cover", field["label"], re.I):
                    frame.locator(f"[data-hd='{field['id']}']").set_input_files(str(letter))
                    frame.page.wait_for_timeout(1500)
                elif not re.search(r"transcript|portfolio|photo|writing sample", field["label"], re.I):
                    frame.locator(f"[data-hd='{field['id']}']").set_input_files(str(resume))
                    for _ in range(30):                 # the employer's site uploads it first
                        frame.page.wait_for_timeout(500)
                        if attached(frame):
                            break
            elif not field["value"] and str(answers.get(field["id"]) or "").strip():
                fill_one(frame, field, str(answers[field["id"]]).strip())
        except Exception as e:                  # shown as empty in the preview
            logger.info("could not fill %r: %s", field["label"][:60], type(e).__name__)


def choices(frame, field: dict) -> list[str]:
    """What a dropdown offers: it only says so while it is open."""
    try:
        frame.locator(f"[data-hd='{field['id']}']").click(timeout=3000)
        frame.page.wait_for_timeout(700)
        found = [" ".join(t.split()) for t in frame.get_by_role("option").all_inner_texts()]
        frame.page.keyboard.press("Escape")
        return [t for t in found if t][:15]
    except Exception:
        return []


def values(fields: list[dict]) -> list:
    return [(f["label"], f["value"]) for f in fields]


def missing(fields: list[dict]) -> list[str]:
    return [f["label"][:80] for f in fields if f["required"] and not f["value"]]


def submit(page, frame) -> bool:
    """The one Submit click. True only when the employer's page confirms it."""
    buttons = [b for b in frame.locator("button, input[type=submit], [role=button]").all()
               if b.is_visible() and _SUBMIT.match(b.inner_text() or b.get_attribute("value") or "")]
    if len(buttons) != 1:
        raise ApplyError(f"I found {len(buttons)} submit buttons on this form, so I pressed nothing. "
                         "It may have several pages; please finish it on the laptop.")

    def confirmed() -> bool:
        for f in page.frames:
            try:
                if _CONFIRMED.search(f.evaluate("document.body ? document.body.innerText : ''")):
                    return True
            except Exception:
                pass
        return False
    if confirmed():
        raise ApplyError("This page already talks about a received application, so I could not tell if mine went "
                         "through. I pressed nothing; please finish it on the laptop.")
    buttons[0].click(timeout=10000)
    for _ in range(40):
        page.wait_for_timeout(500)
        if confirmed():
            return True
    return False


# ---------------------------------------------------------------- the phone side
class JobApply:
    WORDS = {"jobs", "apply", "submit", "skip", "reopen", "tabs"}

    def __init__(self, engine, send, photo, on_page=None, store: Store | None = None, tasks: Tasks | None = None, file=lambda *_: None):
        self.engine, self._send, self._photo, self._with_page, self._file = engine, send, photo, on_page, file
        self.store, self.tasks = store or Store(":memory:"), tasks or Tasks()
        self.bank = Answers(self.store)
        self.mind = getattr(engine, "mind", None) or engine.backend     # Muse, set by bootstrap: it decides and writes, and has no way to click
        self.run = None                 # the queue's Run while a command is worked on
        self.rest = ""                  # what followed the command
        self.receipt: dict = {}         # goes on the task's receipt
        self.report_lines: list = []    # functions that add a line to the daily report
        self.jobs: list[dict] = []
        self.ready: dict | None = None
        self.now: dict | None = None    # the one application being worked on: key, company, title, url, tab
        self._form = None               # the tab with the filled form; used on the browser thread only

    @classmethod
    def handles(cls, command: str) -> bool:
        word, _, number = command[1:].partition("_")
        return word in cls.WORDS and (not number or re.fullmatch(r"\d+(_\d+)?", number) is not None)

    def handle(self, chat_id: int, text: str, run=None) -> str | None:
        command, _, rest = text.partition(" ")
        word, _, number = command.lstrip("/").partition("_")
        self.run, self.rest = run, rest.strip()
        try:
            if word != "skip" and self.engine.policy.halted:
                raise ApplyError("Halted. /resume first.")
            return getattr(self, f"_{word}")(chat_id, number or self.rest)
        except kit.KitError as e:
            self.receipt["result"] = f"blocked: {e}"
            self._send(chat_id, str(e))
        except ApplyError as e:
            self.receipt["result"] = f"blocked: {str(e)[:200]}"
            if e.transient and word not in ("submit", "skip", "write", "muse"):      # nothing was sent yet: the queue tries again
                raise Transient(str(e)) from e
            self._send(chat_id, str(e))

    def _on_page(self, fn, seconds: int = 60):
        """fn(page) on the browser thread; ApplyError comes back as itself."""
        def job(page):
            try:
                return {"success": True, "value": fn(page)}
            except ApplyError as e:
                return {"success": False, "response": str(e), "final": True}
        if self._with_page:
            got = self._with_page(job)
        else:
            from browser import playwright_controller as pw
            # The form's tab must survive until the user answers.
            pw.keep_until = time.time() + PREVIEW_VALID_SEC if self._form is not None else 0.0
            got = pw.with_page(job, call_timeout=seconds)
        if not got.get("success"):
            error = ApplyError(str(got.get("response") or "The browser did not answer.")[:400])
            error.transient = not got.get("final")
            raise error
        return got["value"]

    def _in_tab(self, fn, seconds: int = 60):
        """The same in a tab of its own, closed afterwards: your tab stays where it was."""
        def job(page):
            tab = page.context.new_page()
            try:
                return fn(tab)
            finally:
                tab.close()
        return self._on_page(job, seconds)

    def _jobs(self, chat_id: int, role: str) -> None:
        if role:
            # The page also runs a search of its own from the profile, so the role must be in the answer's address.
            asked = "role=" + quote_plus(role)
            found = self._in_tab(lambda p: load(p, "/job?" + asked, f"/jobs/search?{asked}&", 80), 120)["jobs"]
        else:
            found = self._in_tab(lambda p: load(p, "/job", "/jobs/feed"))["jobs"]
        # Stable sort: ElevateU's ranking holds within each half.
        self.jobs = sorted(found, key=lambda j: j.get("autofill") == "blocked")[:8]
        if not self.jobs:
            raise ApplyError("ElevateU found no jobs for that. Try /jobs data analyst")
        self._send(chat_id, (f"Top jobs for {role}" if role else "Your top jobs") + "\n\n" + "\n\n".join(
            f"{n}. {j.get('title')} at {j.get('company')}\n{j.get('location') or 'location not given'} · "
            f"match {float(j.get('overall_score') or 0):.0f}"
            + (" · apply by hand" if j.get("autofill") == "blocked" else "") + f"\n/apply_{n}"
            for n, j in enumerate(self.jobs, 1)) + ("" if role else "\n\nSearch: /jobs data analyst"))

    def _apply(self, chat_id: int, number: str) -> None:
        if not number.isdigit() or not 1 <= int(number) <= len(self.jobs):
            raise ApplyError("Send /jobs first, then tap one of the /apply links.")
        picked = self.jobs[int(number) - 1]
        self._send(chat_id, f"Preparing {picked.get('title')} at {picked.get('company')}. This takes about a minute.")
        self._fill_form(chat_id, picked)

    def _papers_ok(self, chat_id: int, job: dict) -> bool:
        """Old papers never reach a form: the only way on is to prepare them again."""
        if not (why := kit.stale(job.get("kit"))):
            return True
        n = job.get("n") or self.store.save(job, "carded")
        self.receipt["result"] = "blocked: the papers are out of date"
        self._send(chat_id, f"⚠ {job['title']} at {job['company']}: I can't apply with these papers, {why.rstrip('.')}. Prepare again first. No form was opened.",
                   buttons=[("Prepare again", f"/prepare_{n}")])
        return False

    def _fill_form(self, chat_id: int, picked: dict) -> None:
        job_id = str(picked["id"])
        self.ready = None
        if job_key((self.store.note("asked") or {}).get("job") or {}) != job_key(picked):
            self.store.note("asked", {})        # another form's questions: "1 yes" must not answer them now
        if "kit" in picked and not self._papers_ok(chat_id, picked):
            return
        # ElevateU first: signed out means nothing else is touched.
        work = self._in_tab(lambda p: load(p, f"/job/{job_id}", "/workspace"))
        there = {"title": work["job"].get("title") or picked["title"], "company": work["job"].get("company") or picked["company"]}
        if job_key(there) != job_key(picked):
            raise ApplyError(f"You asked for {picked['title']} at {picked['company']}, but ElevateU's page says {there['title']} at {there['company']}. I opened no form.")
        job = {**picked, "id": job_id, "apply_url": work["job"].get("apply_url"),
               "description": (work["job"].get("description") or picked.get("description") or "")[:7000]}
        old = self.store.find(job)
        if applied(work.get("application") or {}) or old and old["state"] == "applied":
            raise ApplyError(f"You already applied to {job['title']} at {job['company']}.")
        if (job.get("kit") or {}).get("source"):        # its papers are only as fresh as ElevateU says today
            row = next((r for r in self._in_tab(lambda p: load(p, "/job/today", "/daily-queue", 100), 130)["jobs"] if str(r["id"]) == job_id), {})
            if row.get("next") != "fill":
                job["kit"] = {"stale": (row.get("draft") or {}).get("stale") or "ElevateU no longer lists them as ready"}
                self.store.save(job, "carded")
                self._papers_ok(chat_id, job)
                return
        if not job["apply_url"]:
            raise ApplyError(f"ElevateU has no application link for {job['title']} at {job['company']}.")

        def open_form(page):
            # The same application again uses its own tab. Any other form stays open until you close it with /tabs.
            if not (self.now and self.now["key"] == job_key(job) and self._form is not None and not self._form.is_closed()):
                self._form = page.context.new_page()
            target = page.context.new_cdp_session(self._form).send("Target.getTargetInfo")["targetInfo"]["targetId"]
            self.now = {"key": job_key(job), "company": job["company"], "title": job["title"], "url": job["apply_url"], "tab": target}
            # "commit", then wait for the fields: "domcontentloaded" hung 45 s on a Greenhouse page that was ready in 3.
            self._form.goto(job["apply_url"], wait_until="commit", timeout=30000)
            found, before = [], -1
            for _ in range(30):
                self._form.wait_for_timeout(750)
                found = scan(form_frame(self._form))
                if len(found) == before and any(f["type"] == "file" for f in found):
                    break
                before = len(found)
            number = posting_id(job["apply_url"])
            if number and not any(number in f.url.lower() for f in self._form.frames):
                raise ApplyError(f"The link for {job['title']} at {job['company']} led to another page, so I filled nothing: {self._form.url[:200]}")
            return found
        fields = self._on_page(open_form, 110)
        if not any(f["type"] == "file" for f in fields) or len(fields) < 3:
            raise ApplyError(f"The link for {job['title']} at {job['company']} has no application form I can fill: it may be a job board page or want an account "
                             "first. I left it open on the laptop:\n" + job["apply_url"])

        papers = job.get("kit") or kit.build(self.mind, job)
        job["kit"] = papers

        def facts_of(page):
            saved = load(page, "/job/application-profile", "/ats/profile").get("profile") or {}
            try:
                self.bank.learn_from_elevateu(load(page, "/job/application-profile", "/ats/answers").get("answers"))
            except ApplyError:
                logger.info("ElevateU's saved answers did not load")
            # True and False would match no "Yes" or "No" on a form.
            return {k: ("Yes" if v else "No") if isinstance(v, bool) else v for k, v in saved.items()
                    if v not in (None, "", [], {}) and not k.endswith(("_id", "_at"))}
        me = kit.master()
        facts = {"school": me["school"], "graduation": me["graduates"], "available_from": me["opt_start"], "education": me["education"], "today": f"{date.today():%m/%d/%Y}",
                 **self._profile(facts_of), "cover_letter": papers["letter_text"]}
        facts.setdefault("full_name", " ".join(filter(None, (facts.get("legal_first_name"), facts.get("legal_last_name")))) or me["name"])
        # With the state: "Boston" alone is also a town in England.
        facts.setdefault("location", next((c for c in me.get("contact", ()) if facts.get("city") and c.startswith(facts["city"] + ",")),
                                          ", ".join(filter(None, (facts.get("city"), facts.get("state"))))))
        known = choose(self.mind, self.bank, fields, facts, job)
        if not self.tasks.go_on() or self.engine.policy.halted:
            raise ApplyError("Stopped. Nothing was sent; the form is still open on the laptop.")

        def fill_in(page):
            frame = form_frame(self._form)
            fill(frame, fields, known, Path(papers["resume"]), Path(papers["letter"]), self.tasks.stopping.is_set)
            # Some fields only appear after an answer, and an uploaded resume can clear others.
            late = scan(frame)
            fill(frame, [f for f in late if f["type"] != "file"], {
                f["id"]: v for f in late if not f["value"] and (v := self.bank.recall(f, job["company"]) or plain(f, facts, job))},
                Path(papers["resume"]), Path(papers["letter"]))
            left = [f for f in scan(frame) if f["required"] and not f["value"] and f["type"] != "file"]
            for f in left:
                if f["type"] == "combobox" and not f.get("options"):
                    f["options"] = choices(frame, f)
            return left
        asked = questions(self._on_page(fill_in, 180))
        self._preview(chat_id, job, asked)
        if asked:
            self.store.note("asked", {"job": job, "questions": asked})
            self.receipt.update(approval=f"{len(asked)} new question(s) asked")
            self._send(chat_id, ask_text(job, asked))

    def _profile(self, read) -> dict:
        """Your ElevateU profile, read at most twice a day: it took longer than filling the form."""
        kept = self.store.note("profile") or {}
        if time.time() - kept.get("at", 0) > 12 * 3600:
            kept = {"at": time.time(), "facts": self._in_tab(read, 120)}
            self.store.note("profile", kept)
        return kept["facts"]

    def _save_to_elevateu(self, answers: list[dict]) -> bool:
        """Into the user's ElevateU profile, through its own page: the page's
        request is repeated with the answers, so the login never leaves it."""
        answers = [{**a, "options": list(a["options"])[:80]} for a in answers if not CONSENT.search(a["label"])]
        if not answers:
            return True

        def save(page):
            tab = page.context.new_page()
            try:
                tab.add_init_script(_SAVE_ANSWERS.replace("ANSWERS", json.dumps(answers)))
                tab.goto(BASE + "/job/application-profile", wait_until="commit", timeout=30000)
                for _ in range(40):
                    tab.wait_for_timeout(500)
                    got = tab.evaluate("window.hdSaved")
                    if isinstance(got, dict):
                        return "saved" in got
                return False
            finally:
                tab.close()
        try:
            return self._on_page(save, 60)
        except ApplyError:
            return False

    def _preview(self, chat_id: int, job: dict, asked=()) -> None:
        number = str(next(_numbers))
        OUT.mkdir(parents=True, exist_ok=True)
        picture = OUT / f"preview_{number}.png"

        def look(_):
            found = filled_form(form_frame(self._form))
            self._form.screenshot(path=str(picture), full_page=True)
            return found
        fields = self._on_page(look, 60)
        _fit_for_telegram(picture)
        # With questions open there is nothing to submit yet.
        self.ready = None if asked else {"number": number, "job": job, "values": values(fields), "at": time.time()}
        lacking = missing(fields)
        # Names of the fields only: the answers stay on the form.
        self.receipt.update(result="waiting for you", approval="nothing sent; waits for your Submit tap", proof=[str(picture)],
                            filled={f["label"][:60]: "filled" for f in fields if f["value"]})
        self._photo(chat_id, str(picture), f"{job['title']} at {job['company']}")
        papers = job["kit"]
        self._send(chat_id, "\n".join([
            f"📝 {job['title']}", f"Company: {job['company']}", f"Form: {job['apply_url']}",
            f"Files: resume.pdf ({'from ElevateU' if papers.get('source') else 'layout %s' % papers['template']})" + (", cover_letter.pdf" if papers.get("letter") else ", no letter"),
            f"AI cost: {meter().line(meter().task) or 'free, $0'}", "Nothing has been sent yet. Submit was not pressed.", "",
            "Check these first, only you can answer for them:", *legal_lines(fields), "",
            f"Filled ({sum(bool(f['value']) for f in fields)} of {len(fields)}):",
            *(f"• {f['label'][:60]}: {f['value'][:600]}" for f in fields if f["value"] and not kind(f["label"])), "",
            *(["❗ Required but empty:", *(f"• {m}" for m in lacking)] if lacking else ["No required field is empty."]),
            *(["Fill these on the laptop, then tap Submit: I'll show you the form again first."] if lacking and not asked else [])]),
            buttons=[] if asked else [("Submit", f"/submit_{number}"), ("Skip", f"/skip_{number}")])

    def _current(self, number: str) -> dict:
        if not self.ready or self.ready["number"] != number:
            raise ApplyError("That preview is no longer open.")
        return self.ready

    def _skip(self, chat_id: int, number: str) -> None:
        job = self._current(number)["job"]
        self.ready = None
        self._close_form()
        self._send(chat_id, f"Skipped {job['title']} at {job['company']}. Nothing was sent.")

    def _tabs(self, chat_id: int, what: str) -> None:
        """Every application open in HoloDesk's Chrome, whose it is and what is still empty. Closed only on your tap, never submitted."""
        tabs = [t for t in open_tabs() if t["url"].startswith("http")]
        mine = (self.now or {}).get("tab")
        if what:
            shown = {i: url for i, url in self.store.note("old tabs") or []}       # only what you were shown, and only if it is still that page
            pick = list(shown)[int(what) - 1:int(what)] if what.isdigit() else [i for i, _ in self.store.note("old forms") or []]
            gone = [t for t in tabs if t["id"] in pick and t["url"] == shown[t["id"]] and (what.isdigit() or t["id"] != mine)]
            for tab in gone:
                close_tab(tab["id"])
            return self._send(chat_id, "Closed, and nothing was sent:\n" + "\n".join("• " + t["url"][:120] for t in gone) if gone
                              else "That tab is not there any more, or it shows another page now. I closed nothing. /tabs lists them again.")
        jobs = self.store.jobs("review", "carded", "filtered", "dropped", "applied")
        known = {posting_id(j.get("apply_url")) for j in jobs} - {""}
        forms = [t for t in tabs if t["id"] == mine or _FORM_SITE.search(t["url"]) or posting_id(t["url"]) in known and BASE not in t["url"]]
        others = [t for t in tabs if t not in forms and not re.match(re.escape(BASE) + r"|https://web\.telegram\.org", t["url"])]
        old = [t for t in forms if t["id"] != mine]
        self.store.note("old tabs", [[t["id"], t["url"]] for t in forms + others])
        self.store.note("old forms", [[t["id"], t["url"]] for t in old])
        out = [f"{len(forms)} application tab{'s' * (len(forms) != 1)} open. 🟢 active is the one I am filling, ⚪ inactive was left from before." if forms else "No applications are open."]
        with ThreadPoolExecutor(4) as pool:
            read = list(pool.map(read_tab, forms))
        for n, tab in enumerate(forms, 1):
            company, title = (self.now["company"], self.now["title"]) if tab["id"] == mine else whose(tab, jobs)
            fields = read[n - 1]
            if fields is None:
                wake_tab(tab["id"])
                fields = read_tab(tab)
            need = [f for f in fields or [] if f["required"]]
            empty = [f["label"].rstrip("*✱ ")[:45] for f in need if not f["value"]]
            out.append(f"{n}. {'🟢 active' if tab['id'] == mine else '⚪ inactive'}\nCompany: {company}\nTitle: {title}\n{tab['url'][:300]}\n" + (
                "The tab did not answer, so I can't say what is filled." if fields is None else
                f"Required: {len(need) - len(empty)} of {len(need)} filled" + (". Blank: " + "; ".join(empty[:10]) + (f" and {len(empty) - 10} more" if len(empty) > 10 else "") if empty else ""))
                + f"\n/tabs_{n} closes it")
        if others:
            out.append("Other pages:\n" + "\n".join(f"{n}. {(t['title'] or 'no title')[:60]}\n{t['url'][:120]}\n/tabs_{n} closes it" for n, t in enumerate(others, len(forms) + 1)))
        self._send(chat_id, "\n\n".join(out) + "\n\nClosing a tab loses what is typed in it.",
                   buttons=[(f"Close the {len(old)} inactive", "/tabs close")] if old else [])

    def _close_form(self) -> None:
        self._on_page(lambda p: self._form and not self._form.is_closed() and self._form.close())
        self._form = self.now = None

    def _submit(self, chat_id: int, number: str) -> None:
        ready = self._current(number)
        self.ready = None                       # one tap, one click: a second tap finds nothing
        job = ready["job"]

        def check(_):
            if self._form is None or self._form.is_closed():
                raise ApplyError("The form's tab was closed. Nothing was sent. Start again with /jobs.")
            return filled_form(form_frame(self._form))
        fields = self._on_page(check)
        if values(fields) != ready["values"] or time.time() - ready["at"] > PREVIEW_VALID_SEC:
            self._send(chat_id, "The form changed since that picture (or it is over 30 minutes old), so I sent nothing. "
                                "Here it is now:")
            return self._preview(chat_id, job)
        if lacking := missing(fields):
            self.ready = ready
            raise ApplyError(f"{job['title']} at {job['company']}: not sent. Still empty: " + "; ".join(lacking))
        picture = OUT / f"sent_{number}.png"

        key = "submit:" + job_key(job)
        if state := self.tasks.claim(key):
            raise ApplyError("You already applied to this one." if state == "done" else
                             "I pressed Submit on this job once and could not tell if it went through. Look for the company's email first. "
                             f"If it did not go through, /reopen_{self.store.save(job, 'carded')} lets me try again.")

        def press(_):
            done = submit(self._form, form_frame(self._form))
            self._form.screenshot(path=str(picture))
            return done
        try:
            done = self._on_page(press, 60)
        except ApplyError as e:
            if not e.transient:             # it stopped before pressing
                self.tasks.release(key)
            raise
        self.engine.policy.audit({"event": "submit_application", "source": "telegram", "tool": "submit_application",
                                  "arguments": {k: job.get(k) for k in ("id", "title", "company")}, "ok": done})
        self.receipt.update(result="done" if done else "blocked: the page did not confirm it", approval="you tapped Submit", proof=[str(picture)],
                            filled={label[:60]: "filled" for label, value in ready["values"] if value})
        self._photo(chat_id, str(picture), "After pressing Submit")
        if not done:
            raise ApplyError("I pressed Submit, but the page did not confirm it. Check the picture (a captcha or a missing "
                             "answer is likely). I have not marked it as applied.")
        self.tasks.settle(key)
        self.store.applied(job)
        self._close_form()
        tracked = self._in_tab(lambda p: mark_applied(p, job["id"]), 90)
        self._send(chat_id, f"✅ Submitted: {job['title']} at {job['company']}. " + (
            "The ElevateU tracker says Applied." if tracked else "But the ElevateU tracker did not update; mark it there.")
            + " I'll remind you to follow up in 7 days.")

    def _reopen(self, chat_id: int, number: str) -> None:
        job = self.store.job(int(number)) if number.isdigit() else None
        if not job or job["state"] == "applied":
            raise ApplyError("There is nothing to reopen there.")
        self.tasks.release("submit:" + job_key(job))
        self._send(chat_id, f"OK. /go_{number} fills the form again.")


def _fit_for_telegram(picture: Path) -> None:
    """Telegram refuses photos whose sides add up to more than 10,000 pixels."""
    from PIL import Image
    with Image.open(picture) as img:
        small = img.crop((0, 0, img.width, 9000 - img.width)) if img.width + img.height > 9000 else None
    if small:
        small.save(picture)
