"""Writing to people: only after a yes, three per company, proof before a shared school, and a stop at LinkedIn's limits.
LinkedIn and Gmail here are pretend pages: nothing can leave."""
import json
from datetime import date, timedelta

import pytest

from helpers import make_engine, say
from jobs import kit, outreach, people
from jobs.agent import JobAgent
from remote.job_apply import ApplyError
from service.tasks import Tasks
from test_jobs import JOB, ME

ANA = {"role": "recruiter", "name": "Ana Li", "about": "Recruiter at Acme", "url": "https://www.linkedin.com/in/ana", "note": "Hi Ana, I applied for Applied AI Engineer at Acme."}
NOTE = "Hi {}, I applied for Applied AI Engineer at Acme. I built a RAG pipeline over 363 files. Could I ask you one question about the team?"


@pytest.fixture(autouse=True)
def mine(tmp_path, monkeypatch):
    (tmp_path / "master.json").write_text(json.dumps(ME), encoding="utf-8")
    monkeypatch.setattr(kit, "RESUMES", tmp_path)


def person(name, role="recruiter", **more):
    return {"role": role, "name": name, "about": f"{role} at Acme", "url": f"https://www.linkedin.com/in/{name.split()[0].lower()}", **more}


@pytest.fixture()
def desk(monkeypatch, tmp_path):
    """An agent that already applied, four people on LinkedIn, and Muse's answer to fill in."""
    engine, _, _ = make_engine([])
    said, files, pressed = [], [], []
    agent = JobAgent(engine, lambda c, t, buttons=(): said.append((t, dict(buttons))), lambda *a: None, tasks=Tasks(), file=lambda c, p, cap="": files.append(cap))
    agent.mind = make_engine([])[1]
    agent._in_tab = lambda fn, seconds=60: fn(None)
    paper = tmp_path / "r.pdf"
    paper.write_bytes(b"%PDF")
    agent.store.applied({**JOB, "kit": {"resume": str(paper), "letter": str(paper)}})
    agent.found = [person("Ana Li"), person("Bo Ek", "alumni", school="State University, BS"), person("Cy Oh", "hiring manager"), person("Di Ng", "hr")]
    agent.how = ("sent", "")
    monkeypatch.setattr(people, "find", lambda on_page, store, job: agent.found)
    monkeypatch.setattr(outreach, "invite", lambda page, p: pressed.append((p["name"], p["note"])) or agent.how)
    monkeypatch.setattr(outreach, "mail", lambda page, p, subject: pressed.append((p["email"], subject)) or agent.how)
    agent.said, agent.files, agent.pressed = said, files, pressed
    return agent


def muse_says(agent, *rows):
    agent.mind.script = [say(json.dumps({"people": [{"n": n, "role": "x", "note": note} for n, note in rows]}))]


def cards(agent):
    return [(t, b) for t, b in agent.said if "Yes, send" in b]


def test_three_people_get_a_card_and_nothing_goes_out_before_the_yes(desk):
    muse_says(desk, (0, NOTE.format("Ana")), (1, NOTE.format("Bo")), (2, NOTE.format("Cy")), (3, NOTE.format("Di")))
    desk.handle(1, "/reach_1")
    assert len(cards(desk)) == 3 and desk.files == ["Resume for Acme", "Cover letter for Acme"] and desk.pressed == []
    text, buttons = cards(desk)[1]
    assert "Bo Ek, alumni" in text and "State University, BS" in text and NOTE.format("Bo") in text and JOB["title"] in text and list(buttons) == ["Yes, send", "No", "Edit"]
    desk.handle(1, buttons["Yes, send"])
    assert desk.pressed == [("Bo Ek", NOTE.format("Bo"))] and "✅ Sent to Bo Ek" in desk.said[-1][0]
    row = desk.store.sql("select * from people where id=2")[0]
    assert (row["state"], row["sent_at"], row["follow_up"]) == ("sent", str(date.today()), str(date.today() + timedelta(days=7)))
    desk.handle(1, buttons["Yes, send"])                             # a second tap
    assert len(desk.pressed) == 1 and "already went" in desk.said[-1][0]
    desk.handle(1, "/pass_1")
    desk.handle(1, "/write_1_1")
    assert len(desk.pressed) == 1 and "You said no" in desk.said[-1][0]


def test_never_more_than_three_at_one_company(desk):
    desk.handle(1, "/reach_1")                                       # no brain: one of each kind, plain notes
    for i in (1, 2, 3):
        desk.handle(1, f"/write_{i}_1")
    desk.found = [person("Ed Yu"), person("Fi Oz")]
    desk.handle(1, "/reach_1")
    assert len(desk.pressed) == 3 and "the most I write to" in desk.said[-1][0]
    desk.store.applied({**JOB, "title": "Backend Engineer", "company": "ACME, Inc."})
    desk.handle(1, "/reach_2")
    assert len(desk.pressed) == 3 and "the most I write to" in desk.said[-1][0]


def test_a_limit_stops_everything_until_you_looked(desk):
    desk.handle(1, "/reach_1")
    desk.how = ("limit", "You've reached the weekly invitation limit")
    desk.handle(1, "/write_1_1")
    assert "weekly invitation limit" in desk.said[-1][0] and "/unpause" in desk.said[-1][0]
    desk.handle(1, "/write_2_1")
    assert len(desk.pressed) == 1 and "LinkedIn is stopped" in desk.said[-1][0]
    desk.how = ("sent", "")
    desk.handle(1, "/unpause")
    desk.handle(1, "/write_1_1")                                     # it did not go out, so the same card still works
    assert len(desk.pressed) == 2 and "✅ Sent to Ana Li" in desk.said[-1][0]


def test_an_unclear_send_is_never_pressed_again(desk):
    desk.handle(1, "/reach_1")
    desk.how = ("unclear", "")
    desk.handle(1, "/write_1_1")
    desk.handle(1, "/write_1_1")
    assert len(desk.pressed) == 1 and "could not tell" in desk.said[-1][0]

    def dies(fn, seconds=60):
        error = ApplyError("browser gone")
        error.transient = True
        raise error
    desk._in_tab = dies
    desk.handle(1, "/write_2_1")
    desk._in_tab = lambda fn, seconds=60: fn(None)
    desk.handle(1, "/write_2_1")
    assert len(desk.pressed) == 1


def test_an_edit_makes_the_old_yes_worthless(desk):
    desk.handle(1, "/reach_1")
    desk.handle(1, "/reword_1 Hi Ana, I applied at Acme — could we talk?")
    desk.handle(1, "/write_1_1")                                     # the old card
    assert desk.pressed == [] and "That card is old" in desk.said[-2][0] and "Hi Ana, I applied at Acme, could we talk?" in desk.said[-1][0]
    desk.mind.script = [say(json.dumps({"note": "Hi Ana, as a fellow Mean Green grad with 9 years at Acme I want in."})), say(json.dumps({"note": NOTE.format("Ana")}))]
    desk.handle(1, "/reword_1 warmer")
    assert "stay with the facts" in desk.said[-1][0]
    desk.handle(1, "/reword_1 warmer")
    assert NOTE.format("Ana") in desk.said[-1][0]
    desk.handle(1, "/reword_1 ana@acme.com")
    desk.handle(1, "/write_1_4")
    assert desk.pressed == [("ana@acme.com", "Applied AI Engineer at Acme")]


def test_notes_keep_to_the_facts_and_a_shared_school_needs_proof():
    job = {**JOB, "state": "applied"}
    good = NOTE.format("Ana")
    assert people.check_note(good, ME, job, ANA) == ""
    for bad, why in ((good.replace(". I", " — I"), "dash"), (good.replace("363", "900"), "900"), (good.replace("Acme", "them"), "company"), ("Hello, " + good, "greet"),
                     (good + " We are fellow alumni.", "without proof"), (good + " I also went to State University.", "without proof"), (good + " See https://x.co", "link"),
                     (good + " I know Rust.", "Rust"), (good + " I have years of experience.", "facts"), (good * 3, "letters")):
        assert why in people.check_note(bad, ME, job, ANA), bad
    assert people.check_note(good + " I also went to State University.", ME, job, {**ANA, "school": "State University, BS"}) == ""
    assert "applied" in people.check_note(good, ME, JOB, ANA)        # not applied yet
    for role in ("recruiter", "alumni", "hiring manager", "hr"):
        for school in ("", "State University"):
            plain = people.draft(ME, job, {**ANA, "role": role, "school": school})
            assert people.check_note(plain, ME, job, {**ANA, "school": school}) == "", plain
            assert ("also from" in plain) == bool(school)


def test_a_shared_school_is_read_from_their_own_education(monkeypatch):
    rows = [{"url": "https://www.linkedin.com/in/a", "lines": ["Ana Li", "Engineer at Acme", "Vendor for State University"]}, {"url": "https://www.linkedin.com/in/b", "lines": ["Bo Ek", "Engineer at Acme", "State University"]}]
    seen = []

    class Page:
        url = "https://www.linkedin.com/x"

        def goto(self, url, **_):
            seen.append(url)

        def wait_for_timeout(self, ms):
            pass

        def evaluate(self, js):
            if "/in/" in seen[-1]:
                return "Education\nOther College\nBA" if "/in/a/" in seen[-1] else "Education\nState University\nState University\nBS, Computer Science\n2024"
            return rows if "closest" in js else "fine"
    from jobs.store import Store
    found = people.find(lambda fn: fn(Page()), Store(":memory:"), JOB)
    assert [(p["name"], p["school"]) for p in found] == [("Ana Li", ""), ("Bo Ek", "State University, BS, Computer Science")]
    assert len([u for u in seen if "/details/education/" in u]) == 2 and len(seen) == 6
    Page.url = "https://www.linkedin.com/checkpoint/challenge"
    with pytest.raises(people.LinkedInStop, match="really you"):
        people.find(lambda fn: fn(Page()), Store(":memory:"), JOB)


# ---------------------------------------------------------------- the two pages that send
INVITE = """<h1>WHO</h1><div role=dialog id=d><p>Personalize your invitation to WHO by adding a note.</p><button onclick="
 this.remove(); d.insertAdjacentHTML('beforeend', `<textarea name=message></textarea><button aria-label='Send invitation' onclick='go()'>Send</button>`)">Add a note</button>
 <button>Send without a note</button></div><script>function go() { fetch('/sent', {method: 'POST', body: document.querySelector('textarea').value}); AFTER }</script>"""
GMAIL = """<button onclick="d.hidden=false">Compose</button><div role=dialog id=d hidden><span id=chip></span><input aria-label="To recipients" onblur="if(this.value){chip.innerHTML=`<b email='TO'>x</b>`; this.value=''}">
 <input name=subjectbox><div role=textbox aria-label="Message Body" contenteditable></div><div role=button onclick="fetch('/sent', {method: 'POST', body: 'mail'}); document.body.append('Message sent')">Send</div></div>"""


def pretend(chromium, body):
    context = chromium.new_context()
    posted = []

    def answer(route):
        if route.request.method == "POST":
            posted.append(route.request.post_data)
        page = body(route.request.url) if callable(body) else body
        route.fulfill(content_type="text/html; charset=utf-8", body=page)
    context.route("**/*", answer)
    page = context.new_page()
    wait = page.wait_for_timeout
    page.wait_for_timeout = lambda ms: wait(min(ms, 60))
    return context, page, posted


@pytest.mark.parametrize("after, outcome", [
    ("d.remove(); document.body.append('Your invitation to Ana Li was sent.')", "sent"), ("d.remove()", "sent"),
    ("d.innerHTML = 'You\\'ve reached the weekly invitation limit. Try again next week.'", "limit"), ("d.innerHTML = 'Hmm'", "unclear")])
def test_an_invitation_carries_the_exact_note_and_only_a_confirmed_one_counts(chromium, after, outcome):
    profile = "<button>Pending</button>" if after == "d.remove()" else "<button>Connect</button>"
    context, page, posted = pretend(chromium, lambda url: INVITE.replace("WHO", "Ana Li").replace("AFTER", after) if "custom-invite" in url else profile)
    assert outreach.invite(page, ANA)[0] == outcome and posted == [ANA["note"]]
    context.close()


def test_a_wrong_box_no_box_or_a_limit_presses_nothing(chromium):
    for body, error in ((INVITE.replace("WHO", "Bob Roy"), "not for Ana Li"), ("<h1>Ana Li</h1><button>Message</button>", "no invitation")):
        context, page, posted = pretend(chromium, body)
        with pytest.raises(ApplyError, match=error):
            outreach.invite(page, ANA)
        assert posted == []
        context.close()
    context, page, posted = pretend(chromium, "<p>Your account is temporarily restricted</p>")
    assert outreach.invite(page, ANA)[0] == "limit" and posted == []
    context.close()


def test_an_email_goes_only_to_the_address_you_gave(chromium):
    ana = {**ANA, "email": "ana@acme.com"}
    context, page, posted = pretend(chromium, GMAIL.replace("TO'", "ana@acme.com'"))
    assert outreach.mail(page, ana, "Applied AI Engineer at Acme") == ("sent", "") and posted == ["mail"]
    context.close()
    context, page, posted = pretend(chromium, GMAIL.replace("TO'", "anna@other.com'"))
    with pytest.raises(ApplyError, match="not exactly what you approved"):
        outreach.mail(page, ana, "x")
    assert posted == []
    context.close()
