"""ElevateU job -> filled form -> picture -> one approved Submit -> tracker,
in a real browser against a pretend ElevateU and a pretend employer."""
import json

import pytest

from brain.llm import LLMResponse
from helpers import make_engine
from jobs.agent import JobAgent
from remote.job_apply import JobApply

FORM = """<form onsubmit="event.preventDefault(); document.body.innerHTML = window.broken ? 'Please solve the captcha' : 'Thank you for applying!'; window.sent = 1">
<label>Full name * <input id=name required></label><label>Email * <input id=email type=email required></label>
<label>Attach <input type=file id=cv></label><label>Attach <input type=file id=cover_letter></label>
<label>State <select><option></option><option>Texas</option><option>Ohio</option></select></label>
<fieldset><legend>Can you relocate?</legend><label><input type=radio name=r value=1>Yes</label><label><input type=radio name=r value=0>No</label></fieldset>
<div class="x-control"><label for=eth>Ethnicity</label><input id=eth role=combobox></div><div role=option>East Asian</div><div role=option>South Asian</div>
<label>Social Security Number <input id=ssn></label><label>Visa status <input id=visa></label>
<button type=submit>Submit application</button></form>"""
ELEVATE = """<button onclick="fetch('/prep')">Prepare application</button><button onclick="fetch('/mark').then(() => 0)">Mark applied</button>
<button onclick="fetch('/api/7/resume.pdf')">Resume PDF</button>
<script>const p = location.pathname; if (location.search) fetch('/api/jobs/search?role=Data+Engineer&x=1').then(() => fetch('/api/jobs/search' + location.search + '&x=1')); if (p.includes('profile')) fetch('/api/ats/answers', {headers: {Authorization: 'page-only'}}); fetch(p === '/job' ? '/api/jobs/feed' : p.includes('profile') ? '/api/ats/profile' : '/api/jobs/7/workspace')</script>"""


@pytest.fixture
def rig(chromium, tmp_path, monkeypatch):
    monkeypatch.setattr("remote.job_apply.OUT", tmp_path)
    monkeypatch.setattr("jobs.kit.OUT", tmp_path)
    monkeypatch.setattr("jobs.kit.master", lambda: {"school": "State University", "graduates": "June 15, 2035", "opt_start": "January 1, 2099", "education": [], "name": "Sam Lee"})
    for name in ("resume.pdf", "cover_letter.pdf"):
        (tmp_path / name).write_bytes(b"%PDZ-9.7")
    monkeypatch.setattr("jobs.kit.build", lambda *a, **k: {"resume": str(tmp_path / "resume.pdf"), "letter": str(tmp_path / "cover_letter.pdf"),
                                                           "letter_text": "Dear Acme team", "template": 3})
    context = chromium.new_context(accept_downloads=True)
    draft = {"rewritten_resume": "text", "status": "draft"}

    def elevate(route):
        path = route.request.url.split(".org")[-1]
        if path.endswith("/ats/answers") and route.request.method == "POST":
            draft["posted"] = json.loads(route.request.post_data)["answers"]
            return route.fulfill(json={"saved": len(draft["posted"]), "ignored": 0})
        if path.endswith("/ats/answers"):
            return route.fulfill(json={"answers": draft.get("saved_answers", [])})
        if path == "/mark":
            draft["status"] = "submitted"
        data = ({"jobs": [{"id": 7, "title": "Data Analyst", "company": "Acme", "overall_score": 91, "autofill": "blocked"}, *([{"id": 8, "title": "Found", "company": "B", "autofill": "supported"}] if "role=data+analyst" in path else [])]} if "feed" in path or "search" in path
                else {"profile": {"legal_first_name": "Sam", "email": "sam@x.com", "state": "Texas", "full_name": "Sam Lee", "relocate": "yes", "ethnicity": "Asian", "user_id": "u"}} if "/api/ats" in path
                else {"job": {"apply_url": "https://acme.test/apply"}, "application": draft} if "/api/" in path else None)
        route.fulfill(json=data) if data else route.fulfill(content_type="text/html", body=ELEVATE)
    context.route("https://www.elevateuapp.org/**", elevate)
    context.route("https://acme.test/**", lambda r: r.fulfill(content_type="text/html", body=FORM))
    page = context.new_page()
    real_wait = type(page).wait_for_timeout
    monkeypatch.setattr(type(page), "wait_for_timeout", lambda self, ms: real_wait(self, min(ms, 100)))
    engine, backend, _ = make_engine([])
    asked = []

    def chat(messages, **kw):
        asked.append(json.loads(messages[1]["content"]))
        ids = {f["label"]: f["id"] for f in asked[-1]["fields"]}
        pick = {"Full name *": ("Sam Lee", "full_name"), "Email *": ("sam@x.com", "email"), "State": ("Texas", "state"),
                "Ethnicity": ("Asian", "ethnicity"), "Can you relocate?": ("yes", "relocate"), "Visa status": ("Z-9", "email")}
        return LLMResponse(content="```json\n" + json.dumps({ids[k]: {"value": v, "from": f} for k, (v, f) in pick.items() if k in ids}) + "\n```")
    engine.backend.chat = chat
    sent, photos = [], []
    flow = JobAgent(engine, lambda c, t, buttons=(): sent.append(t + " ".join(b for _, b in buttons)), lambda c, path, caption="": photos.append(path), on_page=lambda job: job(page))
    yield flow, sent, photos, draft, asked
    context.close()


def preview(flow):
    flow.handle(1, "/jobs")
    flow.handle(1, "/apply_1")
    return flow.ready["number"]


def test_preview_then_one_approved_submit_then_tracker(rig):
    flow, sent, photos, draft, asked = rig
    number = preview(flow)
    assert "Data Analyst at Acme" in sent[0]
    for shown in ("Sam Lee", "Texas", "Can you relocate?: Yes", "resume.pdf", "Nothing has been sent"):
        assert shown in sent[-1], sent[-1]
    labels = [f["label"] for f in asked[0]["fields"]]
    assert "Social Security Number" not in labels and "user_id" not in asked[0]["facts"]
    assert not flow._form.evaluate("window.sent") and len(photos) == 1
    flow.handle(1, "/submit_1")                                  # an old number
    assert "no longer open" in sent[-1] and not flow._form.evaluate("window.sent")
    flow.handle(1, f"/submit_{number}")
    assert "✅ Submitted" in sent[-1] and "tracker says Applied" in sent[-1] and draft["status"] == "submitted"
    flow.handle(1, f"/submit_{number}")
    assert "no longer open" in sent[-1]
    flow.handle(1, "/apply_1")
    assert "already applied" in sent[-1]


def test_a_changed_form_is_shown_again_not_sent(rig):
    flow, sent, photos, draft, _ = rig
    number = preview(flow)
    flow._form.fill("#visa", "something new")
    flow.handle(1, f"/submit_{number}")
    assert "something new" in sent[-1] and flow.ready["number"] != number
    assert not flow._form.evaluate("window.sent") and draft["status"] == "draft"


def test_missing_answers_skip_stop_and_no_confirmation(rig):
    flow, sent, photos, draft, _ = rig
    number = preview(flow)
    flow._form.fill("#email", "")
    flow.handle(1, f"/submit_{number}")                          # changed: shown again
    assert "Required but empty:\n• Email" in sent[-1]
    flow.handle(1, f"/submit_{flow.ready['number']}")
    assert "Still empty: Email" in sent[-1] and not flow._form.evaluate("window.sent")
    flow.engine.halt("test")
    flow.handle(1, f"/submit_{flow.ready['number']}")
    assert "Halted" in sent[-1]
    flow.engine.resume("test")
    number = preview(flow)
    flow._form.evaluate("window.broken = true")
    flow.handle(1, f"/submit_{number}")
    assert "did not confirm" in sent[-1] and draft["status"] == "draft"
    number = preview(flow)
    flow.handle(1, f"/skip_{number}")
    assert flow.ready is None and flow._form is None and draft["status"] == "draft"


def test_a_search_lists_fillable_jobs_first(rig):
    flow, sent, *_ = rig
    flow.handle(1, "/jobs data analyst")
    assert sent[-1].index("Found at B") < sent[-1].index("Data Analyst at Acme") and "apply by hand" in sent[-1]


def test_resume_and_letter_go_to_their_own_boxes_and_a_lost_resume_blocks_the_submit(rig):
    flow, sent, photos, draft, _ = rig
    number = preview(flow)
    assert "Resume file: resume.pdf" in sent[-1] and "Asian" not in sent[-1]          # "Asian" is neither East nor South Asian
    assert "Z-9" not in sent[-1]                                                       # an email address is no visa fact
    assert [flow._form.evaluate(f"document.getElementById('{box}').files[0].name") for box in ("cv", "cover_letter")] == ["resume.pdf", "cover_letter.pdf"]
    flow._form.evaluate("document.getElementById('cv').value = ''")
    flow.handle(1, f"/submit_{number}")                          # changed: shown again
    flow.handle(1, f"/submit_{flow.ready['number']}")
    assert "Still empty: Resume file" in sent[-1] and not flow._form.evaluate("window.sent")


def test_new_questions_come_in_one_message_and_the_answers_are_kept_in_both_places(rig):
    flow, sent, photos, draft, asked = rig
    hard = FORM.replace("<label>Visa status <input id=visa>", "<label>Visa status * <input id=visa required></label><label>Are you 18 or older? * <input id=old required>")
    flow.jobs, context = [], None
    flow._with_page(lambda page: page.context.route("https://acme.test/**", lambda r: r.fulfill(content_type="text/html", body=hard)) or {"success": True})
    flow.handle(1, "/jobs")
    flow.handle(1, "/apply_1")
    assert "2 new questions" in sent[-1] and not flow.ready and len(photos) == 1         # the picture comes too, without a Submit button
    assert "Required but empty:\n• Visa status" in sent[-2] and "/submit" not in sent[-2] and "Work permission: LEFT EMPTY" in sent[-2]
    flow.handle(1, "/answers 1 Z-9 visitor\n2 yes")
    assert flow.ready and "Work permission: Z-9 visitor  (asked: Visa status *)" in sent[-1] and sent[-1].index("🔒") < sent[-1].index("•")
    assert [a["value"] for a in draft["posted"]] == ["Z-9 visitor", "yes"]             # ElevateU's own page sent them
    flow.handle(1, f"/skip_{flow.ready['number']}")
    flow.handle(1, "/apply_1")                                                        # next time: no question
    assert flow.ready and "Z-9 visitor" in sent[-1]


def test_an_unclear_submit_is_never_pressed_again_until_you_say_so(rig):
    flow, sent, *_ = rig
    number = preview(flow)
    flow.tasks.claim("submit:acme|data analyst")                 # the laptop died while it was pressing
    flow.handle(1, f"/submit_{number}")
    assert "could not tell" in sent[-1] and not flow._form.evaluate("window.sent")
    flow.handle(1, "/reopen_1")
    assert "/go_1" in sent[-1]


LEVER = """<form><ul>
<li class="application-question"><label><div class="application-label">Full name<span>✱</span></div><div><input name=name required></div></label></li>
<li class="application-question"><label><div class="application-label">Current location <span>✱</span></div><div><input name=location required
  oninput="document.querySelector('.dropdown-results').innerHTML = '<div onclick=\\'this.closest(`li`).querySelector(`input`).value = this.innerText\\'>Austin, TX, USA</div>'">
  <div class="dropdown-container"><div class="dropdown-results"></div><div>No location found</div></div></div></label></li>
<li class="application-question"><div class="application-label"><div class="text">Languages (all that apply)<span>✱</span></div></div>
  <label><input type=checkbox name="cards[a][field0]" value=e><span>English (ENG)</span></label><label><input type=checkbox name="cards[a][field0]" value=n><span>Nepali</span></label></li>
<li class="application-question"><div class="application-label"><div class="text">Will you require sponsorship?<span>✱</span></div></div>
  <label><input type=radio name="cards[b][field0]" required><span>Yes</span></label><label><input type=radio name="cards[b][field0]"><span>No</span></label></li>
<li class="application-question"><div class="application-label">Other preferred location(s)</div><textarea name=other></textarea></li>
</ul></form>"""


def test_lever_forms_are_read_as_questions_not_as_single_boxes(chromium):
    from remote.job_apply import fill_one, scan
    page = chromium.new_page()
    page.set_content(LEVER)
    page = page.main_frame
    fields = scan(page)
    assert [(f["type"], f["label"], f["required"], f["options"]) for f in fields] == [
        ("text", "Full name✱", True, []), ("text", "Current location ✱", True, []),
        ("checkboxes", "Languages (all that apply)✱", True, ["English (ENG)", "Nepali"]), ("radio", "Will you require sponsorship?✱", True, ["Yes", "No"]),
        ("textarea", "Other preferred location(s)", False, [])]
    for field, value in zip(fields, ("Sam Lee", "Austin", "English (ENG); Nepali", "Yes", "Anywhere")):
        fill_one(page, field, value)
    assert [f["value"] for f in scan(page)] == ["Sam Lee", "Austin, TX, USA", "English (ENG); Nepali", "Yes", "Anywhere"]


ASHBY = """<form><div><input type=file></div>
<div class="ashby-application-form-field-entry"><label class="_heading_1 _required_1 ashby-application-form-question-title">Location</label><div><input role=combobox placeholder="Start typing..."></div></div>
<fieldset class="ashby-application-form-field-entry"><label class="_heading_1 _required_1 ashby-application-form-question-title">Do you, now or in the future, require sponsorship?</label>
 <div><span><input type=radio name=a_1 id=y></span><label for=y>Yes</label></div><div><span><input type=radio name=a_1 id=n></span><label for=n>No</label></div></fieldset>
<div class="ashby-application-form-field-entry"><label class="_heading_1 ashby-application-form-question-title">Anything else?</label><textarea></textarea></div>
<div class="ashby-application-form-field-entry"><label class="_heading_1 _required_1 ashby-application-form-question-title" for=_systemfield_resume>Resume</label><input type=file id=_systemfield_resume></div></form>"""


def test_ashby_questions_are_read_with_their_words_and_their_star(chromium, tmp_path):
    from remote.job_apply import fill, scan
    page = chromium.new_page()
    page.set_content(ASHBY)
    fields = scan(page.main_frame)
    assert [(f["type"], f["label"], f["required"], f["options"]) for f in fields[1:]] == [
        ("combobox", "Location", True, []), ("radio", "Do you, now or in the future, require sponsorship?", True, ["Yes", "No"]),
        ("textarea", "Anything else?", False, []), ("file", "Resume _systemfield_resume", True, [])]
    (tmp_path / "resume.pdf").write_bytes(b"%PDF")
    page.wait_for_timeout = lambda ms: None
    fill(page.main_frame, fields, {fields[2]["id"]: "Yes"}, tmp_path / "resume.pdf", tmp_path / "none.pdf")
    now = scan(page.main_frame)
    assert now[0]["value"] == "" and now[2]["value"] == "Yes" and now[4]["value"] == "resume.pdf"      # not the "autofill" box
