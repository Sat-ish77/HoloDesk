"""The Twilio phone channel against a fake Twilio. No real call is placed here."""

import re
import time
from types import SimpleNamespace

from remote.phone import CallSchedule, TwilioPhone
from tests.helpers import call, make_engine, say

HOLD = "https://handler.twilio.com/twiml/EHhold"


class Resp:
    def __init__(self, data=None, status=200, content=b""):
        self._data, self.status_code, self.content, self.text = data or {}, status, content, str(data)

    def json(self):
        return self._data


class FakeTwilio:
    """One call. `speech` holds what the user says each time the call records."""

    def __init__(self, speech, hang_up_after=None):
        self.speech, self.hang_up_after = list(speech), hang_up_after
        self.said, self.requests, self.recordings, self.deleted = [], [], [], []
        self.status, self.to = "in-progress", None

    def _play(self, twiml):
        self.said.append(" ".join(re.findall(r"<Say[^>]*>(.*?)</Say>", twiml)[:1]))
        if "<Hangup/>" in twiml and "<Record" not in twiml:
            self.status = "completed"
        elif self.hang_up_after is not None and len(self.said) > self.hang_up_after:
            self.status = "completed"
        elif self.speech:
            self.recordings.append({"sid": f"RE{len(self.recordings)}", "status": "completed",
                                    "date_created": f"{len(self.recordings):03d}", "words": self.speech.pop(0)})

    def request(self, method, url, data=None, auth=None, timeout=None):
        self.requests.append((method, url, data))
        assert auth == ("ACme", "secret")
        tail = url.split("/Accounts/ACme/")[1]
        if method == "POST" and tail == "Calls.json":
            self.to = data["To"]
            self._play(data["Twiml"])
            return Resp({"sid": "CA1"})
        if method == "POST" and tail == "Calls/CA1.json":
            if self.status == "completed":
                return Resp({"message": "Call is not in-progress"}, status=400)
            self._play(data["Twiml"])
            return Resp({"sid": "CA1"})
        if method == "GET" and tail == "Calls/CA1.json":
            return Resp({"status": self.status})
        if method == "GET" and tail == "Calls/CA1/Recordings.json":
            return Resp({"recordings": [r for r in self.recordings if r["sid"] not in self.deleted]})
        if method == "GET" and tail.startswith("Recordings/") and tail.endswith(".wav"):
            return Resp(content=tail.split("/")[1][:-4].encode())
        if method == "DELETE" and tail.startswith("Recordings/"):
            self.deleted.append(tail.split("/")[1][:-5])
            return Resp(status=204)
        raise AssertionError(f"unexpected {method} {tail}")


class FakeSTT:
    ready = True

    def __init__(self, twilio):
        self.twilio = twilio

    def transcribe(self, audio, filename="audio.wav"):
        sid = audio.decode()
        return {"text": next(r["words"] for r in self.twilio.recordings if r["sid"] == sid)}


def phone_for(script, speech, **kw):
    engine, backend, log = make_engine(script)
    twilio = FakeTwilio(speech, **kw)
    phone = TwilioPhone(engine, "ACme", "secret", "+15550001111", "+15552223333", HOLD,
                        stt=FakeSTT(twilio), session=twilio, poll_sec=0)
    return phone, twilio, backend, log


def test_a_call_briefs_takes_an_instruction_and_ends_on_goodbye():
    phone, twilio, backend, log = phone_for(
        [say("Your OS assignment is due tonight. What should I do?"),
         call("open_app", name="notepad"), say("Notepad is open.")],
        ["open notepad", "okay bye"])
    out = phone.call()
    assert out == {"ok": True, "status": "goodbye", "turns": 2}
    assert twilio.to == "+15552223333"
    assert twilio.said == ["Your OS assignment is due tonight. What should I do?", "Notepad is open.", "Okay. Talk soon."]
    assert log == [("open_app", {"name": "notepad"})]
    assert twilio.deleted == ["RE0", "RE1"]                    # recordings do not stay on Twilio
    assert "phone call" in backend.calls[0]["messages"][0]["content"]   # the phone style reached the model


def test_every_listening_turn_records_with_the_absolute_hold_url():
    phone, twilio, *_ = phone_for([say("hello")], ["bye"])
    phone.call(opening="Hi, it's me.")
    first = twilio.requests[0][2]["Twiml"]
    assert "Hi, it's me." in first and f'<Record action="{HOLD}"' in first


def test_text_is_escaped_so_it_cannot_break_the_twiml():
    phone, *_ = phone_for([], [])
    assert "<Say>a &lt;b&gt; &amp; c</Say>" in phone.twiml("a <b> & c")


def test_a_dangerous_step_waits_for_yes_on_the_call():
    phone, twilio, _, log = phone_for(
        [call("delete_path", path="C:/old.txt"), say("Deleted old.txt.")],
        ["delete old dot txt", "yes", "bye"])
    phone.call(opening="What do you need?")
    assert "delete C:/old.txt" in twilio.said[1] and log == [("delete_path", {"path": "C:/old.txt"})]
    assert twilio.said[2] == "Deleted old.txt."


def test_the_user_hanging_up_ends_the_loop():
    phone, twilio, *_ = phone_for([say("Done.")], ["do a thing"], hang_up_after=1)
    assert phone.call(opening="Hi.")["status"] in ("completed", "hung up")


def test_a_failed_dial_is_reported_not_raised():
    phone, twilio, *_ = phone_for([], [])
    twilio.request = lambda *a, **k: Resp({"message": "unverified number"}, status=400)
    out = phone.call(opening="Hi.")
    assert out["ok"] is False and "400" in out["error"]


def test_from_env_needs_every_setting(monkeypatch):
    for key in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM", "TWILIO_TO"):
        monkeypatch.setenv(key, "x")
    monkeypatch.delenv("TWILIO_HOLD_URL", raising=False)
    assert TwilioPhone.from_env(None) is None
    monkeypatch.setenv("TWILIO_HOLD_URL", HOLD)
    assert TwilioPhone.from_env(None).hold_url == HOLD


def test_the_call_me_tool_reports_when_calls_are_not_set_up():
    from brain.tools.knowledge import call_me
    from brain.tools.registry import ToolContext
    ctx = ToolContext(source="telegram", engine=SimpleNamespace(phone=None))
    assert "not set up" in call_me({}, ctx)["error"]
    rang = []
    ctx.engine.phone = SimpleNamespace(call_async=lambda opening: rang.append(opening) or True)
    assert call_me({"say": "Build finished."}, ctx)["ok"] and rang == ["Build finished."]


def test_the_schedule_rings_once_per_listed_minute():
    now = {"t": time.struct_time((2026, 11, 16, 8, 30, 0, 0, 320, 0))}
    plan = CallSchedule(phone=None, times="8:30, 20:00, nonsense", clock=lambda: now["t"])
    assert plan.times == {"08:30", "20:00"}
    assert plan.due() and not plan.due()
    now["t"] = time.struct_time((2026, 11, 16, 8, 31, 0, 0, 320, 0))
    assert not plan.due()
