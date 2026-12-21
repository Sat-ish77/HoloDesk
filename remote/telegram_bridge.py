"""
Phone bridge over a Telegram bot.

Why Telegram: the laptop only makes OUTBOUND requests (long polling), so
nothing is exposed to the internet. No port forwarding, no public IP, and it
works from any network the phone is on.

    phone text / voice note  ->  ReplyEngine  ->  reply (+ screenshots)
    laptop events            ->  notify()     ->  phone

Security model:
  * Only user IDs in TELEGRAM_ALLOWED_USER_IDS are obeyed. Everyone else is
    ignored. With an empty allowlist the bot runs nothing at all and just
    tells you your ID so you can add it.
  * Only private chats. A bot added to a group obeys nobody.
  * Messages older than MAX_AGE_SEC are dropped, so commands queued while the
    laptop was off do not fire hours later.
  * /stop works even while a long request is running.
"""

from __future__ import annotations

import json
import logging
import re
import threading
import time
from pathlib import Path

from brain import prepare
from brain.budget import CEILING_USD, meter
from brain.engine import _is_stop
from brain.instant import control
from brain.memory import redact_obj
from brain.policy import is_yes
from brain.tools.registry import ToolContext
from remote.code_bridge import CodeBridge, CodexBridge
from remote.prompt_watch import PromptWatch
from jobs import bridge as muse_bridge
from jobs.agent import JobAgent
from jobs.store import Store
from service import receipts
from service.live import Live
from service.night import Night
from service.tasks import NORMAL, URGENT, Run, Tasks, Transient

logger = logging.getLogger(__name__)

MAX_AGE_SEC = 120
OUTAGE_SEC = 180       # one poll may take 65 s, so anything shorter is normal
_CHUNK = 3900
# Said to the task that runs right now. Everything else is a task of its own.
_CHANGE = re.compile(r"(?:change (?:it|that|this)\b|no,|no wait\b|instead\b|actually,)", re.I)

HELP = (
    "HoloDesk is listening. Just tell me what to do, in English or Nepali, by text or voice note.\n\n"
    "/status      laptop health right now\n"
    "/screenshot  see the screen\n"
    "/ram         what uses memory, and what is safe to close\n"
    "/log         last actions I ran\n"
    "/tasks       what is running, waiting or blocked\n"
    "/pause       hold the running task; /continue carries on, /skip leaves it\n"
    "/change ...  tell the running task something new; other messages wait their turn\n"
    "/receipt     what the last task did, with pictures\n"
    "/watch       watch a Claude Code window you started\n"
    "/tabs        every open application: company, title, address, what is still empty\n"
    "/today       ElevateU's jobs for today, and whether their papers are fresh\n"
    "/stop        kill switch: refuse every action\n"
    "/resume      turn actions back on\n"
    "/call        I ring your phone and brief you\n"
    "/hunt        find jobs and get the papers ready\n"
    "/muse        let Muse's side panel judge the last hunt, free\n"
    "/cards       open the job cards on the laptop\n"
    "/report      jobs today, and what is due\n"
    "/cost        what the AI cost today, per task; nothing is paid without your tap\n"
    "/jobs        your ElevateU jobs; nothing is sent without your tap\n"
    "/claude      run Claude Code in one of your repos\n"
    "/codex       the same with Codex\n"
    "/night       small coding tasks for tonight\n"
    "/whoami      your Telegram user ID\n\n"
    "Risky actions (delete, shutdown, unknown commands) wait for your 'yes'."
)


class TelegramSender:
    """Send-only half. Safe to use from several processes at once (unlike
    polling, which Telegram allows from one process only)."""

    def __init__(self, token: str, allowed_ids: set[int], session=None):
        self.token = token
        self.allowed_ids = set(allowed_ids)
        self._session = session
        self.api = f"https://api.telegram.org/bot{token}"

    def _http(self):
        if self._session is None:
            import requests
            self._session = requests.Session()
        return self._session

    def call(self, method: str, http_timeout: int = 20, **params):
        """`params` are Telegram's own parameters (which include one named
        `timeout` for long polling, hence the different name here)."""
        resp = self._http().post(f"{self.api}/{method}", json=params, timeout=http_timeout)
        data = resp.json()
        if not data.get("ok"):
            raise RuntimeError(f"Telegram {method} failed: {data.get('description')}")
        return data.get("result")

    def send_message(self, chat_id: int, text: str, buttons: list[tuple[str, str]] = ()) -> None:
        text = (text or "").strip() or "(empty reply)"
        for i in range(0, len(text), _CHUNK):
            try:
                last = buttons and i + _CHUNK >= len(text)
                self.call("sendMessage", chat_id=chat_id, text=text[i:i + _CHUNK], **({"reply_markup": {"inline_keyboard": [
                    [{"text": label, "callback_data": command} for label, command in buttons]]}} if last else {}))
            except Exception as e:
                logger.warning("sendMessage failed: %s", e)
                return

    def send_photo(self, chat_id: int, path: str, caption: str = "") -> None:
        try:
            with open(path, "rb") as f:
                resp = self._http().post(
                    f"{self.api}/sendPhoto", data={"chat_id": chat_id, "caption": caption[:900]},
                    files={"photo": (Path(path).name, f)}, timeout=60)
            if not resp.json().get("ok"):
                logger.warning("sendPhoto failed: %s", resp.text[:200])
        except Exception as e:
            logger.warning("sendPhoto failed: %s", e)

    def send_file(self, chat_id: int, path: str, caption: str = "") -> None:
        try:
            with open(path, "rb") as f:
                resp = self._http().post(f"{self.api}/sendDocument", data={"chat_id": chat_id, "caption": caption[:900]},
                                         files={"document": (Path(path).name, f)}, timeout=60)
            if not resp.json().get("ok"):
                logger.warning("sendDocument failed: %s", resp.text[:200])
        except Exception as e:
            logger.warning("sendDocument failed: %s", e)

    def notify(self, text: str) -> None:
        """Push a message to every allowed user."""
        for user_id in self.allowed_ids:
            self.send_message(user_id, text)


class TelegramBridge(TelegramSender):
    def __init__(self, engine, token: str, allowed_ids: set[int], stt=None, session=None, tasks: Tasks | None = None,
                 store: Store | None = None):
        super().__init__(token, allowed_ids, session=session)
        self.engine = engine
        self.stt = stt
        self.running = False
        self._offset = 0
        self._warned: set[int] = set()
        self.health = None            # set by the daemon: /status without the model
        self.greeting = ""            # sent once Telegram is reachable: at boot the Wi-Fi is often not up yet
        self.beat = 0                 # moves on every poll, good or bad; the daemon watches it
        self._last_ok = time.time()
        self.coders = {c.command: c(self.call, self.send_message, halted=lambda: engine.policy.halted)
                       for c in (CodeBridge, CodexBridge)}
        self.tasks = tasks or Tasks()
        self.tasks.say = self.send_message
        self.tasks.halted = lambda: engine.policy.halted
        self.tasks.hold = lambda: engine.awaiting("telegram")
        self.tasks.kinds.update(chat=self._chat, command=self._command)
        self.store = store or Store(":memory:")
        self.job_apply = JobAgent(engine, self.send_message, self.send_photo, store=self.store, tasks=self.tasks, file=self.send_file)
        self.job_apply.bot = lambda: self.call("getMe")["id"]
        self.night = Night(self.store, halted=lambda: engine.policy.halted)
        self.live = Live(self.call)
        self.tasks.watch = self.live.show
        self.watcher = PromptWatch(self.send_message, self.send_photo, halted=lambda: engine.policy.halted)
        engine.on_leftover = lambda source, words: source == "telegram" and self.tasks.add(
            "chat", words, {"text": words}, (self.tasks.running or {}).get("chat_id") or min(self.allowed_ids, default=0))
        self.job_apply.report_lines.append(lambda: "\n" + meter().report())
        # Let tools and monitors reach the phone.
        engine.notify = self.notify

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def start(self) -> None:
        self.running = True
        self.tasks.start()
        threading.Thread(target=self.poll_forever, daemon=True, name="telegram-poll").start()

    def stop(self) -> None:
        self.running = False
        self.tasks.alive = False

    def poll_forever(self) -> None:
        backoff = 2
        while self.running:
            self.beat += 1
            try:
                updates = self.call("getUpdates", http_timeout=65, offset=self._offset,
                                    allowed_updates=["message", "callback_query"], timeout=50)
                backoff = 2
                self._reachable()
            except Exception as e:
                # 409 = another process is polling this bot. Either way: wait, retry.
                logger.warning("Telegram polling error (retry in %ss): %s", backoff, e)
                time.sleep(backoff)
                backoff = min(backoff * 2, 60)
                continue
            for update in updates or []:
                self._offset = max(self._offset, int(update.get("update_id", 0)) + 1)
                try:
                    self.handle_update(update)
                except Exception:
                    logger.exception("failed to handle a Telegram update")

    def _reachable(self) -> None:
        away, self._last_ok = time.time() - self._last_ok, time.time()
        if self.greeting:
            text, self.greeting = self.greeting, ""
            self.notify(text)
        elif away > OUTAGE_SEC:
            self.notify(f"🟢 Back online. I was unreachable for {away / 60:.0f} min (Wi-Fi lost or laptop asleep).")

    # ------------------------------------------------------------------
    # Incoming
    # ------------------------------------------------------------------
    def handle_update(self, update: dict) -> None:
        if tap := update.get("callback_query"):          # a button is the same as sending its command
            try:
                self.call("answerCallbackQuery", callback_query_id=tap.get("id"))
            except Exception:
                pass
            update = {"update_id": update.get("update_id"), "message": {
                "chat": (tap.get("message") or {}).get("chat"), "from": tap.get("from"), "text": tap.get("data"), "date": time.time()}}
        msg = update.get("message") or {}
        chat = msg.get("chat") or {}
        user = msg.get("from") or {}
        chat_id, user_id = chat.get("id"), user.get("id")
        if chat_id is None or user_id is None or chat.get("type") != "private":
            return
        if time.time() - float(msg.get("date") or 0) > MAX_AGE_SEC:
            logger.info("dropping stale Telegram message from %s", user_id)
            return

        if user_id not in self.allowed_ids:
            # Tell a stranger nothing useful, and only once. The owner needs
            # their ID during setup, which is all this reveals.
            if user_id not in self._warned:
                self._warned.add(user_id)
                self.send_message(chat_id, (
                    f"This bot is private. Your Telegram user ID is {user_id}. "
                    "If this is your HoloDesk, add it to TELEGRAM_ALLOWED_USER_IDS in .env "
                    "and restart the daemon."))
            logger.warning("ignored Telegram message from unauthorised user %s", user_id)
            return

        key = f"tg:{update.get('update_id')}"          # Telegram repeats a message we did not confirm before a crash
        voice = msg.get("voice") or msg.get("audio")
        if voice:
            # Off the polling thread: a spoken "stop" must get through while a task runs.
            threading.Thread(target=self._heard, args=(chat_id, user_id, voice, key), daemon=True).start()
        else:
            self._said(chat_id, user_id, (msg.get("text") or "").strip(), key)

    def _heard(self, chat_id: int, user_id: int, voice: dict, key: str) -> None:
        text = self._transcribe_voice(voice)
        if not text:
            return self.send_message(chat_id, "I couldn't make out that voice note. Try again or type it.")
        self.send_message(chat_id, f"🎙 {text}")
        self._said(chat_id, user_id, text, key)

    def _said(self, chat_id: int, user_id: int, text: str, key: str) -> None:
        if not text:
            return self.send_message(chat_id, "I can read text and voice notes. Send one of those.")
        if not text.startswith("/"):
            text = control(text) or text        # "ss", "status", "pause": the same as the command
        command = text.split()[0].split("@")[0].lower() if text.startswith("/") else ""
        word, _, number = command[1:].partition("_")

        if muse_bridge.is_decision(self.store, text):
            return self._queue(chat_id, "command", "/muse said " + text, key, URGENT)
        if muse_bridge.shut(self.store) and command not in ("/stop", "/resume", "/status", "/tasks", "/help") and text != "/muse end" \
                and (command or not self.tasks.running or not _is_stop(text)):
            return self.send_message(chat_id, "Muse has this chat open on the laptop, so I can't tell its taps from yours and I did nothing. Try again when it is done, or /muse end.")

        # These answer at once, whatever the queue is doing.
        if command in ("/start", "/help"):
            return self.send_message(chat_id, HELP)
        if command == "/status" and self.health:
            return self.send_message(chat_id, f"{self.health()}\n\n{self.tasks.describe()}")
        if command == "/screenshot":
            threading.Thread(target=self._screenshot, args=(chat_id,), daemon=True).start()
            return
        if command == "/pause":
            self._pause(True)
            now = self.tasks.running
            return self.send_message(chat_id, "⏸ Paused" + (f" #{now['id']} {now['title']}. It holds before its next step" if now else "") + ". /continue carries on.")
        if command == "/continue":
            was = self.tasks.paused.is_set()
            self._pause(False)
            return self.send_message(chat_id, "▶ Carrying on." if was else "Nothing was paused.\n\n" + self.tasks.describe())
        if text == "/skip":                 # /skip_12 is the button under a form
            now = self.tasks.running
            self._stop_running()
            return self.send_message(chat_id, f"⏭ Skipping #{now['id']} {now['title']}." if now else "Nothing is running.")
        if command == "/change":
            return self._change(chat_id, text[len(command):].strip())
        if command == "/receipt":
            rows = receipts.last(int(number) if number.isdigit() else 1)
            for picture in rows[-1].get("proof", []) if rows else []:
                self.send_photo(chat_id, picture)
            return self.send_message(chat_id, "\n\n".join(map(receipts.text, rows)) or "No receipts yet.")
        if command == "/watch":
            threading.Thread(target=self.watcher.handle, args=(chat_id, text[len(command):]), daemon=True).start()
            return
        if command == "/tasks":
            return self.send_message(chat_id, self.tasks.describe())
        if word in ("cancel", "retry") and number.isdigit():
            done = getattr(self.tasks, word)(int(number))
            return self.send_message(chat_id, f"#{number}: {'cancelled' if word == 'cancel' else 'back in the queue'}." if done
                                     else f"#{number} is not open any more.")
        if word == "pay" and number.isdigit():          # the only way any paid call is ever allowed
            return self.send_message(chat_id, f"#{number}: allowed for this task only. Back in the queue." if self.tasks.pay(int(number))
                                     else f"#{number} is not waiting for that any more.")
        if word == "cost":
            if number == "more":             # the only way past the daily limit, and only from your own chat
                meter().allow_more()
            ask = meter().day_limit() < CEILING_USD
            return self.send_message(chat_id, meter().report(), [(f"Allow up to ${CEILING_USD:.2f} today", "/cost_more")] if ask else ())
        if command == "/whoami":
            return self.send_message(chat_id, f"Your Telegram user ID is {user_id}.")
        if command == "/stop":
            self.engine.halt(f"telegram:{user_id}")
            for coder in self.coders.values():
                coder.stop()
            self._pause(False)
            parked = self.tasks.stop_all()
            return self.send_message(chat_id, "⛔ Halted. I will refuse every action until /resume."
                                     + (f" {parked} waiting task(s) will not start by themselves: /tasks." if parked else ""))
        if command == "/resume":
            self.engine.resume(f"telegram:{user_id}")
            return self.send_message(chat_id, "✅ Resumed.")
        if command[1:] in self.coders:
            return self.coders[command[1:]].handle(chat_id, text)
        if command.startswith(("/yes_", "/no_")):
            if not any(coder.answer(command) for coder in self.coders.values()):
                self.send_message(chat_id, "That question is no longer open.")
            return
        if not command and _is_stop(text) and self.tasks.running:
            return self._stop_running()
        if _CHANGE.match(text) and (self.tasks.running or {}).get("kind") == "chat" and not self.engine.awaiting("telegram"):
            return self._change(chat_id, text)

        if not command and re.match(r"\s*\d\s*[).:\-]?\s", text) and (self.store.note("asked") or {}).get("questions"):
            return self._queue(chat_id, "command", "/answers " + text, key, URGENT)
        if command:
            if not (self.job_apply.handles(command) or command in ("/status", "/ram", "/log", "/call", "/night")):
                return self.send_message(chat_id, "Unknown command. /help lists what I understand.")
            tap = word in ("submit", "skip", "drop", "write", "pass", "reword", "applied", "cards", "report", "followups", "muse", "tabs", "prepare")
            self._queue(chat_id, "command", command + text[len(command):], key, URGENT if tap else NORMAL)
        else:
            # Words answer an open question; otherwise they are a task of their own, never mixed into the running one.
            self._queue(chat_id, "chat", text, key, URGENT if self.engine.awaiting("telegram") else NORMAL)

    def _queue(self, chat_id: int, kind: str, text: str, key: str, priority: int) -> None:
        busy = self.tasks.running
        number = self.tasks.add(kind, text, {"text": text}, chat_id, priority, key)
        if number and busy and priority != URGENT:
            self.send_message(chat_id, f"⏳ Queued as #{number}, place {self.tasks.place(number)}. Now: #{busy['id']} {busy['title']}.")
        if number and kind == "chat":
            prepare.warm(text, getattr(self.engine.backend, "connect", None))

    def _pause(self, on: bool) -> None:
        for flag in (self.engine.paused, self.tasks.paused):
            flag.set() if on else flag.clear()
        self.tasks._wake.set()

    def _stop_running(self) -> None:
        if self.tasks.stop_current():
            self.engine.steer("stop")
        self._pause(False)

    def _change(self, chat_id: int, words: str) -> None:
        now = self.tasks.running
        if not now or now["kind"] != "chat":
            return self.send_message(chat_id, "Nothing is running that I can change. Just tell me what to do.")
        if not words:
            return self.send_message(chat_id, "Say it like this: /change use the other file")
        self.engine.steer(words)
        self.send_message(chat_id, f"↪ Told #{now['id']}: {words[:200]}")

    def _screenshot(self, chat_id: int) -> None:
        try:
            shot = self.engine.registry.get("take_screenshot").handler({}, ToolContext(source="telegram"))
            self.send_photo(chat_id, shot["photo_path"])
        except Exception as e:
            self.send_message(chat_id, f"I couldn't take a picture of the screen: {e}")

    # ------------------------------------------------------------------
    # The two kinds of task that come from a message
    # ------------------------------------------------------------------
    def _command(self, run: Run) -> None:
        text = run.args["text"]
        command = text.split()[0]
        if self.job_apply.handles(command):
            self.job_apply.receipt = run.receipt
            if command == "/hunt":                    # saves its own steps
                return self.job_apply.handle(run.chat_id, text, run)
            return run.step("working", lambda: self.job_apply.handle(run.chat_id, text))
        if command == "/night":
            if text.split()[-1].lower() == "run":
                return self.night.handle(text, run)
            return self.send_message(run.chat_id, self.night.handle(text))
        if command == "/call":
            phone = getattr(self.engine, "phone", None)
            return self.send_message(run.chat_id, "Phone calls are not set up: fill the TWILIO_* lines in .env." if phone is None
                                     else "Calling you now." if phone.call_async() else "A call is already in progress.")
        self._reply(run, {"/ram": "ram audit", "/log": "Show the last 8 actions from the audit log."}.get(
            command, "Give me a short laptop status report: CPU, RAM, disk, battery, active window."))

    def _chat(self, run: Run) -> None:
        self._reply(run, run.args["text"])

    def _reply(self, run: Run, text: str) -> None:
        def note(source: str, step: dict) -> None:
            if source == "telegram":
                if step["state"] == "started":
                    self.tasks.watch(self.tasks.running or {"id": run.id, "title": text, "chat_id": run.chat_id}, "acting", step["tool"].replace("_", " "))
                steps = run.saved.get("steps", [])
                if steps and steps[-1]["state"] == "started":
                    steps = steps[:-1]
                run.save("steps", steps + [redact_obj(step)])

        def ask():
            asked = text
            if steps := run.saved.get("steps"):
                asked += ("\n\n(This request was cut off and is being carried on. Steps already taken: "
                          + json.dumps(steps[-12:], ensure_ascii=False)[:3000]
                          + ". Do not repeat a step that is done. One marked started may or may not have happened: look first, and if "
                            "you cannot tell, say so instead of doing it again.)")
            reply = self.engine.reply(asked, source="telegram")
            if reply.transient:
                raise Transient(reply.text)
            if reply.pay:
                raise reply.pay
            return {"text": reply.text, "photos": reply.photos, "proof": reply.proof, "asks": reply.needs_confirmation}
        self.engine.on_step = note
        try:
            reply = run.step("answer", ask)
        finally:
            self.engine.on_step = None
        run.receipt.update(steps=[f"{s['tool']} {'ok' if s['state'] == 'done' else s['state']}" for s in run.saved.get("steps", [])], proof=reply.get("proof", []),
                           result="waiting for you" if reply.get("asks") else "stopped" if self.tasks.stopping.is_set() else "done",
                           approval="asked, not answered yet" if reply.get("asks") else "you answered yes" if is_yes(text) else "")
        cost = meter().line(meter().task)
        self.send_message(run.chat_id, reply["text"] + (f"\n\n({cost})" if cost else ""))
        for photo in reply["photos"]:
            self.send_photo(run.chat_id, photo)

    def _transcribe_voice(self, voice: dict) -> str:
        if self.stt is None or not getattr(self.stt, "ready", False):
            return ""
        try:
            info = self.call("getFile", file_id=voice["file_id"])
            if int(info.get("file_size") or 0) > 20_000_000:
                return ""
            url = f"https://api.telegram.org/file/bot{self.token}/{info['file_path']}"
            audio = self._http().get(url, timeout=60).content
        except Exception as e:
            logger.warning("voice download failed: %s", e)
            return ""
        # Telegram voice notes are Opus in an Ogg container.
        return self.stt.transcribe(audio, filename="voice.ogg")["text"]
