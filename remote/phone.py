"""
Phone calls through Twilio: HoloDesk rings the user, briefs them, and takes
instructions on the call.

Outbound only, like the Telegram bridge: the laptop makes requests to Twilio
and nothing on it is reachable from the internet. It only ever dials one
number, TWILIO_TO, so whoever answers is the user.

One turn of the conversation:
  1. The call's TwiML says the text, then <Record>s until the user stops talking.
  2. Twilio then fetches TWILIO_HOLD_URL, a TwiML Bin that says "one moment"
     and pauses. (<Record> on a call driven by inline TwiML must have an
     absolute action URL; the Bin is the smallest thing that satisfies it.)
  3. This code sees the new recording, downloads and deletes it, transcribes it
     with HoloDesk's own speech-to-text (so Nepali is understood), gives the
     words to the engine as source "phone", and updates the live call with the
     answer and the next <Record>.

Expect 6 to 15 seconds between the end of your sentence and the answer.
Written from Twilio's REST documentation and tested only against a fake
Twilio: it has NOT placed a real call yet.
"""

from __future__ import annotations

import logging
import os
import re
import threading
import time
from xml.sax.saxutils import escape, quoteattr

logger = logging.getLogger(__name__)

API = "https://api.twilio.com/2010-04-01/Accounts"
ENDED = {"completed", "busy", "failed", "no-answer", "canceled"}
_GOODBYE = re.compile(r"^(ok(ay)?[, ]+)?(bye|goodbye|good bye|that'?s (all|it)|hang up|thanks?( you)?,? bye|"
                      r"nothing else|no,? that'?s all|bye bye|pugyo|bhayo|बाई|पुग्यो)\b[ .!]*$", re.I)

BRIEFING = (
    "This is a check-in phone call you are making to me. Brief me in at most four short sentences on the "
    "most important things I should do or know right now: use what you remember about my tasks and "
    "deadlines, today's date, anything you were doing for me that finished or failed, and the laptop's "
    "state only if something is wrong. Then ask what I want you to do.")


def _env(name: str) -> str:
    return (os.getenv(name) or "").strip()


class TwilioPhone:
    def __init__(self, engine, account_sid: str, auth_token: str, from_number: str, to_number: str,
                 hold_url: str, stt=None, session=None, voice: str = "", poll_sec: float = 1.0):
        self.engine, self.stt = engine, stt
        self.sid, self.token = account_sid, auth_token
        self.from_number, self.to_number, self.hold_url = from_number, to_number, hold_url
        self.voice, self.poll_sec = voice, poll_sec
        self._session = session
        self._busy = threading.Lock()

    @classmethod
    def from_env(cls, engine, stt=None) -> "TwilioPhone | None":
        """A phone when every TWILIO_* setting is present, else None."""
        values = [_env(k) for k in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM", "TWILIO_TO",
                                    "TWILIO_HOLD_URL")]
        if not all(values):
            return None
        return cls(engine, *values, stt=stt, voice=_env("TWILIO_VOICE"))

    # ------------------------------------------------------------------ Twilio REST
    def _http(self):
        if self._session is None:
            import requests
            self._session = requests.Session()
        return self._session

    def _api(self, method: str, path: str, **form):
        url = path if path.startswith("http") else f"{API}/{self.sid}/{path}"
        resp = self._http().request(method, url, data=form or None, auth=(self.sid, self.token), timeout=30)
        if resp.status_code >= 400:
            raise RuntimeError(f"Twilio {method} {path.split('/')[-1]}: HTTP {resp.status_code} {resp.text[:200]}")
        return resp

    def twiml(self, text: str, listen: bool = True) -> str:
        """Say the text, then either record the user's answer or hang up."""
        voice = f" voice={quoteattr(self.voice)}" if self.voice else ""
        say = f"<Say{voice}>{escape(' '.join((text or '').split())[:1500])}</Say>"
        if not listen:
            return f"<Response>{say}<Hangup/></Response>"
        # timeout: seconds of silence that end the recording. No transcription by
        # Twilio: HoloDesk's own speech-to-text handles Nepali.
        record = (f'<Record action={quoteattr(self.hold_url)} method="POST" timeout="2" maxLength="45" '
                  'playBeep="true" trim="trim-silence"/>')
        # Reached only when nothing at all was said after the beep.
        return f"<Response>{say}{record}<Say{voice}>I did not hear anything. Goodbye.</Say><Hangup/></Response>"

    # ------------------------------------------------------------------ a call
    def call_async(self, opening: str | None = None) -> bool:
        """Start a call in the background. False when one is already running."""
        if self._busy.locked():
            return False
        threading.Thread(target=self.call, args=(opening,), daemon=True, name="holodesk-phone").start()
        return True

    def call(self, opening: str | None = None, max_minutes: float = 10.0) -> dict:
        """Ring the user and talk until they say goodbye, hang up, or time runs out.
        Without an opening line the engine writes the briefing first."""
        if not self._busy.acquire(blocking=False):
            return {"ok": False, "error": "a call is already in progress"}
        try:
            if not opening:
                opening = self.engine.reply(BRIEFING, source="phone").text
            created = self._api("POST", "Calls.json", To=self.to_number, From=self.from_number,
                                Twiml=self.twiml(opening)).json()
            call_sid, turns = created["sid"], 0
            logger.info("phone call %s started", call_sid)
            heard: set[str] = set()
            deadline = time.time() + max_minutes * 60
            while time.time() < deadline:
                time.sleep(self.poll_sec)
                status = self._api("GET", f"Calls/{call_sid}.json").json().get("status")
                if status in ENDED:
                    return {"ok": status == "completed", "status": status, "turns": turns}
                listing = self._api("GET", f"Calls/{call_sid}/Recordings.json").json().get("recordings") or []
                for rec in sorted(listing, key=lambda r: r.get("date_created") or ""):
                    if rec["sid"] in heard or rec.get("status") != "completed":
                        continue
                    heard.add(rec["sid"])
                    said = self._hear(rec["sid"])
                    turns += 1
                    print(f"YOU (phone): {said}")
                    if said and _GOODBYE.match(said.strip()):
                        self._say(call_sid, "Okay. Talk soon.", listen=False)
                        return {"ok": True, "status": "goodbye", "turns": turns}
                    answer = (self.engine.reply(said, source="phone").text if said
                              else "I did not catch that. Please say it again.")
                    print(f"HOLO (phone): {answer}")
                    if not self._say(call_sid, answer):
                        return {"ok": True, "status": "hung up", "turns": turns}
            self._say(call_sid, "We have been talking for a while, so I will hang up now. Message me if you need more.",
                      listen=False)
            return {"ok": True, "status": "time limit", "turns": turns}
        except Exception as e:
            logger.warning("phone call failed: %s", e)
            return {"ok": False, "error": str(e)}
        finally:
            self._busy.release()

    def _hear(self, recording_sid: str) -> str:
        """Download one recording, delete it from Twilio, and return the words."""
        audio = self._api("GET", f"Recordings/{recording_sid}.wav").content
        try:
            self._api("DELETE", f"Recordings/{recording_sid}.json")     # your voice does not stay on Twilio
        except Exception:
            pass
        if self.stt is None or not getattr(self.stt, "ready", False):
            return ""
        return (self.stt.transcribe(audio, filename="call.wav").get("text") or "").strip()

    def _say(self, call_sid: str, text: str, listen: bool = True) -> bool:
        """Speak on the live call. False when the call is already over."""
        try:
            self._api("POST", f"Calls/{call_sid}.json", Twiml=self.twiml(text, listen))
            return True
        except Exception as e:
            logger.info("could not speak on the call (it probably ended): %s", e)
            return False


class CallSchedule(threading.Thread):
    """Rings at fixed times of day: HOLODESK_CALL_TIMES=08:30,20:00 (local time)."""

    def __init__(self, phone: TwilioPhone, times: str, clock=time.localtime):
        super().__init__(daemon=True, name="holodesk-call-schedule")
        self.phone, self.clock, self.running = phone, clock, True
        self.times = {t.strip() for t in (times or "").split(",") if re.fullmatch(r"\s*\d{1,2}:\d{2}\s*", t)}
        self.times = {f"{int(t.split(':')[0]):02d}:{t.split(':')[1]}" for t in self.times}
        self._rang = ""

    def due(self) -> bool:
        """True once per scheduled minute."""
        now = self.clock()
        stamp = f"{now.tm_yday}-{now.tm_hour:02d}:{now.tm_min:02d}"
        if f"{now.tm_hour:02d}:{now.tm_min:02d}" in self.times and stamp != self._rang:
            self._rang = stamp
            return True
        return False

    def run(self) -> None:
        while self.running:
            if self.due():
                self.phone.call_async()
            time.sleep(20)
