import itertools
import threading
import time

from brain.llm import LLMResponse
from helpers import call, make_engine, say
from remote.telegram_bridge import TelegramBridge
from service.monitors import Monitors

OWNER, STRANGER = 111, 999


class FakeResponse:
    def __init__(self, payload=None, content=b""):
        self._payload, self.content, self.text = payload or {"ok": True, "result": {}}, content, "ok"

    def json(self):
        return self._payload


class FakeTelegram:
    """Stands in for requests.Session and records every outgoing call."""

    def __init__(self):
        self.sent = []

    def post(self, url, json=None, data=None, files=None, timeout=None):
        method = url.rsplit("/", 1)[-1]
        self.sent.append((method, json or data))
        if method == "getFile":
            return FakeResponse({"ok": True, "result": {"file_path": "voice/1.oga", "file_size": 100}})
        return FakeResponse()

    def get(self, url, timeout=None):
        return FakeResponse(content=b"OggS-fake-audio")

    def messages(self):
        return [p["text"] for m, p in self.sent if m == "sendMessage"]


class FakeSTT:
    ready = True

    def transcribe(self, audio, filename="x"):
        assert filename.endswith(".ogg") and audio.startswith(b"OggS")
        return {"text": "क्रोम खोल", "language": "ne"}


_ids = itertools.count(1)


def update(text=None, user=OWNER, chat_type="private", age=0, voice=None):
    msg = {"chat": {"id": user, "type": chat_type}, "from": {"id": user}, "date": time.time() - age}
    if text is not None:
        msg["text"] = text
    if voice:
        msg["voice"] = voice
    return {"update_id": next(_ids), "message": msg}


def make_bridge(script, stt=None):
    engine, backend, log = make_engine(script)
    http = FakeTelegram()
    bridge = TelegramBridge(engine, "TOKEN", {OWNER}, stt=stt, session=http)
    return bridge, http, log, engine


def drain(bridge):
    for t in threading.enumerate():
        if t.daemon and getattr(t, '_target', None) in (bridge._heard, bridge._screenshot):
            t.join(5)
    bridge.tasks.drain()


def test_owner_command_runs_through_the_engine():
    bridge, http, log, _ = make_bridge([call("open_app", name="chrome"), say("Chrome is open.")])
    bridge.handle_update(update("open chrome"))
    drain(bridge)
    assert log == [("open_app", {"name": "chrome"})]
    assert http.messages() == ["Chrome is open."]


def test_stranger_is_ignored_and_runs_nothing():
    bridge, http, log, _ = make_bridge([call("open_app", name="chrome")])
    bridge.handle_update(update("open chrome", user=STRANGER))
    bridge.handle_update(update("open chrome", user=STRANGER))
    drain(bridge)
    assert log == [] and not bridge.tasks.listed("queued")
    assert len(http.messages()) == 1 and "private" in http.messages()[0]   # told once, then silence


def test_empty_allowlist_obeys_nobody():
    bridge, http, log, _ = make_bridge([call("open_app", name="chrome")])
    bridge.allowed_ids = set()
    bridge.handle_update(update("open chrome"))
    drain(bridge)
    assert log == []


def test_group_chats_are_ignored():
    bridge, http, log, _ = make_bridge([call("open_app", name="chrome")])
    bridge.handle_update(update("open chrome", chat_type="group"))
    drain(bridge)
    assert log == [] and http.sent == []


def test_stale_messages_do_not_fire_after_the_laptop_was_off():
    bridge, http, log, _ = make_bridge([call("power", action="shutdown")])
    bridge.handle_update(update("shut down the laptop", age=3600))
    drain(bridge)
    assert log == [] and http.sent == []


def test_stop_works_without_the_worker_and_blocks_actions():
    bridge, http, log, engine = make_bridge([call("open_app", name="chrome")])
    bridge.handle_update(update("/stop"))            # handled inline, no drain needed
    assert engine.policy.halted and "Halted" in http.messages()[-1]
    bridge.handle_update(update("open chrome"))
    drain(bridge)
    assert log == []
    bridge.handle_update(update("/resume"))
    assert not engine.policy.halted


def test_dangerous_action_from_phone_waits_for_yes():
    bridge, http, log, _ = make_bridge([call("delete_path", path="~/a.txt")])
    bridge.handle_update(update("delete a.txt"))
    drain(bridge)
    assert log == [] and "need your OK" in http.messages()[-1]
    bridge.handle_update(update("yes"))
    drain(bridge)
    assert log == [("delete_path", {"path": "~/a.txt"})]


def test_voice_note_is_transcribed_and_echoed_back():
    bridge, http, log, _ = make_bridge([call("open_app", name="chrome"), say("क्रोम खुल्यो।")], stt=FakeSTT())
    bridge.handle_update(update(voice={"file_id": "abc"}))
    drain(bridge)
    assert log == [("open_app", {"name": "chrome"})]
    assert http.messages() == ["🎙 क्रोम खोल", "क्रोम खुल्यो।"]


def test_screenshot_and_status_answer_while_a_task_runs(tmp_path):
    bridge, http, _, engine = make_bridge([])
    photo = tmp_path / "s.png"
    photo.write_bytes(b"png")
    engine.registry.get("take_screenshot").handler = lambda args, ctx: {"photo_path": str(photo)}
    bridge.health = lambda: "healthy"
    bridge.tasks.running = {"id": 7, "title": "a long one", "began": time.time()}
    with engine._lock:                               # the engine is busy
        bridge.handle_update(update("/screenshot"))
        bridge.handle_update(update("/status"))
        for t in threading.enumerate():
            if getattr(t, "_target", None) == bridge._screenshot:
                t.join(5)
    assert any(method == "sendPhoto" for method, _ in http.sent)
    assert "healthy" in http.messages()[-1] and "#7 a long one" in http.messages()[-1]


def test_notify_reaches_every_allowed_user_and_long_text_is_chunked():
    bridge, http, _, engine = make_bridge([])
    assert engine.notify == bridge.notify             # tools can reach the phone
    bridge.notify("x" * 9000)
    assert len(http.messages()) == 3


# ---------------------------------------------------------------- monitors
def test_battery_alert_fires_once_then_rearms():
    alerts = Monitors(notify=lambda _: None)
    low = {"battery_percent": 15, "plugged_in": False}
    assert len(alerts.check_once(low)) == 1
    assert alerts.check_once(low) == []                                   # no spam
    assert alerts.check_once({"battery_percent": 60, "plugged_in": True}) == []
    again = alerts.check_once(low)
    assert any("Battery" in a for a in again) and any("unplugged" in a for a in again)


def test_disk_and_sustained_ram_alerts():
    m = Monitors(notify=lambda _: None)
    assert "disk" in m.check_once({"disk_free_gb": 2.0})[0]
    assert m.check_once({"ram_percent": 97}) == []
    assert m.check_once({"ram_percent": 97}) == []
    assert "Memory" in m.check_once({"ram_percent": 97})[0]              # third strike
    assert m.check_once({}) == []                                         # missing sensors are fine


def test_a_message_sent_while_a_task_runs_is_its_own_task_and_only_stop_reaches_it():
    bridge, http, log, engine = make_bridge([say("Two."), say("Three.")])
    bridge.tasks.running = {"id": 1, "title": "one", "began": time.time()}
    bridge.handle_update(update("what is two"))
    assert engine._steer.empty() and "Queued as #1" in http.messages()[-1]
    bridge.handle_update(update("stop"))
    assert engine._steer.get_nowait() == "stop" and bridge.tasks.stopping.is_set()
    assert len(bridge.tasks.listed("queued")) == 1                       # only the running one was stopped
    bridge.handle_update(update("what is three"))
    bridge.tasks.running = None
    drain(bridge)
    assert http.messages()[-2:] == ["Two.", "Three."]


def test_an_open_question_waits_for_its_answer_and_a_queued_task_does_not_answer_it():
    bridge, http, log, _ = make_bridge([call("delete_path", path="~/a.txt"), say("Deleted."), say("Hello.")])
    bridge.handle_update(update("delete a.txt"))
    bridge.handle_update(update("say hello"))        # sent before the question came up
    drain(bridge)
    assert "need your OK" in http.messages()[-1] and len(bridge.tasks.listed("queued")) == 1
    bridge.handle_update(update("yes"))
    drain(bridge)
    assert log == [("delete_path", {"path": "~/a.txt"})] and http.messages()[-2:] == ["Deleted.", "Hello."]


def test_the_same_telegram_message_is_never_run_twice():
    bridge, http, log, _ = make_bridge([call("open_app", name="chrome"), say("Open."), call("open_app", name="chrome"), say("Open.")])
    message = update("open the chrome thing")
    bridge.handle_update(message)
    drain(bridge)
    bridge.handle_update(message)                    # sent again after a restart
    drain(bridge)
    assert len(log) == 1


def test_a_task_cut_off_by_a_crash_is_told_what_it_already_did():
    bridge, http, log, engine = make_bridge([call("open_app", name="chrome"), lambda m, t: (_ for _ in ()).throw(SystemExit)])
    bridge.handle_update(update("get chrome ready for me"))
    try:
        drain(bridge)
    except SystemExit:                               # the process dies here
        pass
    bridge.tasks.recover()
    engine.backend.script = [lambda m, t: say("carried on" if '"open_app"' in m[-1]["content"] and "Do not repeat" in m[-1]["content"] else "lost")]
    drain(bridge)
    assert "Carrying on" in http.messages()[-2] and http.messages()[-1] == "carried on"


def test_the_bot_token_never_reaches_the_log():
    import logging
    from service.daemon import NoToken
    try:
        raise ConnectionError("GET /bot123456789:AAE-secret_part/getUpdates failed")
    except ConnectionError as e:
        import sys
        record = logging.LogRecord("x", logging.WARNING, "", 0, "polling error: %s", (e,), sys.exc_info())
    said = NoToken("%(message)s").format(record)
    assert "secret_part" not in said and "polling error: GET /bot<hidden>/getUpdates" in said
