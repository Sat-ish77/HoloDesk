"""Reminders, mail and calendar alerts, the daily ping, and coming back online."""
import time
from datetime import datetime, timedelta

import pytest

from brain.tools import reminders
from brain.tools.registry import ToolError
from service import alerts
from test_remote import make_bridge

FEED = ('<feed><title>Gmail - Inbox for me@example.com</title>'
        '<entry><title>Interview &amp; next steps</title><id>m2</id><author><name>Ana</name><email>a@x.com</email></author></entry>'
        '<entry><title>Old news</title><id>m1</id><author><name>Bob</name><email>b@x.com</email></author></entry></feed>')
AGENDA = ('<div class="date">Tue Dec 22, 2026</div><table><tr><td class="event-time">1:56pm</td><td><div class="event-summary">'
          '<a><span class="event-summary">Dentist</span></a></div></td></tr><tr><td class="event-time"></td><td>'
          '<span class="event-summary">All day thing</span></td></tr></table></div> '
          '<div class="date">Thu Dec 24, 2026</div><td class="event-time">9am</td><span class="event-summary">Call</span>')


@pytest.fixture
def rig(tmp_path, monkeypatch):
    monkeypatch.setattr(reminders, "FILE", tmp_path / "reminders.json")
    sent, answer = [], {"mail": [], "events": []}
    return alerts.Alerts(sent.append, google=lambda: answer, state=tmp_path / "alerts.json", ping_hour=99), sent, answer


def test_parsers():
    assert alerts.parse_mail(FEED)[0] == {"id": "m2", "sender": "Ana", "subject": "Interview & next steps"}
    assert alerts.parse_agenda(AGENDA) == [{"at": datetime(2026, 12, 22, 13, 56), "title": "Dentist"},
                                           {"at": datetime(2026, 12, 24, 9, 0), "title": "Call"}]


def test_a_reminder_is_sent_once_when_due(rig):
    a, sent, _ = rig
    assert reminders.remind_me({"text": "call the bank", "in_minutes": 10}, None)["ok"]
    a.tick(datetime.now())
    assert sent == []
    a.tick(datetime.now() + timedelta(minutes=11))
    a.tick(datetime.now() + timedelta(minutes=12))
    assert sent == ["⏰ call the bank"]
    with pytest.raises(ToolError):
        reminders.remind_me({"text": "x", "at": "2020-01-01 10:00"}, None)


def test_only_mail_that_arrives_later_is_news(rig):
    a, sent, answer = rig
    old, new = {"id": "m1", "sender": "Bob", "subject": "Old"}, {"id": "m2", "sender": "Ana", "subject": "Interview"}
    for rows in ([old], [new, old], [new, old], [old]):
        answer["mail"], a._next_google = rows, 0
        a.tick(datetime.now())
    assert sent == ["📧 New mail\n• Ana: Interview"]


def test_an_event_is_announced_once_before_it_starts(rig):
    a, sent, answer = rig
    now = datetime(2026, 12, 22, 13, 0)
    answer["events"] = [{"at": datetime(2026, 12, 22, 13, 56), "title": "Dentist"}]
    for minutes in (0, 45, 46, 70):
        a.tick(now + timedelta(minutes=minutes))
    assert sent == ["📅 13:56: Dentist"]


def test_one_ping_a_day(rig):
    a, sent, _ = rig
    a.ping_hour = 9
    for hour in (8, 9, 10):
        a.tick(datetime(2026, 12, 22, hour))
    assert len(sent) == 1 and "Daemon up" in sent[0]


def test_greeting_waits_for_the_network_and_an_outage_is_reported():
    bridge, http, _, _ = make_bridge([])
    bridge.greeting = "online"
    bridge._reachable()
    bridge._reachable()
    assert http.messages() == ["online"]
    bridge._last_ok = time.time() - 600
    bridge._reachable()
    assert "unreachable for 10 min" in http.messages()[-1]
