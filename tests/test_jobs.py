"""The job agent's rules: what is dropped, what papers may say, what is asked."""
import json
import re
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

import pytest

from helpers import make_engine, say
from jobs import answers, desk, kit, people, pipeline
from jobs.agent import JobAgent
from jobs.store import Store, job_key

ME = {"name": "Asha Rai", "contact": ["Austin, TX", "asha@x.com"], "school": "State University", "school_short": "SU", "school_nickname": "Blue Heron", "graduates": "June 15, 2035", "opt_start": "January 1, 2099",
      "headline": "recent graduate", "summary": "CS graduate who builds things.",
      "experience": [{"title": "Engineer, Acorn", "dates": "2026", "sub": "Austin", "bullets": ["Wrote docs.", "Built a RAG pipeline over 412 files with Z-9 forms."]}],
      "projects": [{"title": "Bird app", "dates": "2025", "sub": "Java", "bullets": ["Made an app."]}],
      "skills": {"AI": ["LangChain", "RAG", "LLM Evaluation"]}, "education": [{"title": "State University", "dates": "2026", "sub": "B.S."}], "certifications": ["None"],
      "proofs": [{"for": ["RAG"], "text": "a RAG pipeline over 412 files"}, {"for": ["SQL"], "text": "a small reporting tool"}]}
JOB = {"id": "j1", "title": "Applied AI Engineer", "company": "Acme", "location": "Dallas, TX", "description": "Build retrieval-augmented generation in Python.",
       "apply_url": "https://acme.test/1"}


@pytest.fixture(autouse=True)
def mine(tmp_path, monkeypatch):
    (tmp_path / "master.json").write_text(json.dumps(ME), encoding="utf-8")
    monkeypatch.setattr(kit, "RESUMES", tmp_path)
    monkeypatch.setattr(kit, "OUT", tmp_path / "out")


@pytest.mark.parametrize("title, text, why", [
    ("Data Scientist, PhD Early Career", "", "PhD"),
    ("Software Engineer", "Must be a U.S. citizen.", "citizens"),
    ("Software Engineer", "Active Secret security clearance required", "citizens"),
    ("Software Engineer", "We are unable to sponsor visas for this role.", "sponsor"),
    ("Software Engineer", "Must work without the need for visa sponsorship", "sponsor"),
    ("Java Developer", "", "Java"), ("Security Engineer", "", "cyber"), ("Staff Software Engineer", "", "lead"),
    ("Software Engineer", "You will have 4 direct reports.", "lead"), ("Software Engineer Intern", "", "full-time"),
    ("Python Developer", "This is a 6 month contract. W2 only.", "full-time"),
    ("Machine Learning Engineer", "You will fine-tune large models.", "trains"),
    ("Backend Engineer", "Java services. Java 17. Deep Java skill.", "mainly java"),
    ("Support Engineer", "Fluent in German is a must", "German"),
    ("Software Engineer, New Grad", "Graduating between January 2036 and August 2036", "graduation"),
    ("Software Engineer", "Must have graduated by January 2035", "graduation"),
    ("[2036] Software Engineer", "For the class of 2036.", "graduation"),
])
def test_hard_filters_say_why(title, text, why):
    assert why.lower() in pipeline.hard_no({"title": title, "company": "X", "description": text}).lower()


@pytest.mark.parametrize("title, text", [
    ("Applied AI Engineer", "Build RAG agents in Python. Bachelor's required, master's preferred. We sponsor visas."),
    ("Software Engineer, New Grad", "Graduating between January 2035 and June 2036"),
    ("Software Engineer", "Expected graduation by June 2035 or earlier. JavaScript, JavaScript, JavaScript."),
    ("Forward Deployed Engineer", "Work with customers. Evaluate fine-tuned models. Reports to the team lead."),
    ("Backend Engineer", "Open to US citizens and visa holders. Visa sponsorship is available."),
])
def test_good_jobs_get_through(title, text):
    assert pipeline.hard_no({"title": title, "company": "X", "description": text}) == ""


def test_score_prefers_stack_fit_evidence_and_odds():
    strong = pipeline.score({**JOB, "title": "AI Engineer, New Grad", "h1b_approvals_count": 400,
                             "description": "RAG, agents, evals, Python, FastAPI, REST APIs on GCP. $120,000 - $150,000"})
    weak = pipeline.score({**JOB, "title": "Senior Engineer", "description": "7+ years of experience with PHP. $60,000"})
    assert strong["total"] > 85 and weak["total"] < 35 and strong["salary"] == 120000 and "400" in strong["evidence"] and weak["years"] == 7


def test_no_resume_layout_can_say_more_than_the_master():
    known = json.dumps(ME)
    for layout in (2, 3):
        for style, left, _ in kit.content(ME, JOB, layout):
            for part in re.split(r": |, |  \|  ", left) if style in ("skills", "contact") else [left]:
                assert part in known or style == "heading" or part == "RAG (Retrieval-Augmented Generation)", part
    impact = [left for style, left, _ in kit.content(ME, JOB, 3) if style == "bullet"]
    assert impact[0].startswith("Built a RAG")                                    # numbers and keywords first


def test_resumes_are_one_readable_page_and_layout_one_is_your_file(tmp_path):
    import fitz
    for layout in (2, 3):
        with fitz.open(kit.resume(JOB, tmp_path, layout)) as doc:
            text = doc[0].get_text()
            assert len(doc) == 1 and not doc[0].get_images() and text.index("SUMMARY") < text.index("EXPERIENCE") and "asha@x.com" in text
    with pytest.raises(kit.KitError):
        kit.resume(JOB, tmp_path, 1)
    (tmp_path / "master.pdf").write_bytes(b"%PDF mine")
    assert kit.resume(JOB, tmp_path, 1).read_bytes() == b"%PDF mine"


def test_a_letter_that_makes_things_up_is_thrown_away():
    engine, backend, _ = make_engine([say("Dear Acme team, I have 9 years of experience — hire me. " + "word " * 70 + "Asha Rai"), say("Dear Acme team: hi")])
    text = kit.letter(engine.backend, JOB)
    assert text == kit.plain_letter(ME, JOB) and kit.check_letter(text, ME, JOB) == "" and not re.search("[—–:]", text)
    good = "Dear Acme team,\n\n" + "I like building useful things with people. " * 10 + "\n\nThank you,\nAsha Rai"
    engine.backend.script = [say(good)]
    assert kit.letter(engine.backend, JOB) == good


def field(n, label, options=(), required=True, kind="text", value=""):
    return {"id": str(n), "type": kind, "label": label, "options": list(options), "required": required, "value": value}


def test_answers_come_from_you_or_a_named_fact_and_never_from_a_guess():
    bank = answers.Answers(Store(":memory:"))
    bank.remember("Will you require sponsorship?", "Yes")
    bank.remember("I acknowledge the Arbitration Agreement", "Yes", company="Acme")
    fields = [field(1, "Will you now or in the future require visa sponsorship?", ["Yes", "No"]), field(2, "Can you work without sponsorship?", ["Yes", "No"]),
              field(3, "Are you 18+ years of age?", ["Yes", "No"]), field(4, "City"), field(5, "I acknowledge the Arbitration Agreement", ["Yes"]), field(6, "Race", ["East Asian", "White"])]
    engine, backend, _ = make_engine([say(json.dumps({"3": {"value": "Yes", "from": "graduation"}, "4": {"value": "Austin", "from": "city"},
                                                      "2": {"value": "Yes", "from": "city"}, "6": {"value": "Asian", "from": "race"}}))])
    known = answers.choose(engine.backend, bank, fields, {"city": "Austin", "graduation": "2026", "race": "Asian"}, {"company": "Beta", "title": "x"})
    assert known == {"1": "Yes", "4": "Austin"}             # not 2 (the opposite question), not 3, not another company's 5, not 6
    sent = json.loads(backend.calls[0]["messages"][1]["content"])["fields"]
    assert "5" not in [f["id"] for f in sent]               # agreements never reach the model
    assert [q["label"] for q in answers.questions(fields + [field(9, "City ")])][:2] == [fields[0]["label"], fields[1]["label"]]


def test_one_reply_answers_many_questions():
    asked = [{"label": "a", "options": ["Yes", "No"]}, {"label": "b", "options": []}, {"label": "c", "options": ["I don't wish to answer", "Male"]}]
    for text in ("1 yes\n2 10 years\n3 i don't wish to answer", "1. Yes 2. 10 years 3. I don't wish to answer"):
        assert answers.read_reply(text, asked) == {0: "Yes", 1: "10 years", 2: "I don't wish to answer"}
    assert answers.read_reply("2 blue", asked) in ({}, {1: "blue"}) and answers.read_reply("hello", asked) == {}


def test_people_are_real_matches_and_drafts_fit_linkedin():
    rows = [{"url": "https://l/in/a", "lines": ["Ana Li", "• 2nd", "Recruiter at Acme"]}, {"url": "https://l/in/friend", "lines": ["Ana Li", "• 2nd", "Recruiter at Acme", "Sam Roe is a mutual connection"]},
            {"url": "https://l/in/v", "lines": ["Vi Roy", "• 2nd", "Acme | Other College | Volunteer"]},
            {"url": "https://l/in/d", "lines": ["Di Ng", "• 2nd", "Recruiter", "Acme Person is a mutual connection"]},
            {"url": "https://l/in/b", "lines": ["LinkedIn Member", "Acme"]}, {"url": "https://l/in/c", "lines": ["Bo Ek", "Recruiter at Other"]}]
    found = people.read_people([r for r in rows if r["url"] != "https://l/in/v"], "recruiter", "Acme", "State University")
    assert [(p["name"], p["about"], p["url"]) for p in found] == [("Ana Li", "Recruiter at Acme", "https://l/in/a")]
    assert all(p["maybe_alumni"] for p in people.read_people(rows, "alumni", "Acme", "State University"))       # only their profile can prove it
    for role in ("recruiter", "alumni", "hiring manager"):
        assert len(people.draft(ME, JOB, {"name": "Ana Li", "role": role})) <= 300
    source = open(people.__file__, encoding="utf-8").read()
    assert ".click(" not in source and ".fill(" not in source and ".press(" not in source       # it cannot send


def make_agent(feed, read, tmp_path):
    engine, backend, _ = make_engine([])
    sent, files = [], []
    agent = JobAgent(engine, lambda c, t, buttons=(): sent.append((t, buttons)), lambda *a: None, file=lambda c, p, cap="": files.append(p))
    agent._on_page = lambda fn, seconds=60: {"jobs": feed}
    agent._read = lambda job: {**job, **read.get(job["id"], {}), "applied": False}
    agent.live = lambda url: "gone" not in url
    return agent, sent, files


def test_a_hunt_filters_ranks_and_shows_cards_once(tmp_path):
    feed = [{"id": i, "title": t, "company": c} for i, t, c in (
        (1, "AI Engineer", "One"), (2, "Java Developer", "Two"), (3, "Backend Engineer", "Three"), (4, "AI Engineer", "Four"), (5, "AI Engineer (Remote)", "One Inc"))]
    read = {1: {"description": "RAG agents Python", "apply_url": "https://jobs.lever.co/a"}, 3: {"description": "No visa sponsorship.", "apply_url": "https://b.test"},
            4: {"description": "Python", "apply_url": "https://c.test/gone"}}
    agent, sent, files = make_agent(feed, read, tmp_path)
    said = agent.handle(1, "/hunt")
    assert not files                                            # nothing is prepared before Muse has judged
    decide(agent, {"One": ("applicable", "Fits.")})
    cards = [(t, b) for t, b in sent if len(b) == 4]
    assert len(cards) == 1 and "AI Engineer\nOne" in cards[0][0] and [x[0] for x in cards[0][1]] == ["Apply", "Skip", "Edit", "I applied myself"] and len(files) == 2
    for why in ("Java role", "does not sponsor", "closed", "seen before"):
        assert why in said, said
    sent.clear()
    assert "0 passed my rules" in agent.handle(1, "/hunt") and not sent
    agent.store.applied(agent.store.find({"title": "AI Engineer", "company": "One"}))
    agent.handle(1, "/report")
    assert "Applied: AI Engineer at One" in sent[-1][0]


def decide(agent, choices):
    """What Muse's side panel types into the chat."""
    box = agent._box()
    agent.handle(1, "/muse said " + json.dumps({"hunt": box["hunt"], "decisions": [
        {"id": j["id"], "decision": choices[j["company"]][0], "sponsorship": "unknown", "why": choices[j["company"]][1]} for j in box["jobs"] if j["company"] in choices]}))


def test_the_layout_you_pick_is_used_for_the_next_cards(tmp_path):
    feed = [{"id": 1, "title": "AI Engineer", "company": "One"}]
    agent, _, files = make_agent(feed, {1: {"description": "RAG agents Python", "apply_url": "https://jobs.lever.co/a"}}, tmp_path)
    (kit.RESUMES / "master.pdf").write_bytes(b"%PDF my own file")
    agent.handle(1, "/hunt")
    decide(agent, {"One": ("applicable", "x")})
    assert agent.store.jobs("carded")[0]["kit"]["template"] == 3
    agent.handle(1, f"/edit_{agent.store.jobs('carded')[0]['n']} resume 1")
    feed[0].update(id=2, company="Two")
    agent._read = lambda job: {**job, "description": "RAG agents Python", "apply_url": "https://jobs.lever.co/b", "applied": False}
    agent.handle(1, "/hunt")
    decide(agent, {"Two": ("applicable", "x")})
    new = next(j for j in agent.store.jobs("carded") if j["company"] == "Two")
    assert new["kit"]["template"] == 1 and Path(new["kit"]["resume"]).read_bytes() == b"%PDF my own file"


def test_muse_can_drop_a_job_but_never_bring_one_back(tmp_path):
    feed = [{"id": i, "title": "AI Engineer", "company": c} for i, c in enumerate(("One", "Two", "Three"), 1)]
    read = {i: {"description": "RAG agents Python" + (" No visa sponsorship." if i == 3 else ""), "apply_url": "https://jobs.lever.co/a"} for i in (1, 2, 3)}
    agent, sent, _ = make_agent(feed, read, tmp_path)
    said = agent.handle(1, "/hunt")
    decide(agent, {"One": ("skip", "Wants ten years."), "Two": ("applicable", "You built a RAG pipeline."), "Three": ("applicable", "x")})
    assert [j["company"] for j in agent._box()["jobs"]] == ["One", "Two"] and "does not sponsor" in said
    cards = [t for t, b in sent if len(b) == 4]
    assert len(cards) == 1 and "AI Engineer\nTwo" in cards[0] and "Why: You built a RAG pipeline." in cards[0] and "Wants ten years." in sent[-1][0]


def test_the_brain_of_job_work_is_muse_and_without_a_key_the_rules_do_it(monkeypatch, allowed):
    from brain import budget
    from brain.llm import LLMError
    from jobs import muse
    monkeypatch.delenv("META_API_KEY", raising=False)
    with pytest.raises(LLMError):
        muse.mind().chat([])
    assert kit.letter(muse.mind(), JOB) == kit.plain_letter(ME, JOB)
    monkeypatch.setenv("META_API_KEY", "k")
    brain, sent = muse.mind(), []

    class Http:
        def post(self, url, headers=None, json=None, timeout=None):
            sent.append((url, json))
            raise AssertionError
    brain._session = Http()
    monkeypatch.setattr("time.sleep", lambda s: None)
    with pytest.raises(LLMError):
        brain.chat([{"role": "user", "content": "a"}], max_tokens=900)
    url, body = sent[0]
    assert url == "https://api.meta.ai/v1/chat/completions" and body["model"] == "muse-spark-1.3" and body["max_completion_tokens"] == 900 and body["reasoning_effort"] == "low"
    budget.meter()._db.execute("insert into calls(at, day, task, model, usd) values(0, date('now', 'localtime'), 'x', 'm', 0.25)")
    n = len(sent)
    assert answers.choose(brain, answers.Answers(Store(":memory:")), [field(1, "Full name"), field(2, "Why us?")], {"full_name": "Sam"}, JOB) == {"1": "Sam"} and len(sent) == n


def test_an_applied_job_stays_applied_and_comes_back_after_a_week():
    store = Store(":memory:")
    store.applied(JOB)
    store.save({**JOB, "company": "ACME, Inc."}, "carded")
    assert store.find(JOB)["state"] == "applied" and not store.due("2000-01-01") and len(store.due("2999-01-01")) == 1
    assert job_key({"title": "Engineer (NYC)", "company": "The Acme Co"}) == job_key({"title": "engineer", "company": "acme"})


def test_the_cards_page_only_obeys_its_own_buttons(tmp_path):
    store, did = Store(":memory:"), []
    paper = tmp_path / "r.pdf"
    paper.write_bytes(b"%PDF")
    store.save({**JOB, "title": "<script>x</script>", "score": pipeline.score(JOB), "kit": {"resume": str(paper), "letter": str(paper), "letter_text": "hi", "template": 3}}, "carded")
    server = desk.serve(store, did.append, port=0)
    home = server.address_text
    base, token = home.split("/?t=")

    def post(**form):
        try:
            return urllib.request.urlopen(base + "/", urllib.parse.urlencode(form).encode()).status
        except urllib.error.HTTPError as e:
            return e.code
    html = urllib.request.urlopen(home).read().decode()
    assert "&lt;script&gt;" in html and "<script>" not in html
    assert urllib.request.urlopen(f"{base}/file?t={token}&n=1&f=resume").read() == b"%PDF"
    assert post(t="wrong", do="/go_1") == 403 and post(do="/go_1") == 403 and did == []
    post(t=token, do="/go_1"), post(t=token, do="/stop"), post(t=token, do="delete my files"), post(t=token, edit="1", change="resume 2")
    assert did == ["/go_1", "/edit_1 resume 2"]
    other = urllib.request.Request(home, headers={"Host": "evil.test"})
    with pytest.raises(urllib.error.HTTPError):
        urllib.request.urlopen(other)
    server.shutdown()


def test_one_question_can_have_many_answers_and_a_wrong_choice_is_not_saved():
    cities, races = ["New York, NY", "Denver, CO", "Seattle, WA"], ["Asian", "East Asian", "White"]
    assert answers.fit("new york, ny and denver, co", cities, True) == "New York, NY; Denver, CO"
    assert answers.fit("Seattle", cities, True) == "Seattle, WA" and answers.fit("East Asian", races, True) == "East Asian"
    assert answers.fit("Paris", cities, True) == ""
    assert answers.read_reply("1 paris\n2 yes", [{"label": "a", "options": cities, "many": True}, {"label": "b", "options": ["Yes", "No"]}]) == {1: "Yes"}


def test_plain_facts_never_wait_for_the_model():
    engine, _, _ = make_engine([say("{}")])
    fields = [field(1, "Full name✱"), field(2, "Date"), field(3, "Current location ✱"), field(4, "Why us?"),
              field(5, "Are you legally authorized to work in the country for which you are applying?", ["Yes", "No"])]
    facts = {"full_name": "Sam Lee", "today": "12/19/2026", "location": "Austin", "authorized_to_work_us": "Yes"}
    bank = answers.Answers(Store(":memory:"))
    assert answers.choose(engine.backend, bank, fields, facts, {"company": "A", "location": "Seattle, WA"}) == {
        "1": "Sam Lee", "2": "12/19/2026", "3": "Austin", "5": "Yes"}
    assert answers.plain(fields[4], facts, {"location": "Toronto, Ontario"}) == ""


@pytest.mark.parametrize("line, why", [
    ("I am available full time from June 15, 2035.", "January 1, 2099"), ("I can start immediately.", "January 1, 2099"),
    ("I am available from January 2, 2099.", "January 1, 2099"), ("I am a CS senior.", "graduated"), ("I am graduating in June 2035.", "graduated"),
    ("I graduate in June 2035.", "graduated"), ("I am available full time from January 1, 2099.", ""), ("I graduated in June 2035.", ""),
])
def test_only_the_real_start_date_is_ever_written(line, why):
    assert why in kit.out_of_date(line, ME) and bool(why) == bool(kit.out_of_date(line, ME))
    letter = kit.plain_letter(ME, JOB)
    assert "available full time from January 1, 2099" in letter
    assert bool(why) == bool(kit.check_letter(letter.replace("Thank you", f"{line} Thank you"), ME, JOB))


def test_no_source_still_dates_availability_by_graduation():
    code = {p.name: p.read_text(encoding="utf-8") for folder in ("jobs", "remote") for p in (Path(kit.__file__).parent.parent / folder).glob("*.py")}
    assert len(code) > 10
    for name, text in code.items():
        assert not re.search(r"(graduating|graduates|available[^\n]{0,20} from)(?: in)? \{(?:me|p)\['graduates'\]\}", text, re.I), name
