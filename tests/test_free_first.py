"""Nothing is paid without your tap, one application has one identity, and old papers, old tabs
or a signed-out ElevateU never end up in a form. Everything here is pretend: no model, no site."""
import base64
import json
import os
import time
from types import SimpleNamespace as NS

import pytest

from agents.orchestrator import OrchestratorAgent as Orchestrator
from brain import budget, instant
from brain.llm import OpenAICompatibleBackend
from helpers import make_engine
from jobs import answers, kit
from jobs.agent import JobAgent
from jobs.store import Store
from remote import job_apply as ja
from remote.telegram_bridge import TelegramBridge
from service import receipts
from test_job_apply import FORM, preview, rig  # noqa: F401
from test_jobs import ME, field
from test_remote import OWNER, FakeTelegram, drain, update


class Paid:
    """A paid provider that counts what reaches it."""
    def __init__(self):
        self.asked = []

    def post(self, url, headers=None, json=None, timeout=None):
        self.asked.append(json["model"])
        return NS(status_code=200, headers={}, json=lambda: {"choices": [{"message": {"content": "Here is your poem."}}], "usage": {"prompt_tokens": 1000, "completion_tokens": 10}})


@pytest.fixture
def phone():
    web, http = Paid(), FakeTelegram()
    engine, _, _ = make_engine([])
    engine.backend = OpenAICompatibleBackend("https://api.openai.com/v1", "k", "gpt-5.4-mini", session=web, attempts=1)
    engine.cfg.fast_model, engine.cfg.chat_model = "gpt-5.4-mini", "gpt-5.5"
    bridge = TelegramBridge(engine, "TOKEN", {OWNER}, session=http)

    def says(text):
        bridge.handle_update(update(text))
        drain(bridge)
        return (http.messages() or [""])[-1]
    return NS(says=says, web=web, bridge=bridge, http=http, engine=engine)


# ---------------------------------------------------------------- money
def test_a_paid_model_is_only_asked_after_your_tap_and_only_for_that_task(phone):
    asked = phone.says("write me a poem about rain")
    assert phone.web.asked == [] and budget.meter()._sum("1=1") == (0, 0)
    for shown in ("Nothing is paid yet", "write me a poem", "Model: gpt-5.4-mini", "Why: none of my free commands", "never more than $0.10", "Left today: $0.25 of $0.25", "Left this month"):
        assert shown in asked, asked
    assert "waiting for you: paid AI" in receipts.last(1)[0]["result"]
    for words in ("yes", "ok do it"):                               # words are not the tap
        phone.says(words)
    assert phone.web.asked == []
    phone.says("/pay_1")
    assert phone.web.asked == ["gpt-5.4-mini"] and "Here is your poem." in phone.http.messages()[-1]
    phone.says("/pay_1")
    phone.says("write me a poem about snow")                        # the next task asks again
    assert len(phone.web.asked) == 1 and "Nothing is paid yet" in phone.http.messages()[-1]


def test_a_yes_covers_one_model_and_background_work_is_never_paid(phone):
    m = budget.meter()
    m.allow("1:1", "small")
    with m.billing("1:1", "x"):
        m.reserve("small", 10, 10)
        with pytest.raises(budget.NeedsYes):
            m.reserve("gpt-5.5", 10, 10)
        assert not m.fits("gpt-5.5", "a")
    m.allow("background", "small")
    m.allow(f"background:{budget.date.today()}", "small")
    with pytest.raises(budget.NeedsYes):
        m.reserve("small", 10, 10)
    phone.engine.learn_from("my cat is called Tom", "Nice.")        # remembering and the diary
    phone.engine.write_diary(min_turns=0)
    assert phone.web.asked == [] and m._sum("1=1")[0] == 1


def test_the_limits_still_stop_a_task_you_allowed(phone):
    budget.meter()._db.execute("insert into calls(at, day, task, model, usd) values(0, ?, 'x', 'm', 0.2499)", (str(budget.date.today()),))
    assert "The AI is stopped for this day" in phone.says("write me a poem") and phone.web.asked == []


@pytest.mark.parametrize("words", ["ss", "status", "/cost", "/tasks", "pause", "/continue", "/receipt", "form filled?", "how many applications are open?", "/tabs", "/cards x"])
def test_known_things_never_reach_a_model(phone, words, monkeypatch):
    monkeypatch.setattr(ja, "open_tabs", lambda: [])
    monkeypatch.setattr("webbrowser.open", lambda url: None)
    phone.bridge.health = lambda: "fine"
    phone.bridge.job_apply._with_page = lambda job: job(None)
    phone.engine.registry.get("take_screenshot").handler = lambda args, ctx: {"photo_path": "none"}
    phone.says(words)
    assert phone.web.asked == [] and not any("paid AI. Nothing" in m for m in phone.http.messages())


@pytest.mark.parametrize("words, call", [("make it full screen", {"action": "maximize", "title": ""}), ("maximize notepad", {"action": "maximize", "title": "notepad"}),
                                         ("minimize this window", {"action": "minimize", "title": ""}), ("make a plan", None), ("make my resume smaller", None)])
def test_window_sizes_are_free(words, call):
    got = instant.match(words, {}, windows=lambda: ["Untitled - Notepad"])
    assert got == (("window_action", call) if call else None)


def test_a_refused_price_at_the_laptop_goes_to_the_phone_and_never_to_the_old_router(phone):
    orchestrator, said, offered = Orchestrator.__new__(Orchestrator), [], []
    orchestrator.brain, orchestrator._reply = phone.engine, said.append
    phone.engine.offer = lambda words, price: offered.append((words, price.model))
    assert orchestrator._try_brain("write me a poem") is True        # True: the old router, which can also spend, is not tried
    assert offered == [("write me a poem", "gpt-5.4-mini")] and "at most 10 cents" in said[0]["text"] and phone.web.asked == []


def test_a_wish_for_the_letter_shows_its_price_and_everything_else_is_the_free_letter(phone, tmp_path, monkeypatch):
    (tmp_path / "master.json").write_text(json.dumps(ME), encoding="utf-8")
    monkeypatch.setattr(kit, "RESUMES", tmp_path)
    monkeypatch.setattr(kit, "OUT", tmp_path / "out")
    agent, job = phone.bridge.job_apply, {"id": "j", "title": "AI Engineer", "company": "Acme", "description": "RAG", "apply_url": "https://jobs.lever.co/acme/1", "score": {"total": 1, "stack": [], "evidence": "", "salary": 0}}
    agent._file = lambda *a: None
    job["kit"] = kit.build(agent.mind, job)
    assert job["kit"]["letter_text"] == kit.plain_letter(ME, job)
    n = agent.store.save(job, "carded")
    phone.says(f"/edit_{n} resume 2")
    assert "Match 1/100" in phone.http.messages()[-1]
    assert "a change to the letter that only an AI can write" in phone.says(f"/edit_{n} make it warmer") and phone.web.asked == []


# ---------------------------------------------------------------- answers from saved facts
@pytest.mark.parametrize("label, now, later, value", [
    ("Will you now or in the future require visa sponsorship?", "No", "Yes", "Yes"), ("Will you now or in the future require sponsorship?", "No", "No", "No"),
    ("Do you require sponsorship?", "No", "Yes", ""), ("Do you need sponsorship?", "Yes", "Yes", "Yes"), ("Will you in the future require sponsorship?", "No", None, ""),
    ("I do not require sponsorship", "Yes", "Yes", ""), ("Can you work without sponsorship?", "Yes", "Yes", "")])
def test_sponsorship_is_answered_only_when_your_facts_settle_it(label, now, later, value):
    assert answers.plain(field(1, label, ["Yes", "No"]), {"requires_sponsorship_now": now, "requires_sponsorship_future": later}, {}) == value


def test_work_permission_is_not_stretched():
    facts = {"authorized_to_work_us": "Yes"}
    assert answers.plain(field(1, "Are you authorized to work in the United States?"), facts, {}) == "Yes"
    assert answers.plain(field(1, "Are you legally authorized to work in the country where this position is located?"), facts, {"location": "Remote - USA"}) == "Yes"
    assert answers.plain(field(1, "Are you authorized to work for us?"), facts, {"location": "Berlin"}) == ""
    assert answers.plain(field(1, "Are you authorized to work for any employer in the US?"), facts, {}) == ""


# ---------------------------------------------------------------- one application, one name
def test_the_preview_names_the_job_its_form_its_files_and_every_legal_answer(rig):
    flow, sent, *_ = rig
    preview(flow)
    for shown in ("📝 Data Analyst", "Company: Acme", "Form: https://acme.test/apply", "resume.pdf", "cover_letter.pdf", "AI cost: free, $0", "Submit was not pressed",
                  "Work permission: left empty, optional  (asked: Visa status)", "Sponsorship: this form does not ask", "Citizenship: this form does not ask",
                  "Clearance: this form does not ask", "Veteran: this form does not ask", "Disability: this form does not ask", "No required field is empty"):
        assert shown in sent[-1], sent[-1]
    assert flow.now["company"] == "Acme" and flow.now["tab"] and flow.now["url"] == "https://acme.test/apply"


def test_a_sponsorship_answer_is_not_shown_as_work_permission():
    lines = ja.legal_lines([field(1, "Will you require sponsorship for employment visa status?", value="Yes"), field(2, "Are you legally authorized to work here?")])
    assert lines[:2] == ["🔒 Work permission: LEFT EMPTY  (asked: Are you legally authorized to work here?)", "🔒 Sponsorship: Yes  (asked: Will you require sponsorship for employment visa status?)"]


def test_a_page_about_another_job_is_never_filled(rig):
    flow, sent, photos, *_ = rig
    flow.jobs = [{"id": 7, "title": "Data Analyst", "company": "Other Firm"}]
    flow._with_page(lambda page: page.context.route("https://www.elevateuapp.org/api/jobs/7/workspace", lambda r: r.fulfill(
        json={"job": {"apply_url": "https://acme.test/apply", "title": "Data Analyst", "company": "Acme"}, "application": {}})) or {"success": True})
    flow.handle(1, "/apply_1")
    assert "Data Analyst at Other Firm, but ElevateU's page says Data Analyst at Acme" in sent[-1] and flow._form is None and not photos


def test_a_link_that_leads_somewhere_else_is_not_filled(rig):
    flow, sent, photos, *_ = rig
    flow._with_page(lambda page: [page.context.route("https://www.elevateuapp.org/api/jobs/7/workspace", lambda r: r.fulfill(
        json={"job": {"apply_url": "https://acme.test/jobs/1234567"}, "application": {}})), page.context.route("https://acme.test/jobs/**", lambda r: r.fulfill(
            content_type="text/html", body="<script>location.replace('https://acme.test/all')</script>"))] and {"success": True})
    preview_failed = flow.handle(1, "/jobs"), flow.handle(1, "/apply_1")
    assert preview_failed and "led to another page, so I filled nothing: https://acme.test/all" in sent[-1] and not flow.ready and not photos


def test_signed_out_is_said_first_and_nothing_old_is_used(rig):
    flow, sent, photos, *_ = rig
    flow.handle(1, "/jobs")
    flow.store.note("profile", {"at": time.time(), "facts": {"email": "old@x.com"}})
    flow._with_page(lambda page: page.context.route("https://www.elevateuapp.org/**", lambda r: r.fulfill(
        content_type="text/html", body="<script>if (location.pathname != '/login') location.replace('/login')</script>")) or {"success": True})
    flow.receipt = {}
    flow.handle(1, "/apply_1")
    assert sent[-1] == ja.SIGNED_OUT and flow._form is None and flow.now is None and not photos
    assert flow.receipt["result"].startswith("blocked: ElevateU is signed out")       # never "done"


def test_another_forms_open_questions_are_dropped(rig):
    flow, sent, *_ = rig
    flow.store.note("asked", {"job": {"title": "AI Engineer", "company": "Brex"}, "questions": [{"label": "Why?", "options": []}]})
    preview(flow)
    flow.handle(1, "/answers 1 because")
    assert "No questions are open" in sent[-1] and "Brex" not in " ".join(sent)


# ---------------------------------------------------------------- papers
def test_old_papers_block_the_form_and_only_new_ones_open_it(rig, tmp_path, monkeypatch):
    flow, sent, photos, *_ = rig
    monkeypatch.setattr(kit, "RESUMES", tmp_path / "facts")
    kit.RESUMES.mkdir()
    papers = {"resume": str(tmp_path / "resume.pdf"), "letter": str(tmp_path / "cover_letter.pdf"), "letter_text": "hi", "template": 3}
    assert kit.stale(papers) == "" and kit.stale(None) and kit.stale({**papers, "letter": str(tmp_path / "gone.pdf")}) == "the files are gone"
    n = flow.store.save({"id": 7, "title": "Data Analyst", "company": "Acme", "kit": papers, "apply_url": "https://acme.test/apply"}, "carded")
    (kit.RESUMES / "master.json").write_text("{}")
    os.utime(kit.RESUMES / "master.json", (time.time() + 60,) * 2)
    flow.handle(1, f"/go_{n}")
    assert "can't apply with these papers" in sent[-1] and f"/prepare_{n}" in sent[-1] and flow._form is None and not photos
    files = []
    flow._file = lambda c, path, cap="": files.append(path)
    flow.card(1, {**flow.store.job(n), "score": {"total": 1, "stack": [], "evidence": "", "salary": 0}})
    assert files == [] and "⚠ Prepare again" in sent[-1] and f"/go_{n}" not in sent[-1]
    os.utime(kit.RESUMES / "master.json", (1, 1))
    flow.handle(1, f"/prepare_{n}")
    assert len(files) == 2 and f"/go_{n}" in sent[-1]
    flow.handle(1, f"/go_{n}")
    assert flow.ready and "Company: Acme" in sent[-1]


def test_today_takes_fresh_papers_byte_for_byte_and_no_stale_ones(tmp_path, monkeypatch):
    monkeypatch.setattr(kit, "OUT", tmp_path / "out")
    monkeypatch.setattr(kit, "RESUMES", tmp_path)
    pdf = lambda text: base64.b64encode(text).decode()
    row = lambda i, company, nxt, **draft: {"id": i, "title": "AI Engineer", "company": company, "apply_url": f"https://jobs.lever.co/{company}/{i}", "autofill": "supported", "next": nxt, "draft": draft}
    sent = []
    agent = JobAgent(make_engine([])[0], lambda c, t, buttons=(): sent.append(t), lambda *a: None)
    agent._in_tab = lambda fn, seconds=60: {"jobs": [row("a", "Crowe", "fill", resume_pdf=pdf(b"%PDF mine"), cover_letter_pdf=pdf(b"%PDF letter"), cover_letter="Dear Crowe"),
                                                     row("b", "Old", "prepare", stale="Written before your profile or resume last changed. Prepare it again.", resume_pdf=pdf(b"%PDF old")),
                                                     row("c", "Wrong", "review", resume_pdf=pdf(b"%PDF wrong"), problems=["the letter says senior"])], "answers": []}
    agent.handle(1, "/today")
    jobs = {j["company"]: j for j in agent.store.jobs("carded")}
    assert open(jobs["Crowe"]["kit"]["resume"], "rb").read() == b"%PDF mine" and open(jobs["Crowe"]["kit"]["letter"], "rb").read() == b"%PDF letter"
    assert f"Papers: fresh\n/go_{jobs['Crowe']['n']}" in sent[0]
    for company in ("Old", "Wrong"):
        assert "resume" not in jobs[company]["kit"] and f"/prepare_{jobs[company]['n']}" in sent[0]
        agent.handle(1, f"/go_{jobs[company]['n']}")
        assert "can't apply with these papers" in sent[-1]
    assert "senior" in sent[0] and len(list((tmp_path / "out").rglob("*.pdf"))) == 2


# ---------------------------------------------------------------- tabs
TABS = [("a", "https://jobs.ashbyhq.com/cohere/1fa01a03-9253-4f62-8f10-0fe368b38cb9/application", "Forward Deployed Engineer @ Cohere"),
        ("b", "https://job-boards.greenhouse.io/embed/job_app?for=brex&token=8606885002", "Job Application for AI Engineer, Ecosystem at Brex"),
        ("c", "https://jobs.lever.co/palantir/4d5a144e-87ea-45e2-a68c-3fad590629af/apply", "Palantir Technologies - Software Engineer"),
        ("d", "https://www.meta.ai/", "Meta AI"), ("e", "https://www.elevateuapp.org/home", "ElevateU"), ("f", "chrome://newtab/", "New Tab")]


def test_every_open_application_is_listed_with_its_own_company_title_and_address(monkeypatch):
    tabs = [{"id": i, "url": u, "title": t} for i, u, t in TABS]
    closed, sent, woken = [], [], []                                 # the first tab is asleep
    monkeypatch.setattr(ja, "open_tabs", lambda: tabs)
    monkeypatch.setattr(ja, "close_tab", lambda i: (closed.append(i), tabs.remove(next(t for t in tabs if t["id"] == i))))
    monkeypatch.setattr(ja, "read_tab", lambda tab: None if tab["id"] == "a" and not woken else [field(1, "Name *", value="Sam" if tab["id"] == "b" else ""), field(2, "Email", value="x")])
    monkeypatch.setattr(ja, "wake_tab", woken.append)
    flow = ja.JobApply(make_engine([])[0], lambda c, t, buttons=(): sent.append((t, buttons)), None)
    flow.store.save({"title": "Forward Deployed Engineer, Agentic Platform", "company": "Cohere", "apply_url": TABS[0][1]}, "carded")
    flow.now = {"key": "x", "company": "Brex", "title": "AI Engineer, Ecosystem", "url": TABS[1][1], "tab": "b"}
    flow.handle(1, "/tabs")
    one, two, three = (sent[0][0].split("\n\n")[i] for i in (1, 2, 3))
    assert "3 application tabs open" in sent[0][0] and "⚪ inactive\nCompany: Cohere\nTitle: Forward Deployed Engineer, Agentic Platform\n" + TABS[0][1] in one and "1 of 2 filled. Blank: Name" in one
    assert "🟢 active\nCompany: Brex\nTitle: AI Engineer, Ecosystem" in two and "Required: 2 of 2 filled" in two
    assert "Company: Palantir Technologies\nTitle: Software Engineer\n" in three and "4. Meta AI\nhttps://www.meta.ai/" in sent[0][0] and "elevateuapp" not in sent[0][0] and closed == []
    flow.handle(1, "/tabs_4")
    assert closed == ["d"]
    tabs[0]["url"] = "https://mail.google.com/"                      # you opened something else in that tab
    flow.handle(1, "/tabs close")
    assert closed == ["d", "c"]                                      # not that one, and not the active form


def test_a_tab_is_read_on_its_own(chromium):
    page = chromium.new_page()
    page.set_content(FORM)
    assert page.evaluate(f"({ja._SCAN})()") and ja.read_tab({"webSocketDebuggerUrl": "ws://127.0.0.1:9/none"}) is None
