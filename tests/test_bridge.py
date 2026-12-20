"""The bridge to Muse: what leaves the laptop, what is believed, and that nothing goes without a yes.
Muse is a pretend page here: no model is called and nothing can leave."""
import json
import os
import time

import pytest

from helpers import make_engine, say
from jobs import bridge, kit
from jobs.agent import JobAgent
from remote.job_apply import ApplyError
from test_jobs import ME
from test_outreach import pretend

FEED = [("1", "Good", "https://jobs.lever.co/good/1", "supported"), ("2", "Board", "https://www.adzuna.com/x/2", "blocked"), ("3", "Late", "https://boards.greenhouse.io/late/3", "supported"),
        ("4", "Novisa", "https://jobs.ashbyhq.com/novisa/4", "supported"), ("5", "Quiet", "https://jobs.lever.co/quiet/5", "supported")]
SAID = [("1", "applicable", "likely"), ("2", "applicable", "offers"), ("3", "skip", "unknown"), ("4", "applicable", "no"), ("99", "applicable", "offers")]
DECISIONS = [{"id": i, "decision": d, "sponsorship": s, "why": f"Reason {i}."} for i, d, s in SAID]
# Enter sends the box and answers for the hunt named in it, like a chat does.
CHAT = """<textarea aria-label="Ask Meta AI"></textarea><main></main><script>document.querySelector('textarea').onkeydown = e => { if (e.key != 'Enter') return; e.preventDefault();
 const q = e.target.value; e.target.value = ''; fetch('/sent', {method: 'POST', body: q}); const hunt = q.match(/hunt set to "(\\w+)"/)[1];
 document.querySelector('main').innerText = q; if (!window.silent) document.querySelector('main').insertAdjacentHTML('beforeend', '<pre>' + JSON.stringify({hunt, decisions: DECISIONS}) + '</pre>'); }</script>""".replace("DECISIONS", json.dumps(DECISIONS))


@pytest.fixture(autouse=True)
def mine(tmp_path, monkeypatch):
    (tmp_path / "master.json").write_text(json.dumps(ME), encoding="utf-8")
    monkeypatch.setattr(kit, "RESUMES", tmp_path)
    monkeypatch.setattr(kit, "OUT", tmp_path / "out")


@pytest.fixture
def hunted(chromium):
    """A hunt that ended with the text in Muse's box."""
    context, page, posted = pretend(chromium, CHAT)
    sent = []
    agent = JobAgent(make_engine([])[0], lambda c, t, buttons=(): sent.append((t, [b[0] for b in buttons])), lambda *a: None, file=lambda *a: None)
    agent._in_tab = lambda fn, seconds=60: {"jobs": [{"id": i, "title": "AI Engineer", "company": c, "apply_url": url, "autofill": fill} for i, c, url, fill in FEED]}
    agent._on_page = lambda fn, seconds=60: fn(page)
    agent._read = lambda job: {**job, "description": "RAG agents in Python. Mail jobs@x.test, token: abcd1234", "applied": False}
    agent.live = lambda url: True
    agent.said = agent.handle(1, "/hunt")
    yield agent, sent, posted, context
    context.close()


def cards(sent):
    return [t for t, b in sent if "Apply" in b]


def test_a_hunt_pastes_into_muse_and_sends_nothing_until_you_say_so(hunted):
    agent, sent, posted, context = hunted
    box = json.loads((bridge.DIR / "inbox.json").read_text(encoding="utf-8"))
    assert [j["id"] for j in box["jobs"] if not j["direct_form"]] == ["2"] and "5 go to Muse" in agent.said
    tab = next(t for t in context.pages if "meta.ai" in t.url)
    assert box["hunt"] in tab.locator("textarea").input_value()
    assert posted == [] and not cards(sent) and sent[-1][1] == ["Ask Muse", "Read its answer", "Use the API, about 1 cent"]
    agent.handle(1, "/muse read")
    assert "no decision" in sent[-1][0] and posted == [] and agent.engine.backend.calls == []


def test_only_applicable_jobs_on_the_employers_form_become_cards(hunted):
    agent, sent, posted, _ = hunted
    agent.handle(1, "/muse ask")
    assert len(posted) == 1 and [t.split("\n")[1].split()[0] for t in cards(sent)] == ["Good"]
    assert "Reason 1." in cards(sent)[0] and "likely" in cards(sent)[0]
    log = {r["company"]: r["result"] for r in map(json.loads, (bridge.DIR / "log.jsonl").read_text(encoding="utf-8").splitlines())}
    assert log["Good"] == "card" and "Adzuna is an aggregator" in log["Board"] and log["Late"].startswith("skip") and log["Novisa"].startswith("no sponsorship") and "no answer" in log["Quiet"]
    assert "Adzuna is an aggregator" in sent[-1][0]
    out = json.loads((bridge.DIR / "outbox.json").read_text(encoding="utf-8"))
    assert out["by"] == "Muse's page" and "99" not in [d["id"] for d in out["decisions"]]
    agent.handle(1, "/muse ask")                                        # a second tap sends nothing and makes no second card
    assert len(posted) == 1 and len(cards(sent)) == 1 and "nothing to decide" in sent[-1][0]


def test_a_second_yes_while_muse_is_writing_only_reads(hunted, monkeypatch):
    agent, sent, posted, context = hunted
    monkeypatch.setattr(bridge, "ANSWER_SEC", 0)
    tab = next(t for t in context.pages if "meta.ai" in t.url)
    tab.evaluate("window.silent = true")
    agent.handle(1, "/muse ask"), agent.handle(1, "/muse ask")
    assert len(posted) == 1 and not cards(sent) and "no decision" in sent[-1][0]


def test_a_saved_file_is_read_by_itself_and_only_for_this_hunt(hunted):
    agent, sent, posted, _ = hunted
    hunt = agent.store.note("bridge")["hunt"]
    bridge.DOWNLOADS.mkdir()
    file = bridge.DOWNLOADS / "outbox (1).json"
    file.write_text(json.dumps({"hunt": "another", "decisions": DECISIONS}), encoding="utf-8")
    assert bridge.arrived(agent.store) == ""
    file.write_text(json.dumps({"hunt": hunt, "decisions": DECISIONS}), encoding="utf-8")
    os.utime(file, (time.time() + 5,) * 2)
    assert bridge.arrived(agent.store) == hunt
    agent.handle(1, "/muse read")
    assert len(cards(sent)) == 1 and posted == [] and bridge.arrived(agent.store) == ""


def test_the_api_is_only_used_when_asked_and_stays_under_the_caps(hunted):
    agent, sent, posted, _ = hunted
    agent.handle(1, "/muse api")                                        # no money or no key: nothing is decided
    assert not cards(sent) and "/cost" in sent[-1][0]
    agent.mind = make_engine([say(json.dumps({"jobs": [{"id": i, "fit": 90, "keep": True, "why": "Fits."} for i in "12"]}))])[1]
    agent.handle(1, "/muse api")
    assert [t.split("\n")[1].split()[0] for t in cards(sent)] == ["Good"] and posted == []


def test_muse_gets_no_secret_and_no_contact(hunted, monkeypatch):
    agent, *_ = hunted
    box = agent._box()
    text = bridge.question(box)
    assert "Asha" not in text and "asha@x.com" not in text and "abcd1234" not in text and "lever.co" not in text
    box["jobs"][0]["posting"] = "see 123456:made-up-bot-value"
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123456:made-up-bot-value")
    with pytest.raises(ApplyError, match="TELEGRAM_BOT_TOKEN") as e:
        bridge.question(box)
    assert "made-up" not in str(e.value)


def test_an_answer_is_read_from_messy_text_and_junk_is_ignored():
    box = {"hunt": "ab12", "jobs": [{"id": "1"}, {"id": "2"}]}
    good = '{"hunt": "ab12", "decisions": [{"id": 1, "decision": "applicable", "why": "a\nb"}, {"id": "2", "decision": "SUBMIT NOW"}, "x"]}'
    want = {"1": {"decision": "applicable", "sponsorship": "unknown", "why": "a b"}}
    assert bridge.decision("Sure {here} you go:\n```json\n" + good + "\n```", box) == want
    assert bridge.decision(good.replace('"', "”"), box) == want
    assert bridge.decision(good.replace("ab12", "zz"), box) == {} and bridge.decision(bridge._ASK % "ab12" + json.dumps(box), box) == {} and bridge.decision("", box) == {}


def test_the_address_decides_what_is_direct():
    for url, direct in (("https://job-boards.greenhouse.io/a/1", True), ("https://jobs.lever.co/a", True), ("https://www.linkedin.com/jobs/1", False), ("https://uk.indeed.com/1", False),
                        ("https://lever.co.evil.test/a", False), ("", False)):
        assert (bridge.by_hand({"apply_url": url}) == "") is direct, url
    assert "aggregator" in bridge.by_hand({"apply_url": "https://www.adzuna.co.uk/1", "autofill": "supported"})
    assert bridge.by_hand({"apply_url": "https://talent.acme.com/1", "autofill": "supported"}) == ""
