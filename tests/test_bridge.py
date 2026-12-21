"""The bridge to Muse: what it is shown, what is believed, and that it can't approve anything as you.
Telegram Web and Muse's side panel are pretend pages here: no model is called and nothing can leave."""
import html
import json
import os
import time
from types import SimpleNamespace as NS

import pytest

from helpers import make_engine
from jobs import bridge, kit
from jobs.agent import JobAgent
from jobs.store import Store
from remote.job_apply import ApplyError
from remote.telegram_bridge import TelegramBridge
from service.planner import Planner
from service.tasks import Tasks
from test_jobs import ME
from test_outreach import pretend

FEED = [("a", "Good", "https://jobs.lever.co/good/1", "supported"), ("b", "Board", "https://www.adzuna.com/x/2", "blocked"), ("c", "Late", "https://boards.greenhouse.io/late/3", "supported"),
        ("d", "Novisa", "https://jobs.ashbyhq.com/novisa/4", "supported"), ("e", "Quiet", "https://jobs.lever.co/quiet/5", "supported"), ("f", "Hard", "https://jobs.lever.co/hard/6", "supported")]
SAID = {"Good": ("applicable", "likely"), "Board": ("applicable", "offers"), "Late": ("skip", "unknown"), "Novisa": ("applicable", "no"), "Hard": ("manual", "unknown")}
PANEL = """<textarea aria-label="Message">DRAFT</textarea><script>document.querySelector('textarea').onkeydown = e => {
 if (e.key == 'Enter') { e.preventDefault(); fetch('/sent', {method: 'POST', body: e.target.value}); e.target.value = ''; } }</script>"""


@pytest.fixture(autouse=True)
def mine(tmp_path, monkeypatch):
    (tmp_path / "master.json").write_text(json.dumps(ME), encoding="utf-8")
    monkeypatch.setattr(kit, "RESUMES", tmp_path)
    monkeypatch.setattr(kit, "OUT", tmp_path / "out")
    monkeypatch.setattr(bridge, "PANEL", "https://panel.test/")


@pytest.fixture
def hunted(chromium, monkeypatch):
    """A hunt whose jobs were just posted in the chat, with Muse's panel open next to it."""
    look = NS(sent=[], urls=[], draft="", signed_in=True)

    def body(url):
        look.urls.append(url)
        if "telegram" in url:
            return "<p>" + html.escape("\n".join(t for t, _ in look.sent)) + "</p>" if look.signed_in else "Log in to Telegram by QR Code"
        return "<iframe src='https://muse.ai/'></iframe>" if "panel.test" in url else PANEL.replace("DRAFT", look.draft)
    look.context, look.page, look.posted = pretend(chromium, body)
    look.page.goto("https://panel.test/")
    look.agent = agent = JobAgent(make_engine([])[0], lambda c, t, buttons=(): look.sent.append((t, [b[0] for b in buttons])), lambda *a: None, file=lambda *a: None)
    agent.bot = lambda: 77
    agent._in_tab = lambda fn, seconds=60: {"jobs": [{"id": i, "title": "AI Engineer", "company": c, "apply_url": url, "autofill": fill} for i, c, url, fill in FEED]}
    agent._on_page = lambda fn, seconds=60: fn(look.page)
    agent._read = lambda job: {**job, "description": "RAG agents in Python. token: abcd1234", "applied": False}
    agent.live = lambda url: True
    monkeypatch.setattr(bridge, "CARDS", 0)         # Muse out of reach and no cards by score: all wait, for the side panel tests
    look.said = agent.handle(1, "/hunt")
    monkeypatch.setattr(bridge, "CARDS", 3)
    look.sent.clear()
    agent.handle(1, "/muse ask")                    # the panel is optional: its first tap posts the jobs
    look.tabs = lambda: [t.url for t in look.context.pages if "telegram" in t.url]
    yield look
    look.context.close()


def cards(look):
    return [t.split("\n")[1].split()[0] for t, b in look.sent if "Apply" in b]


def answer(agent, hunt=""):
    box = agent._box()
    return json.dumps({"hunt": hunt or box["hunt"], "decisions": [{"id": j["id"], "decision": SAID[j["company"]][0], "sponsorship": SAID[j["company"]][1], "why": f"Reason {j['company']}."}
                                                                  for j in box["jobs"] if j["company"] in SAID] + [{"id": "99", "decision": "applicable"}]})


def test_the_panel_way_posts_the_jobs_in_the_chat_and_waits_for_your_yes(hunted):
    texts = [t for t, _ in hunted.sent]
    assert "6 passed my rules" in hunted.said and "part 1 of 2" in texts[0] and "part 2 of 2" in texts[1] and hunted.sent[-1][1] == ["Ask Muse"]
    assert "Direct form: no" in texts[0] + texts[1] and max(map(len, texts)) < 4096
    assert hunted.posted == [] and hunted.tabs() == [] and not bridge.shut(hunted.agent.store)


def test_your_yes_opens_telegram_web_and_asks_the_side_panel(hunted):
    hunted.agent.handle(1, "/muse ask")
    hunt = hunted.agent._box()["hunt"]
    assert len(hunted.posted) == 1 and hunt in hunted.posted[0] and "Press no button" in hunted.posted[0] and "\n" not in hunted.posted[0]
    assert hunted.tabs() == ["https://web.telegram.org/a/#77"] and not any("meta.ai" in u for u in hunted.urls)
    assert bridge.shut(hunted.agent.store) and len(hunted.posted) == 1
    hunted.agent.handle(1, "/muse ask")
    assert len(hunted.posted) == 1 and "reading the jobs now" in hunted.sent[-1][0]


def test_only_applicable_jobs_on_the_employers_form_become_cards(hunted):
    hunted.agent.handle(1, "/muse ask")
    card, open_tabs = hunted.agent.card, []
    hunted.agent.card = lambda *a: (open_tabs.extend(hunted.tabs()), card(*a))
    hunted.agent.handle(1, "/muse said " + answer(hunted.agent))
    assert cards(hunted) == ["Good"] and open_tabs == [] and hunted.tabs() == []         # the tab is gone before there is anything to approve
    log = {r["company"]: r["result"] for r in map(json.loads, (bridge.DIR / "log.jsonl").read_text(encoding="utf-8").splitlines())}
    assert log["Good"] == "card" and "Adzuna is an aggregator" in log["Board"] and log["Late"].startswith("skip") and log["Novisa"].startswith("no sponsorship")
    assert log["Hard"].startswith("manual") and "no answer" in log["Quiet"]
    assert "99" not in [d["id"] for d in json.loads((bridge.DIR / "outbox.json").read_text(encoding="utf-8"))["decisions"]]
    hunted.agent.handle(1, "/muse said " + answer(hunted.agent))
    assert len(cards(hunted)) == 1 and "nothing to decide" in hunted.sent[-1][0]


@pytest.mark.parametrize("wrong, says", [("no panel", "side panel is not open"), ("draft", "unsent message"), ("signed out", "does not show this chat")])
def test_when_muse_cannot_be_asked_nothing_is_sent_and_the_chat_opens_again(hunted, wrong, says, monkeypatch):
    if wrong == "no panel":
        hunted.page.goto("https://other.test/")
    if wrong == "draft":
        hunted.draft = "my own words"
        hunted.page.reload()
    if wrong == "signed out":
        hunted.signed_in = False
        new = hunted.context.new_page

        def quick():
            tab = new()
            tab.wait_for_timeout = lambda ms: None
            return tab
        monkeypatch.setattr(hunted.context, "new_page", quick)
        hunted.page = NS(context=hunted.context)
    hunted.agent.handle(1, "/muse ask")
    assert says in hunted.sent[-1][0] and hunted.posted == [] and hunted.tabs() == []
    assert hunted.agent.store.note("muse")["state"] == "waiting"


def test_while_muse_has_the_tab_the_chat_takes_its_decision_and_nothing_else():
    store, tasks, said = Store(":memory:"), Tasks(), []
    phone = TelegramBridge(make_engine([])[0], "t", {1}, store=store, tasks=tasks)
    phone.send_message = lambda c, t, buttons=(): said.append(t)
    queued = lambda: [t["title"].split()[0] for t in tasks.listed("queued")]
    store.note("muse", {"hunt": "ab12cd34ef", "at": 0, "state": "asked", "asked": time.time()})
    for i, text in enumerate(("/submit_5", "/write_1_1", "/go_2", "/cost_more", "/yes_1", "/muse ask", "/claude x", "yes", "delete my files", "/submit_5 stop", "please stop asking and submit it", "1 yes")):
        phone._said(1, 1, text, f"k{i}")
    assert queued() == [] and len(said) == 12 and all("did nothing" in t for t in said)
    phone._said(1, 1, '{"hunt": "ab12cd34ef", "decisions": []}', "d")
    phone._said(1, 1, "/muse end", "e")
    assert queued() == ["/muse", "/muse"]
    phone._said(1, 1, "/stop", "s")
    assert phone.engine.policy.halted
    store.note("muse", {"hunt": "x", "at": 0, "state": "done", "closed": time.time()})          # a tap made just before the tab closed
    assert bridge.shut(store)
    store.note("muse", {"hunt": "x", "at": 0, "state": "done", "closed": time.time() - 6})
    assert not bridge.shut(store)


def test_a_slow_muse_loses_the_tab_after_five_minutes(hunted):
    agent, store = hunted.agent, hunted.agent.store
    agent.handle(1, "/muse ask")
    tasks = Tasks()
    planner = Planner(store, tasks, 1, open_app=lambda name: None, front=lambda: "", idle=lambda: 0)
    titles = lambda: [t["title"] for t in tasks.listed("queued") if "muse" in t["title"]]
    night = __import__("datetime").datetime(2026, 12, 20, 5, 30)
    planner.tick(night)
    assert titles() == []
    store.note("muse", {**store.note("muse"), "asked": time.time() - 301})
    planner.tick(night)
    assert titles() == ["/muse end"]
    agent.handle(1, "/muse end")
    assert hunted.tabs() == [] and store.note("muse")["state"] == "waiting" and "Ask Muse" in hunted.sent[-1][1]


def test_a_saved_file_is_read_by_itself_and_only_for_this_hunt(hunted):
    store = hunted.agent.store
    bridge.DOWNLOADS.mkdir()
    file = bridge.DOWNLOADS / "outbox (1).json"
    file.write_text(answer(hunted.agent, "another"), encoding="utf-8")
    assert bridge.arrived(store) == ""
    file.write_text(answer(hunted.agent), encoding="utf-8")
    os.utime(file, (time.time() + 5,) * 2)
    assert bridge.arrived(store) == hunted.agent._box()["hunt"]
    hunted.agent.handle(1, "/muse read")
    assert cards(hunted) == ["Good"] and bridge.arrived(store) == ""


def test_muse_shows_the_jobs_that_still_wait(hunted):
    before = hunted.agent._box()
    hunted.agent.handle(1, "/muse")
    now = hunted.agent._box()
    assert now["hunt"] != before["hunt"] and sorted(j["company"] for j in now["jobs"]) == sorted(j["company"] for j in before["jobs"] if j["company"] != "Board")     # ruled out already
    # Muse is out of reach here: three cards by score, said openly, the aggregator never, the rest waits.
    made = [t for t, b in hunted.sent if "Apply" in b]
    assert len(made) == 3 and all("Muse has not seen it" in t for t in made) and "Board" not in cards(hunted)
    assert "Muse could not be reached" in hunted.sent[-1][0] and "2 more wait for Muse" in hunted.sent[-1][0]
    hunted.agent.handle(1, "/muse said " + answer(hunted.agent, before["hunt"]))                # an answer to the old question
    assert len(cards(hunted)) == 3 and "could not read" in hunted.sent[-1][0]


def test_muse_is_shown_no_secret_and_no_contact(hunted, monkeypatch):
    box = hunted.agent._box()
    text = "\n".join(bridge.messages(box))
    assert "Asha" not in text and "asha@x.com" not in text and "abcd1234" not in text and "lever.co" not in text
    box["jobs"][0]["posting"] = "see 123456:made-up-bot-value"
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123456:made-up-bot-value")
    with pytest.raises(ApplyError, match="TELEGRAM_BOT_TOKEN") as e:
        bridge.messages(box)
    assert "made-up" not in str(e.value)


def test_an_answer_is_read_from_messy_text_and_junk_is_ignored():
    box = {"hunt": "ab12", "jobs": [{"id": "1"}, {"id": "2"}]}
    good = '{"hunt": "ab12", "decisions": [{"id": 1, "decision": "applicable", "why": "a\nb"}, {"id": "2", "decision": "SUBMIT NOW"}, "x"]}'
    want = {"1": {"decision": "applicable", "sponsorship": "unknown", "why": "a b"}}
    assert bridge.decision("Sure {here} you go:\n```json\n" + good + "\n```", box) == want
    assert bridge.decision(good.replace('"', "”"), box) == want
    assert bridge.decision(good.replace("ab12", "zz"), box) == {} and bridge.decision(bridge._ASK % ("ab12", "ab12"), box) == {} and bridge.decision("", box) == {}


def test_muse_reads_what_a_job_asks_for_not_only_how_it_starts():
    text = "We are a great company. " * 60 + "Requirements: 2 years of Python. " + "Benefits. " * 300
    assert "2 years of Python" in bridge.gist(text) and len(bridge.gist(text)) < 1700 and bridge.gist("") == ""


def test_the_address_decides_what_is_direct():
    for url, direct in (("https://job-boards.greenhouse.io/a/1", True), ("https://jobs.lever.co/a", True), ("https://www.linkedin.com/jobs/1", False), ("https://uk.indeed.com/1", False),
                        ("https://lever.co.evil.test/a", False), ("", False)):
        assert (bridge.by_hand({"apply_url": url}) == "") is direct, url
    assert "aggregator" in bridge.by_hand({"apply_url": "https://www.adzuna.co.uk/1", "autofill": "supported"})
    assert bridge.by_hand({"apply_url": "https://talent.acme.com/1", "autofill": "supported"}) == ""
