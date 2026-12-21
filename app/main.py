import pygame
import os
import sys
import queue
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()


def _die_with_threads(exc_type, exc, tb):
    # Ctrl+C or a crash left python.exe running invisibly: worker threads kept
    # the process alive with the mic open. Four ghosts at once answered the user
    # on their own and starved RAM. Print the error, then end every thread.
    import traceback
    traceback.print_exception(exc_type, exc, tb)
    os._exit(1)


sys.excepthook = _die_with_threads
# Debugging means reading the conversation; MediaPipe/protobuf warnings and
# per-stage logs drown it out. HOLODESK_QUIET=0 brings the full log back.
if os.getenv("HOLODESK_QUIET", "1") == "1":
    import builtins, logging, warnings
    os.environ.setdefault("GLOG_minloglevel", "2")  # must be set before mediapipe loads
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
    warnings.filterwarnings("ignore")
    # Filters alone don't hold: libraries re-enable warnings inside
    # warnings.catch_warnings() mid-session, and MediaPipe's protobuf warning then
    # floods once per frame. Silencing the printer survives any filter change.
    warnings.showwarning = lambda *a, **k: None
    logging.getLogger().setLevel(logging.ERROR)
    _print = builtins.print

    def _quiet_print(*args, **kwargs):
        line = " ".join(str(a) for a in args)
        # SPEECH DONE / INTERRUPTED stay visible: a silent reply was otherwise
        # impossible to tell apart from a TTS that never ran.
        if line.startswith(("YOU:", "HOLO:", "TOOL:", "EXIT:", "SPEECH")) or "ERROR" in line.upper():
            _print(*args, **kwargs)

    builtins.print = _quiet_print
from groq import Groq
import time
import speech_recognition as sr
import pyttsx3
import threading
from faster_whisper import WhisperModel
import io
import tempfile
import wave
import pyautogui
import audioop
import re

# Nepali text gets printed in debug lines. The default Windows console
# encoding (cp1252) cannot encode Devanagari and would raise inside the voice
# loop, so make printing lossy instead of fatal.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Add project root to path so agents/, connectors/, core/, vision/ are importable
sys.path.insert(0, str(Path(__file__).parent.parent))
# app/ itself must also be on sys.path so startup.py can be imported as 'startup'
sys.path.insert(0, str(Path(__file__).parent))

# ===== MORNING BRIEFING STARTUP =====
from startup import on_startup
from storage.db import db as _db

DEMO_MODE = "--demo" in sys.argv
on_startup(DEMO_MODE)

# ===== THREADING REFACTOR (Step 8) =====
from core.queues import (
    frame_queue,
    landmark_queue,
    gesture_queue,
    response_queue,
    command_queue,
    voice_reply_queue,
    record_tts_finished,
    read_tts_state,
)

# Optional: rapidfuzz for echo similarity (already used in task_agent).
try:
    from rapidfuzz import fuzz as _rf_fuzz
    _RAPIDFUZZ_AVAILABLE = True
except Exception:
    _RAPIDFUZZ_AVAILABLE = False
from core.camera_thread import CameraThread
from core.vision_thread import VisionThread
from service import live
from speech.wake import is_wake
from vision.hand_control import HandControl

# ===== SCREEN VISION (Step 7) =====
try:
    from agents.screen_agent import screen_agent
    SCREEN_VISION_AVAILABLE = True
    print("[OK] Screen vision loaded - say 'what's on my screen' to use it!")
except Exception as e:
    SCREEN_VISION_AVAILABLE = False
    print(f"[INFO] Screen vision not available: {e}") 
# ===== STEP 6: WINDOW TRANSPARENCY IMPORTS =====
try: 
    import win32gui      # Access Windows window management
    import win32con      # Windows constants (flags)
    import win32api      # Windows API functions (RGB color conversion)
    WIN32_AVAILABLE = True
    print("[OK] Windows API loaded - Transparency enabled!")
except ImportError:
    WIN32_AVAILABLE = False
    print("[WARNING] pywin32 not installed. Run: pip install pywin32")

# Disable pyautogui's built-in delay (default is 0.1 sec between actions = SLOW!)
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False  # Disable fail-safe (moving mouse to corner won't crash)



#====AI SETUP====
grok_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ===== STEP 6: TRANSPARENCY SETUP FUNCTION =====
def setup_transparent_window(hwnd):
    """
    Makes the Pygame window transparent and always-on-top.
    
    What this does:
    1. Adds WS_EX_LAYERED flag (enables transparency support)
    2. Sets color key transparency (black = invisible)
    3. Makes window always-on-top (stays above all apps)
    """
    if not WIN32_AVAILABLE:
        return
    
    try:
        # Step 1: Get current window style
        current_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
        
        # Step 2: Add WS_EX_LAYERED flag (enables transparency)
        new_style = current_style | win32con.WS_EX_LAYERED
        win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, new_style)
        
        # Step 3: Set color key transparency (black becomes invisible)
        win32gui.SetLayeredWindowAttributes(
            hwnd,
            win32api.RGB(0, 0, 0),  # Black color = transparent
            0,                      # Alpha value (not used with color key)
            win32con.LWA_COLORKEY   # Use color key mode
        )
        
        # Step 4: Make window always-on-top
        win32gui.SetWindowPos(
            hwnd,
            win32con.HWND_TOPMOST,
            0, 0, 0, 0,
            win32con.SWP_NOMOVE | win32con.SWP_NOSIZE
        )
        
        print("[OK] Window is now transparent and always-on-top!")
    except Exception as e:
        print(f"[WARNING] Transparency setup failed: {e}")

last_ai_response_cache = "I'm having trouble answering that right now."

def ask_ai(question):
    '''Ask the AI a question and get a response'''
    global last_ai_response_cache
    try: 
        response = grok_client.chat.completions.create(
            model = "llama-3.1-8b-instant",
            messages= [
            { "role": "system", "content": "You are HoloDesk, a helpful AI assistant on the user's Windows desktop. Keep responses short and conversational (2-3 sentences max). Always end with a brief, natural follow-up like 'Want to know more?' or 'Need help with anything else?' — vary it each time."},
            {"role": "user", "content": question}
            ],
            max_tokens = 100,
        )
        last_ai_response_cache = response.choices[0].message.content
        return last_ai_response_cache
    except Exception as e:
        print(f"AI ERROR: {e}")
        return f"{last_ai_response_cache} I'm having connection issues."



#settings 
WINDOW_WIDTH = 1280 # width of window 
WINDOW_HEIGHT = 720 # height of window 
FPS_CAP = 30  # 30fps — matches camera thread rate, UI has no reason to run faster


# SETUP 
pygame.init()  #  start pygame engine 
pygame.mixer.quit() # disable audio mixer to free microphone. 

# ===== STEP 6: CREATE BORDERLESS WINDOW =====
# pygame.NOFRAME = removes title bar, minimize/maximize buttons, borders
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.NOFRAME)
pygame.display.set_caption("HoloDesk - Step 6: Transparent Overlay")

# ===== STEP 6: GET WINDOW HANDLE (HWND) AND APPLY TRANSPARENCY =====
hwnd = None
if WIN32_AVAILABLE:
    try:
        pygame_window_info = pygame.display.get_wm_info()
        hwnd = pygame_window_info['window']
        print(f"[OK] Window Handle (HWND): {hwnd}")
        setup_transparent_window(hwnd)
    except Exception as e:
        print(f"[WARNING] Could not get window handle: {e}")

clock = pygame.time.Clock()

# ===== START BACKGROUND THREADS =====
# Camera and MediaPipe run on their own threads — main loop never blocks
camera_thread = CameraThread()
vision_thread = VisionThread()
camera_thread.start()
vision_thread.start()
print("[OK] Camera thread started")
print("[OK] Vision thread started")


#------cursor position setup------ 
cursor_x = WINDOW_WIDTH // 2 # starting in the middle of the screen 
cursor_y = WINDOW_HEIGHT // 2 # starting in the middle of the screen 


#-----DRAGGABLE CARD SETUP------ 
card_x = 400 # card starting X position 
card_y = 300 # card starting Y position 
card_width = 200 # card width 
card_height = 150 # card height 
card_color = (255, 0, 0) # red 

# Grab state
is_grabbing = False

# (V-gesture replaced with Call Me gesture 🤙) 

#=============VOICE SETUP==============
recognizer = sr.Recognizer()
mic = None
voice_available = True

try:
    mic = sr.Microphone()
except Exception as e:
    voice_available = False
    print(f"[WARNING] Microphone unavailable: {e}")

#Text-to-Speech engine 
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 150) #speed of speech( words per minute)

#whisper model for speech-to-text ( steup - loads once at startup) 
print("Loading Whisper model....please wait...")
whisper_model = WhisperModel("small", device = "cpu", compute_type = "int8")  # "small" is more accurate than "base" 
print("Whisper model loaded successfully!")

# Optional Moonshine STT fallback (requires model download/config)
ENABLE_MOONSHINE_FALLBACK = os.getenv("ENABLE_MOONSHINE_FALLBACK", "0").strip() == "1"
MOONSHINE_MODEL_PATH = os.getenv("MOONSHINE_MODEL_PATH", "").strip()
MOONSHINE_MODEL_ARCH = os.getenv("MOONSHINE_MODEL_ARCH", "").strip()
_moonshine_transcriber = None
HOLODESK_VOICE_DEBUG = os.getenv("HOLODESK_VOICE_DEBUG", "0").strip() == "1"

# Voice tuning knobs (per-mic). Defaults are chosen for typical laptop mics.
HOLODESK_VAD_START_THRESHOLD = int(os.getenv("HOLODESK_VAD_START_THRESHOLD", "240"))
HOLODESK_VAD_VOICED_DELTA = int(os.getenv("HOLODESK_VAD_VOICED_DELTA", "70"))
HOLODESK_WHISPER_NO_SPEECH_THRESHOLD = float(os.getenv("HOLODESK_WHISPER_NO_SPEECH_THRESHOLD", "0.55"))
HOLODESK_WHISPER_LOGPROB_THRESHOLD = float(os.getenv("HOLODESK_WHISPER_LOGPROB_THRESHOLD", "-1.20"))
HOLODESK_INPUT_GAIN = float(os.getenv("HOLODESK_INPUT_GAIN", "1.0"))
HOLODESK_AUTO_GAIN = os.getenv("HOLODESK_AUTO_GAIN", "1").strip() == "1"
HOLODESK_AUTO_GAIN_TARGET_RMS = int(os.getenv("HOLODESK_AUTO_GAIN_TARGET_RMS", "220"))

live_line = ""
voice_ui_state = "IDLE"   # IDLE | WAKE | LISTENING | PROCESSING | SPEAKING | UNAVAILABLE
audio_level = 0.0
last_exchange = ""
followup_context = ""
tts_active = threading.Event()
# Main loop puts the response TEXT here after processing a voice command.
# Orchestrator + Agents
from agents.orchestrator import OrchestratorAgent
from agents.task_agent import TaskAgent
from agents.chat_agent import ChatAgent
from agents.memory_agent import MemoryAgent

# Instantiate agents (singletons for the app lifetime)
memory_agent = MemoryAgent()
chat_agent = ChatAgent()
task_agent = TaskAgent(screen_agent=screen_agent if SCREEN_VISION_AVAILABLE else None)

orchestrator = OrchestratorAgent(agents={
    "screen_agent": screen_agent if SCREEN_VISION_AVAILABLE else None,
    "task_agent": task_agent,
    "memory_agent": memory_agent,
    "chat_agent": chat_agent,
})
orchestrator.start()

# ====== Toggle States (Simplified) ======
is_scrolling = False        # When True = continuously scrolling
scroll_direction = 0        # 1 = up, -1 = down, 0 = stopped
v_gesture_cooldown = 0      # Prevents rapid V-gesture triggers (recalibrated for 30fps)
open_palm_cooldown = 0      # Prevents rapid stop triggers (recalibrated for 30fps)
is_ai_speaking = False      # Track if AI is currently talking
stop_speaking_flag = False  # Signal to stop speech
frame_count = 0             # Frame counter for throttling operations
is_v_gesture_active = False # Track V-gesture state (for UI display)
hand_control = HandControl() if os.getenv("HOLODESK_HAND_MOUSE", "0") == "1" else None   # M turns it on and off

# ===== SCREEN VISION STATE (Step 7) =====
is_analyzing_screen = False   # True while GPT-4o Vision call is in flight
screen_status_text = ""       # Short status shown on overlay ("Analyzing screen...")
screen_status_timer = 0       # Frames remaining to show screen_status_text

# ===== THREADING STATE (Step 8) =====
latest_landmarks = None   # Most recent hand landmarks from vision thread (or None)
is_pinching = False       # Tracked here; reset when no hand detected

# Thumbs debounce — require 5 consecutive frames to prevent accidental scroll start
thumbs_up_frames   = 0
thumbs_down_frames = 0
THUMBS_REQUIRED_FRAMES = 5

# Global speaker object for interruption support
sapi_speaker = None

#Function to speak using Windows SAPI directly (more reliable than pyttsx3)
def speak(text): 
    global is_ai_speaking, stop_speaking_flag, sapi_speaker
    
    if stop_speaking_flag:
        stop_speaking_flag = False
        return
        
    is_ai_speaking = True
    tts_active.set()
    try:
        response_queue.put_nowait({"type": "VOICE_STATE", "state": "SPEAKING"})
    except queue.Full:
        pass
    print(f"SPEAKING: {text}")  # Debug
    try:
        # Nepali (Devanagari) text: Windows SAPI has no Nepali voice, so use
        # the neural voice in speech/tts.py. Returns False on any failure and
        # we fall through to SAPI. Open palm still interrupts it.
        try:
            from speech import tts as _neural_tts
            if _neural_tts.wants_neural(text) and _neural_tts.speak_neural(
                    text, should_stop=lambda: stop_speaking_flag):
                print("SPEECH DONE (neural)")
                return
        except Exception as _e:
            print(f"NEURAL TTS ERROR: {_e}")
        import comtypes.client  # Windows COM interface
        sapi_speaker = comtypes.client.CreateObject("SAPI.SpVoice")
        sapi_speaker.Rate = 1  # Speed: -10 (slow) to 10 (fast)
        sapi_speaker.Volume = 100  # Volume: 0 to 100
        
        # Async speech (1 = SVSFlagsAsync) so we can interrupt
        sapi_speaker.Speak(text, 1)
        
        # Polling RunningState right after an async Speak reads 0 (not started
        # yet), so this returned after 1.2 s of a 12.4 s reply and the mic
        # opened while HOLO was still talking: the source of every echo.
        # WaitUntilDone(100) waits up to 100 ms and is True only when audio ends.
        while not sapi_speaker.WaitUntilDone(100):
            if stop_speaking_flag:
                sapi_speaker.Speak("", 2)  # 2 = SVSFPurgeBeforeSpeak (stops speech)
                print("SPEECH INTERRUPTED!")
                break
            
        print("SPEECH DONE")  # Confirm it finished
    except Exception as e:
        print(f"SPEECH ERROR: {e}")
        # Fallback to pyttsx3 if comtypes fails
        try:
            engine = pyttsx3.init('sapi5')  # Force Windows SAPI driver
            engine.setProperty('rate', 150)
            engine.setProperty('volume', 1.0)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
            del engine
            print("SPEECH DONE (fallback)")
        except Exception as e2:
            print(f"FALLBACK SPEECH ERROR: {e2}")
    finally:
        is_ai_speaking = False
        time.sleep(0.8)
        tts_active.clear()
        stop_speaking_flag = False
        # Record exact end time so the echo guard can correlate TTS->mic
        # by latency, not by fuzzy word-matching alone.
        record_tts_finished(text)
        try:
            response_queue.put_nowait({"type": "VOICE_STATE", "state": "IDLE"})
        except queue.Full:
            pass

def stop_ai_speech():
    """Stop the AI from speaking immediately"""
    global stop_speaking_flag
    stop_speaking_flag = True
    print(">>> STOP SPEECH SIGNAL SENT <<<")

def _answers_pending_confirmation(text):
    """True when the brain is waiting for a yes/no and this utterance is one."""
    try:
        from brain.policy import is_yes, is_no
        brain = getattr(orchestrator, "brain", None)
        if brain is not None and brain.policy.get_pending("voice") is not None:
            return is_yes(text) or is_no(text)
    except Exception:
        pass
    return False


class VoiceAssistantThread(threading.Thread):
    """
    Sequential state machine — the production pattern used by every working
    voice assistant. The mic and TTS are in the SAME thread, so they can
    never overlap. No flags, no events, no race conditions.

    Flow per iteration:
        detect_wake_word → record_with_vad → transcribe → dispatch →
        BLOCK on voice_reply_queue.get() → speak() → set followup → loop
    """

    FILLER_WORDS = {"um", "uh", "like", "you know"}

    def __init__(self):
        super().__init__(daemon=True)
        self.running = True
        self.force_wake = threading.Event()
        self._last_ai_response = ""

    def request_wake(self):
        self.force_wake.set()

    def request_redirect_listen(self):
        pass

    def push_state(self, state, level=None):
        payload = {"type": "VOICE_STATE", "state": state}
        if level is not None:
            payload["level"] = level
        try:
            response_queue.put_nowait(payload)
        except queue.Full:
            pass

    def transcribe_command(self, wav_path):
        """Transcribe a full command. Tries hosted Whisper large-v3 first
        (speech/stt.py: much better at Nepali, no GPU needed), then falls back
        to the local model, which also keeps HoloDesk working offline.
        The wake word never leaves the machine: it always uses the local model."""
        try:
            from speech.stt import transcribe_command as _cloud_transcribe
            text = _cloud_transcribe(wav_path)
            if text:
                if HOLODESK_VOICE_DEBUG:
                    print(f"[VOICE][debug] cloud stt: {text!r}")
                # NOT _normalize_transcript: it keeps only a-z0-9 and would
                # erase every Devanagari character.
                return " ".join(text.split())
        except Exception as e:
            print(f"[VOICE] Cloud STT unavailable, using local Whisper: {e}")
        return self.strip_fillers(self.transcribe_audio(wav_path))

    def transcribe_audio(self, wav_path):
        try:
            # Stricter no_speech_threshold + stricter log_prob gate. Whisper's
            # 'small' will happily hallucinate fluent English out of room noise
            # unless we raise the bar. These numbers were picked empirically to
            # drop near-silence hallucinations without killing real speech.
            segments, info = whisper_model.transcribe(
                wav_path,
                beam_size=5,
                language="en",
                temperature=0.0,
                # Tunable via env vars for different mics / noise floors.
                no_speech_threshold=HOLODESK_WHISPER_NO_SPEECH_THRESHOLD,
                log_prob_threshold=HOLODESK_WHISPER_LOGPROB_THRESHOLD,
                compression_ratio_threshold=2.4,
                condition_on_previous_text=False,  # prevents drift between utterances
            )
            seg_list = list(segments)

            # If Whisper itself flagged this as silence with high confidence, bail.
            no_speech_prob = getattr(info, "no_speech_prob", 0.0) or 0.0
            if HOLODESK_VOICE_DEBUG:
                lang = getattr(info, "language", None)
                dur = getattr(info, "duration", None)
                print(f"[VOICE][debug] whisper info: no_speech_prob={no_speech_prob:.2f} duration={dur} lang={lang}")

            # Only bail when Whisper is extremely confident this is silence.
            if no_speech_prob >= 0.90:
                if ENABLE_MOONSHINE_FALLBACK:
                    ms = self._moonshine_transcribe(wav_path)
                    if ms:
                        return self._normalize_transcript(ms)
                return ""

            if not seg_list:
                return ""

            avg_logprob = sum(getattr(seg, "avg_logprob", -10.0) for seg in seg_list) / len(seg_list)

            # Hard confidence floor.
            if avg_logprob < (HOLODESK_WHISPER_LOGPROB_THRESHOLD - 0.15):
                if ENABLE_MOONSHINE_FALLBACK:
                    ms = self._moonshine_transcribe(wav_path)
                    if ms:
                        return self._normalize_transcript(ms)
                return ""

            text = " ".join(seg.text for seg in seg_list).strip().lower()
            text = self._normalize_transcript(text)
            if HOLODESK_VOICE_DEBUG:
                print(f"[VOICE][debug] whisper: avg_logprob={avg_logprob:.2f} text={text!r}")

            # Hallucination heuristic: low confidence + fluent multi-word output
            # is almost always Whisper making things up from noise.
            if avg_logprob < -0.65 and len(text.split()) >= 9:
                return ""

            # Common Whisper hallucinations from silence — drop them outright.
            _HALLUCINATION_BLOCKLIST = {
                "thank you.", "thanks for watching.", "thanks for watching",
                "thank you", "bye.", "you", ".", "...",
            }
            if text.strip(" .!?") in _HALLUCINATION_BLOCKLIST:
                return ""

            return text
        except Exception as e:
            print(f"[WARNING] Whisper failed, fallback STT: {e}")
            with sr.AudioFile(wav_path) as source:
                audio_data = recognizer.record(source)
            try:
                return self._normalize_transcript(recognizer.recognize_google(audio_data).strip().lower())
            except Exception:
                if ENABLE_MOONSHINE_FALLBACK:
                    ms = self._moonshine_transcribe(wav_path)
                    if ms:
                        return self._normalize_transcript(ms)
                return ""

    @staticmethod
    def _normalize_transcript(text: str) -> str:
        t = (text or "").lower().strip()
        if not t:
            return ""
        # collapse punctuation to spaces
        t = re.sub(r"[^a-z0-9\s'.:-]+", " ", t)
        # collapse repeated whitespace
        t = re.sub(r"\s+", " ", t).strip()
        # remove immediate duplicate words: "can you can you" -> "can you"
        parts = t.split()
        out = []
        for w in parts:
            if out and out[-1] == w:
                continue
            out.append(w)
        return " ".join(out)

    def _moonshine_transcribe(self, wav_path: str) -> str:
        """
        Moonshine fallback transcription.
        Requires:
          ENABLE_MOONSHINE_FALLBACK=1
          MOONSHINE_MODEL_PATH=<downloaded path>
          MOONSHINE_MODEL_ARCH=<arch number or constant>
        """
        global _moonshine_transcriber
        if not ENABLE_MOONSHINE_FALLBACK:
            return ""
        if not MOONSHINE_MODEL_PATH or not MOONSHINE_MODEL_ARCH:
            return ""
        try:
            from moonshine_voice import Transcriber, load_wav_file
        except Exception:
            return ""
        try:
            if _moonshine_transcriber is None:
                # model_arch is an integer in Moonshine CLI output; keep as int when possible
                try:
                    model_arch = int(MOONSHINE_MODEL_ARCH)
                except Exception:
                    model_arch = MOONSHINE_MODEL_ARCH
                _moonshine_transcriber = Transcriber(model_path=MOONSHINE_MODEL_PATH, model_arch=model_arch)

            audio_data, sample_rate = load_wav_file(wav_path)
            transcript = _moonshine_transcriber.transcribe_without_streaming(audio_data, sample_rate)

            # Try common shapes: transcript.lines[*].text OR transcript.get_text()
            if hasattr(transcript, "get_text"):
                return (transcript.get_text() or "").strip()
            if hasattr(transcript, "lines"):
                texts = []
                for line in transcript.lines:
                    txt = getattr(line, "text", "") or ""
                    if txt.strip():
                        texts.append(txt.strip())
                return " ".join(texts).strip()
            return ""
        except Exception:
            return ""

    def strip_fillers(self, text):
        cleaned = text
        for filler in self.FILLER_WORDS:
            cleaned = cleaned.replace(f" {filler} ", " ")
            if cleaned.startswith(f"{filler} "):
                cleaned = cleaned[len(filler) + 1:]
        return " ".join(cleaned.split())

    def record_with_vad(self, source, max_seconds=15.0, silence_ms=1500):
        chunk_ms = 100
        rate = source.SAMPLE_RATE
        chunk_size = int(rate * (chunk_ms / 1000.0))
        bytes_per_chunk = chunk_size * source.SAMPLE_WIDTH
        silence_chunks_needed = int(silence_ms / chunk_ms)
        silence_count = 0
        frames = []
        started = False
        started_at = None
        rms_sum = 0
        rms_n = 0
        voiced_chunks = 0  # count of chunks that were clearly above the speech floor
        start = time.time()
        self.push_state("LISTENING")
        wait_for_speech_timeout = 10.0
        # Mic sensitivity is highly variable across devices; allow env overrides.
        start_threshold = HOLODESK_VAD_START_THRESHOLD
        voiced_threshold = start_threshold + HOLODESK_VAD_VOICED_DELTA  # "definitely human speech" floor
        listener = self._listener(source, silence_ms, chunk_ms)
        self._heard_text = ""
        while time.time() - start < max_seconds:
            elapsed = time.time() - start
            if not started and elapsed > wait_for_speech_timeout:
                break
            raw = source.stream.read(chunk_size)
            if len(raw) < bytes_per_chunk:
                continue
            rms = audioop.rms(raw, source.SAMPLE_WIDTH)
            level = min(1.0, rms / 1500.0)
            self.push_state("LISTENING", level=level)
            if rms >= start_threshold:
                started = True
                if started_at is None:
                    started_at = time.time()
                silence_count = 0
            elif started:
                silence_count += 1
            if started:
                frames.append(raw)
                rms_sum += rms
                rms_n += 1
                if rms >= voiced_threshold:
                    voiced_chunks += 1
            if listener and started and listener.tick(frames, silence_count):
                self._heard_text = listener.text        # already read: no second transcription
                break
            if started and silence_count >= silence_chunks_needed:
                break
        self._speech_started_at = started_at   # read by the echo guard
        if not frames:
            return None
        # False-start guard: require enough real speech before we transcribe.
        # Whisper hallucinates fluent English from tiny blips, so we demand:
        #   - at least ~0.8s of captured audio, AND
        #   - at least 0.4s of chunks that are clearly above the noise floor.
        # Either failing means the recording is almost certainly not real speech.
        captured_seconds = (len(frames) * chunk_ms) / 1000.0
        voiced_seconds = (voiced_chunks * chunk_ms) / 1000.0
        avg_rms = (rms_sum / rms_n) if rms_n else 0
        if HOLODESK_VOICE_DEBUG:
            print(
                f"[VOICE][debug] capture: captured={captured_seconds:.2f}s voiced={voiced_seconds:.2f}s "
                f"avg_rms={avg_rms:.0f} start_thr={start_threshold} voiced_thr={voiced_threshold}"
            )
        if captured_seconds < 0.45:
            if HOLODESK_VOICE_DEBUG:
                print(
                    f"[VOICE][debug] discard: short capture "
                    f"captured={captured_seconds:.2f}s voiced={voiced_seconds:.2f}s "
                    f"avg_rms={avg_rms:.0f} voiced_chunks={voiced_chunks}"
                )
            return None
        if voiced_seconds < 0.18 and avg_rms < (start_threshold + 40):
            if HOLODESK_VOICE_DEBUG:
                print(
                    f"[VOICE][debug] discard: weak capture "
                    f"captured={captured_seconds:.2f}s voiced={voiced_seconds:.2f}s "
                    f"avg_rms={avg_rms:.0f} voiced_chunks={voiced_chunks}"
                )
            return None
        temp_wav = tempfile.mktemp(suffix=".wav")
        # Optional input gain / auto-normalization for very quiet mics.
        audio_bytes = b"".join(frames)
        gain = max(0.1, HOLODESK_INPUT_GAIN)
        if HOLODESK_AUTO_GAIN and avg_rms and avg_rms > 0:
            auto = HOLODESK_AUTO_GAIN_TARGET_RMS / float(avg_rms)
            # Cap so we don't explode noise on near-silence.
            auto = max(0.5, min(auto, 8.0))
            gain *= auto
        gain = max(0.1, min(gain, 8.0))
        if gain != 1.0:
            try:
                audio_bytes = audioop.mul(audio_bytes, source.SAMPLE_WIDTH, gain)
                if HOLODESK_VOICE_DEBUG:
                    print(f"[VOICE][debug] applied_gain={gain:.2f}")
            except Exception:
                pass
        with wave.open(temp_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(source.SAMPLE_WIDTH)
            wf.setframerate(rate)
            wf.writeframes(audio_bytes)
        return temp_wav

    def _listener(self, source, silence_ms, chunk_ms):
        """Reads the sentence while it is being said. None without the hosted speech service: the
        local model is too slow for that on this laptop."""
        from brain import instant
        from brain.policy import is_no, is_yes
        from speech.listen import Listener
        from speech.stt import CloudSTT
        if not hasattr(self, "_cloud"):
            self._cloud = CloudSTT()
            if self._cloud.ready:
                threading.Thread(target=self._cloud.connect, daemon=True).start()
        if not self._cloud.ready or silence_ms < 1500:
            return None
        brain = getattr(orchestrator, "brain", None)

        def transcribe(frames):
            buf = io.BytesIO()
            with wave.open(buf, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(source.SAMPLE_WIDTH)
                wf.setframerate(source.SAMPLE_RATE)
                wf.writeframes(b"".join(frames))
            return self._cloud.transcribe(buf.getvalue())["text"]

        def known(text):
            from agents.task_agent import APP_MAP
            from brain.tools import desktop
            text = self._strip_echo_prefix(text)
            return bool(text) and (is_yes(text) or is_no(text) or self._is_exit_phrase(text) or bool(instant.control(text))
                                   or instant.match(text, {**APP_MAP, **desktop.start_apps()}, desktop.front_title) is not None)

        def hear(text):
            if not self._strip_echo_prefix(text):
                return
            live.desk("heard", text)
            if brain is not None and (ready := brain.hear(text)):
                live.desk("preparing", ", ".join(ready))
        return Listener(transcribe, known, hear, silence_ms, chunk_ms)

    def detect_wake_word(self, _unused=0):
        if self.force_wake.is_set():
            self.force_wake.clear()
            return True
        try:
            with mic as source:
                recognizer.energy_threshold = 300
                audio = recognizer.listen(source, timeout=0.8, phrase_time_limit=1.8)
            temp_path = tempfile.mktemp(suffix=".wav")
            try:
                with open(temp_path, "wb") as f:
                    f.write(audio.get_wav_data(convert_rate=16000, convert_width=2))
                text = self.transcribe_audio(temp_path)
                return is_wake(text)
            finally:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
        except Exception:
            time.sleep(0.2)
            return False

    EXIT_PHRASES_EXACT = {
        "no", "nah", "nope", "nothing", "bye", "goodbye", "bye bye",
        "no thanks", "no thank you", "that's all", "that's it",
        "nevermind", "never mind", "i'm good", "all good", "i'm done",
        # Nepali
        "धन्यवाद", "पुग्यो", "भयो", "बाई", "पर्दैन", "केही छैन",
        "dhanyabad", "pugyo", "bhayo", "pardaina",
    }
    EXIT_KEYWORDS = [
        "that's all", "that's it", "bye", "goodbye", "i'm done",
        "have a good day", "have a nice day", "good night",
        "thank you", "thanks", "see you later", "see you",
        "talk to you later", "take care",
        "stop listening", "stop talking", "don't listen", "be quiet", "shut up",
        "go to sleep", "chup", "चुप", "बस गर", "don't talk", "dont talk",
    ]

    CONVERSATION_WINDOW_SEC = 30
    # Continuous mode: after a command finishes, keep listening with no time limit
    # instead of going idle; only an exit phrase ("stop", "that's all") or ESC ends it.
    CONTINUOUS = os.getenv("HOLODESK_CONTINUOUS", "1") == "1"
    _THEN = re.compile(r",?\s+\b(?:and then|after that)\b\s+", re.I)

    @classmethod
    def _split_commands(cls, text):
        """'open notepad and then search MCP' -> two commands run in order. A bare
        'then' is not split on: it is common inside one request ('see you then')."""
        parts = [p.strip(" ,.") for p in cls._THEN.split(text or "")]
        return [p for p in parts if p] if all(len(p.split()) >= 2 for p in parts if p) else [text]

    def _run_commands(self, text):
        """Runs each queued command in order; returns the last reply (None if one failed)."""
        result = None
        for command in self._split_commands(text):
            result = self._dispatch_and_speak(command)
            if result is None and not self.CONTINUOUS:
                break
        return result
    FOLLOWUP_LISTEN_SEC = 45.0
    FOLLOWUP_SILENCE_MS = 5000

    # Echo guard tuning — deliberately conservative so real user speech survives.
    # Measured at check time, which is after the 5 s follow-up silence wait plus
    # ~1.5 s of STT, so 2.5 s rejected every echo before comparing the words.
    ECHO_LATENCY_WINDOW_SEC = 12.0
    ECHO_ONSET_GRACE_SEC = 1.0       # speech starting later than this after TTS end is the user
    ECHO_SIMILARITY_CUTOFF = 86      # rapidfuzz token_set_ratio, 0..100
    ECHO_PARTIAL_CUTOFF = 92         # partial_ratio for short echoes
    ECHO_MAX_WORDS_FOR_PARTIAL = 12  # long transcripts are almost never echoes

    def _is_echo_of_ai(self, text):
        """
        Detect if transcribed text is our own TTS bleeding back into the mic.
        Strategy:
          1. Must be within a small latency window of the last TTS ending.
             (Speakers don't keep echoing for 10s.)
          2. Must be highly similar to what we just spoke (rapidfuzz).
          3. Short transcripts also check partial_ratio; long transcripts
             require a high token_set_ratio to avoid discarding genuine
             long utterances that happen to share a few words with the AI.
        The old 3-word-substring match discarded real user speech as soon as
        any 3-word chunk matched — that was way too loose.
        """
        t = (text or "").lower().strip()
        if len(t.split()) < 3:
            return False

        tts_text, tts_end_ts = read_tts_state()
        if not tts_text or tts_end_ts <= 0.0:
            return False

        latency = time.time() - tts_end_ts
        if latency > self.ECHO_LATENCY_WINDOW_SEC:
            return False
        # An echo starts while HOLO is still audible. Speech that began after
        # it finished is the user, even when it repeats HOLO's words: with the
        # 12 s window alone, "open the first one" after "the first one or the
        # second one?" scored 100 and was dropped.
        started_at = getattr(self, "_speech_started_at", None)
        if started_at is not None and started_at - tts_end_ts > self.ECHO_ONSET_GRACE_SEC:
            return False

        if not _RAPIDFUZZ_AVAILABLE:
            # Fallback: only flag as echo if the transcribed text is contained
            # almost entirely inside the AI response (very strict).
            return len(t) >= 10 and t in tts_text

        try:
            token_set = _rf_fuzz.token_set_ratio(t, tts_text)
        except Exception:
            return False

        if token_set >= self.ECHO_SIMILARITY_CUTOFF:
            print(f"YOU: (ignored, own echo) {t[:60]}")
            print(f"[VOICE] Echo detected (sim={token_set}, lat={latency:.2f}s) — discarding: '{t[:60]}...'")
            return True

        if len(t.split()) <= self.ECHO_MAX_WORDS_FOR_PARTIAL:
            try:
                partial = _rf_fuzz.partial_ratio(t, tts_text)
            except Exception:
                partial = 0
            if partial >= self.ECHO_PARTIAL_CUTOFF:
                print(f"YOU: (ignored, own echo) {t[:60]}")
                print(f"[VOICE] Echo detected (partial={partial}, lat={latency:.2f}s) — discarding: '{t[:60]}...'")
                return True

        return False

    def _is_exit_phrase(self, text):
        t = text.lower().replace("’", "'").strip().rstrip(".!?,")
        if t in self.EXIT_PHRASES_EXACT:
            return True
        # Ending on "stop" ("Y'all stop.", "Okay, don't listen. Stop.") ends the
        # conversation; "stop the timer" ends on its object, so it stays a command.
        words = "".join(c if c.isalnum() or c.isspace() else " " for c in t).split()
        # "don't stop" / "never stop" asks for the opposite.
        if words and words[-1] == "stop" and words[-2:-1] not in (["t"], ["dont"], ["not"], ["never"]):
            return True
        # Whole words in a short sentence only: as substrings, "see you" ended
        # "can you see youtube" and "thank you" ended "thank you, now open gmail".
        if len(words) > 6:
            return False
        norm = lambda s: " " + " ".join("".join(c if c.isalnum() or c.isspace() else " " for c in s).split()) + " "
        said = norm(t)
        return any(norm(kw) in said for kw in self.EXIT_KEYWORDS)

    @staticmethod
    def _strip_echo_prefix(text, tts_text=None):
        """The mic catches HOLO's last words and then the user ("Would you like me
        to click it? Yes, please click it."). The whole-line echo check keeps such
        lines because they hold real speech, so cut the echoed head off instead."""
        if tts_text is None:
            tts_text, tts_end = read_tts_state()
            if time.time() - tts_end > VoiceAssistantThread.ECHO_LATENCY_WINDOW_SEC:
                return text
        norm = lambda w: "".join(c for c in w.lower() if c.isalnum())
        words = text.split()
        heard = [norm(w) for w in words]
        said = " " + " ".join(n for n in (norm(w) for w in (tts_text or "").split()) if n) + " "
        # Match by content, not timing: speakers kept playing after speak()
        # returned, so echoes began >1 s "after" HOLO finished and the onset
        # check took them for the user ("Let me know.", "You can scroll through
        # the results."). A 3+ word run copied verbatim from HOLO's last reply,
        # from anywhere in it, is HOLO.
        for k in range(len(heard), 2, -1):
            if " " + " ".join(heard[:k]) + " " in said:
                print(f"YOU: (dropped own echo) {' '.join(words[:k])}")
                return " ".join(words[k:]).strip()
        return text

    def _dispatch_and_speak(self, text):
        """Send command to main loop, wait for reply, speak it.
        Returns the reply dict or None on failure."""
        text = self._strip_echo_prefix(text)
        if not text:
            return None
        req_id = time.time()
        try:
            command_queue.put_nowait({"type": "USER_COMMAND", "text": text, "source": "voice", "ts": req_id})
        except queue.Full:
            return None

        print(f"YOU: {text}")
        # Replies carry the id of the request they answer. Before, a slow task
        # (Gmail compose) outlived the 60 s wait, its late answer was handed to
        # the next question, and every reply after that was one request behind.
        deadline = time.time() + 120
        # Experimental, off by default: keep listening while HOLO works (it is
        # silent then, so the mic is free) and pass what is heard to the running
        # task: "stop", "no, the other one". Not yet tried on the real mic.
        listen = os.getenv("HOLODESK_LISTEN_WHILE_WORKING", "0") == "1"
        while True:
            try:
                reply = voice_reply_queue.get(timeout=1.0 if listen else max(0.1, deadline - time.time()))
            except queue.Empty:
                if listen and time.time() < deadline:
                    self._hear_while_working(req_id)
                    continue
                print("HOLO: (still working on that; I'll skip its answer if it comes late)")
                return None
            if isinstance(reply, dict) and reply.get("id") not in (None, req_id):
                print(f"HOLO: (skipped a late answer to an earlier request) {str(reply.get('text'))[:60]}")
                continue
            break

        if reply is None or (isinstance(reply, dict) and reply.get("text") is None):
            return None

        reply_text = reply["text"] if isinstance(reply, dict) else reply

        print(f"HOLO: {reply_text}")
        self._last_ai_response = reply_text
        speak(reply_text)
        time.sleep(1.5)
        print("[VOICE] Speech done — mic safe")
        return reply

    def _hear_while_working(self, started):
        brain = getattr(orchestrator, "brain", None)
        if brain is None or not brain.busy or time.time() - started < 4:
            return
        try:
            with mic as source:
                wav_path = self.record_with_vad(source, max_seconds=4.0, silence_ms=800)
            text = self.transcribe_command(wav_path) if wav_path else ""
            if text and len(text.split()) <= 12:
                print(f"YOU (while it works): {text}")
                brain.steer(text)
        except Exception as e:
            print(f"[VOICE] listening while working failed: {e}")

    def run(self):
        if not voice_available or mic is None:
            self.push_state("UNAVAILABLE")
            return

        while self.running:
            try:
                # --- STATE: IDLE / WAKE DETECTION ---
                if not self.detect_wake_word(0):
                    self.push_state("IDLE")
                    continue

                # --- STATE: LISTENING (record user speech) ---
                self.push_state("WAKE")
                with mic as source:
                    wav_path = self.record_with_vad(source, max_seconds=45.0, silence_ms=5000)

                # --- STATE: PROCESSING (transcribe) ---
                self.push_state("PROCESSING")
                if not wav_path:
                    self.push_state("IDLE")
                    continue
                try:
                    text = self._heard_text or self.transcribe_command(wav_path)
                finally:
                    if os.path.exists(wav_path):
                        os.unlink(wav_path)

                if not text or (len(text.split()) < 2
                                and not _answers_pending_confirmation(text)):
                    self.push_state("IDLE")
                    continue

                # --- DISPATCH, SPEAK, then CONVERSATION WINDOW ---
                result = self._run_commands(text)
                if result is None and not self.CONTINUOUS:
                    self.push_state("IDLE")
                    continue

                # --- 15-SECOND CONVERSATION WINDOW ---
                # Loop listening for follow-ups. Each record_with_vad call
                # listens for up to 5s. If the user stays silent for the
                # full 15s window, conversation ends naturally.
                conversation_end = float("inf") if self.CONTINUOUS else time.time() + self.CONVERSATION_WINDOW_SEC
                while time.time() < conversation_end and self.running:
                    self.push_state("IDLE")
                    with mic as source:
                        followup_wav = self.record_with_vad(
                            source,
                            max_seconds=self.FOLLOWUP_LISTEN_SEC,
                            silence_ms=self.FOLLOWUP_SILENCE_MS,
                        )

                    if not followup_wav:
                        continue

                    self.push_state("PROCESSING")
                    try:
                        followup_text = self._heard_text or self.transcribe_command(followup_wav)
                    finally:
                        if os.path.exists(followup_wav):
                            os.unlink(followup_wav)

                    # Strip here, not only at dispatch: a line that is all echo
                    # must keep the conversation open, and dispatch's None ends it.
                    followup_text = self._strip_echo_prefix(followup_text or "")
                    if not followup_text:
                        continue

                    print(f"[VOICE] Follow-up heard: '{followup_text}'")

                    # A one-word "yes" / "cancel" / "हुन्छ" answering a pending
                    # confirmation must reach the brain. Without this it would
                    # be dropped by the two-word minimum below, or "no" would
                    # be read as "end the conversation".
                    if _answers_pending_confirmation(followup_text):
                        result = self._dispatch_and_speak(followup_text)
                        if result is None:
                            break
                        conversation_end = time.time() + self.CONVERSATION_WINDOW_SEC
                        continue

                    if self._is_exit_phrase(followup_text):
                        print(f"YOU: {followup_text}   (ended the conversation)")
                        speak("Alright, I'm here if you need me.")
                        break

                    if len(followup_text.split()) < 2:
                        continue

                    if self._is_echo_of_ai(followup_text):
                        continue

                    result = self._run_commands(followup_text)
                    if result is None and not self.CONTINUOUS:
                        break
                    # Reset the window — each exchange gets another 15s
                    if not self.CONTINUOUS:
                        conversation_end = time.time() + self.CONVERSATION_WINDOW_SEC

                self.push_state("IDLE")

            except Exception as e:
                print(f"[VOICE] Error in voice loop (recovering): {e}")
                self.push_state("IDLE")
                time.sleep(0.5)


voice_thread = VoiceAssistantThread()
voice_thread.start()
print("[OK] Voice thread started")


# ===== SCREEN VISION HELPER (Step 7) =====
def analyze_screen(question: str = "What is on this screen? Explain it clearly."):
    """
    Run GPT-4o Vision in a background thread so the UI never freezes.
    Notifies the user before sending (privacy transparency).
    Speaks the result when done.
    """
    global is_analyzing_screen, screen_status_text, screen_status_timer

    if not SCREEN_VISION_AVAILABLE:
        threading.Thread(
            target=speak,
            args=("Screen vision is not set up yet. Add your OpenAI API key to the .env file.",),
            daemon=True
        ).start()
        return

    if is_analyzing_screen:
        return  # Already analyzing — don't stack calls

    def _run():
        global is_analyzing_screen, screen_status_text, screen_status_timer
        is_analyzing_screen = True
        screen_status_text = "Reading screen..."
        screen_status_timer = 300  # Show for ~5 seconds at 60fps

        # Tell the user we're about to capture — privacy transparency
        threading.Thread(
            target=speak,
            args=("Reading your screen now.",),
            daemon=True
        ).start()

        result = screen_agent.execute(question=question)

        if result["success"]:
            response = result["response"]
            screen_status_text = "Done."
            screen_status_timer = 180
        elif result.get("blocked"):
            response = result["response"]
            screen_status_text = "Blocked window."
            screen_status_timer = 180
        else:
            response = result["response"]
            screen_status_text = "Error."
            screen_status_timer = 180

        is_analyzing_screen = False
        # Speak the answer (runs async — UI keeps rendering)
        threading.Thread(target=speak, args=(response,), daemon=True).start()

    threading.Thread(target=_run, daemon=True).start()


#============MAIN LOOP============== 
''' everything happens inside the main loop  
like 60 times per second (FPS_CAP)''' 
running = True 
while running : 
    # 1 Handles events ( like closing the window) 
    # this checks : did the user click the X button to close the window? if yes, stop the loop. 
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            # An unexplained shutdown mid-session was invisible in quiet mode.
            print("EXIT: window closed (pygame QUIT event)")
            running = False

        # ===== STEP 6: ESC KEY TO EXIT (no title bar = no X button!) =====
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:  # ESC key pressed
                print("EXIT: ESC pressed")
                running = False

        # 2 Press spacebar to toggle voice command (still works as backup)
        if event.type == pygame.KEYDOWN: 
            if event.key == pygame.K_SPACE:
                voice_thread.request_wake()
            elif event.key == pygame.K_m:           # hand mouse on / off
                hand_control = None if hand_control else HandControl()
                print(f"[GESTURE] hand mouse {'on' if hand_control else 'off'}")
    
    # ===== MORNING BRIEFING — speak once on the first frame =====
    if frame_count == 1:
        _briefing = _db.get_pref("pending_briefing")
        if _briefing:
            _db.execute("DELETE FROM preferences WHERE key='pending_briefing'")
            threading.Thread(target=speak, args=(_briefing,), daemon=True).start()
            print(f"[Briefing] Speaking: {_briefing[:80]}...")

    # ===== STEP 8: READ FROM QUEUES (non-blocking — never waits) =====

    # Pull latest hand landmarks from vision thread
    try:
        latest_landmarks = landmark_queue.get_nowait()
    except queue.Empty:
        pass  # Keep last known value — cursor stays in place

    # Process any confirmed gesture events (V_GESTURE / OPEN_PALM)
    try:
        gesture = gesture_queue.get_nowait()

        if gesture == "V_GESTURE" and v_gesture_cooldown <= 0:
            print("[GESTURE] V_GESTURE — starting voice...")
            voice_thread.request_wake()
            v_gesture_cooldown = 45   # 1.5s at 30fps
            is_v_gesture_active = True

        elif gesture == "OPEN_PALM" and open_palm_cooldown <= 0:
            if is_scrolling:
                is_scrolling = False
                scroll_direction = 0
                print("[GESTURE] OPEN_PALM — scrolling stopped")
            if is_ai_speaking:
                stop_ai_speech()
                print("[GESTURE] OPEN_PALM — speech stopped")
            # Also stops a task that is still running: the loop ends between steps.
            _brain = getattr(orchestrator, "brain", None)
            if _brain is not None and _brain.busy:
                _brain.steer("stop")
                print("[GESTURE] OPEN_PALM — asked the running task to stop")
            open_palm_cooldown = 15   # 0.5s at 30fps

    except queue.Empty:
        pass

    # Voice thread / background threads -> main loop events
    while True:
        try:
            voice_event = response_queue.get_nowait()
        except queue.Empty:
            break

        if voice_event.get("type") == "VOICE_RETRY":
            voice_reply_queue.put({"text": "I didn't catch that", "prompt": False})
            voice_thread.request_wake()
        elif voice_event.get("type") == "VOICE_STATE":
            voice_ui_state = voice_event.get("state", voice_ui_state)
            audio_level = voice_event.get("level", audio_level)
        elif voice_event.get("type") == "TIMER_DONE":
            # Deliver timer completion into the voice thread's request/response channel.
            try:
                voice_reply_queue.put_nowait({"text": voice_event.get("text", "Timer done."), "prompt": False})
            except queue.Full:
                pass

    if hand_control:
        for what in hand_control.update(latest_landmarks, time.time()):
            if what[0] == "move":
                width, height = pyautogui.size()
                pyautogui.moveTo(1 + what[1] * (width - 3), 1 + what[2] * (height - 3), _pause=False)
            elif what[0] == "click":
                pyautogui.click(_pause=False)
            elif what[0] == "tab":
                pyautogui.hotkey("ctrl", "tab") if what[1] == "next" else pyautogui.hotkey("ctrl", "shift", "tab")
            else:
                pyautogui.press("volume" + what[1], _pause=False)

    # ===== CURSOR + PINCH + THUMBS (from latest_landmarks) =====
    # These stay in the main loop — they depend on cursor screen coords,
    # not on debounced gesture detection. PRESERVED from original code.
    if latest_landmarks is not None:
        lm = latest_landmarks.landmark

        # Cursor position from index fingertip (landmark 8)
        # NOTE: CameraThread already flips the frame with cv2.flip(frame, 1)
        # so landmarks are pre-mirrored. Do NOT do (1 - x) — that was the old
        # compensation for an unflipped frame and now reverses the mirror.
        index_tip = lm[8]
        cursor_x = int(index_tip.x * WINDOW_WIDTH)
        cursor_y = int(index_tip.y * WINDOW_HEIGHT)

        # Pinch: distance between thumb tip (4) and index tip (8)
        thumb_tip = lm[4]
        thumb_x = int(thumb_tip.x * WINDOW_WIDTH)
        thumb_y = int(thumb_tip.y * WINDOW_HEIGHT)
        distance = ((cursor_x - thumb_x) ** 2 + (cursor_y - thumb_y) ** 2) ** 0.5
        is_pinching = distance < 50

        # Finger state flags (needed for thumbs up/down detection)
        index_mcp  = lm[5]
        middle_tip = lm[12];  middle_base = lm[9]
        ring_tip   = lm[16];  ring_base   = lm[13]
        pinky_tip  = lm[20];  pinky_base  = lm[17]

        # Thresholds deliberately loose so thumb gestures work without
        # requiring a perfect fist — index/middle just need to be past base
        index_down  = index_tip.y  > index_mcp.y   + 0.02
        middle_down = middle_tip.y > middle_base.y  + 0.02
        ring_down   = ring_tip.y   > ring_base.y    + 0.01
        pinky_down  = pinky_tip.y  > pinky_base.y   + 0.01
        fingers_curled = index_down and middle_down and ring_down and pinky_down

        # ======= THUMBS UP / DOWN — toggle scroll (5-frame debounce) =======
        is_thumbs_up   = thumb_tip.y < index_mcp.y - 0.08 and fingers_curled
        is_thumbs_down = thumb_tip.y > index_mcp.y + 0.08 and fingers_curled

        if is_thumbs_up:
            thumbs_up_frames += 1
            thumbs_down_frames = 0
            if thumbs_up_frames >= THUMBS_REQUIRED_FRAMES and not is_scrolling:
                is_scrolling = True
                scroll_direction = 1
                thumbs_up_frames = 0
                print("[GESTURE] THUMBS UP — scrolling up")
        elif is_thumbs_down:
            thumbs_down_frames += 1
            thumbs_up_frames = 0
            if thumbs_down_frames >= THUMBS_REQUIRED_FRAMES and not is_scrolling:
                is_scrolling = True
                scroll_direction = -1
                thumbs_down_frames = 0
                print("[GESTURE] THUMBS DOWN — scrolling down")
        else:
            thumbs_up_frames = 0
            thumbs_down_frames = 0

        # Perform continuous scroll (every 3rd frame at 30fps ≈ 10 events/sec)
        if is_scrolling and frame_count % 3 == 0:
            pyautogui.scroll(scroll_direction * 200)

        # ======= PINCH / GRAB — drag card (PRESERVED) =======
        cursor_over_card = (card_x < cursor_x < card_x + card_width and
                            card_y < cursor_y < card_y + card_height)
        if is_pinching and cursor_over_card:
            is_grabbing = True
        elif not is_pinching:
            is_grabbing = False
        if is_grabbing:
            card_x = cursor_x - card_width // 2
            card_y = cursor_y - card_height // 2

        # Cooldown timers decrement once per frame
        if v_gesture_cooldown > 0:
            v_gesture_cooldown -= 1
        if open_palm_cooldown > 0:
            open_palm_cooldown -= 1

    else:
        # No hand in frame — release grab, reset all debounce counters
        is_pinching = False
        is_grabbing = False
        is_v_gesture_active = False
        thumbs_up_frames = 0
        thumbs_down_frames = 0
        
    # Voice commands are routed through OrchestratorAgent via command_queue.



    # ===== STEP 6: DON'T DRAW WEBCAM (process in background only) =====
    # We still process the frame for hand tracking above, but don't display it!
    # Black fill becomes transparent (color key mode)
    screen.fill((0, 0, 0))  # Fill entire screen with black (transparent)

    # ===== STEP 6: CUSTOM UI ELEMENTS (ONLY VISIBLE PARTS) =====
    
    # Hand detected = vision thread sent us real landmarks (not None)
    hand_detected = latest_landmarks is not None
    
    # ===== 1. GLOWING CURSOR (when hand detected) =====
    if hand_detected:
        # Draw multiple circles for "glow" effect (makes cursor visible on any background)
        pygame.draw.circle(screen, (100, 200, 255), (cursor_x, cursor_y), 25)      # Outer glow (light blue)
        pygame.draw.circle(screen, (0, 150, 255), (cursor_x, cursor_y), 18, 3)     # Middle ring (blue)
        pygame.draw.circle(screen, (255, 255, 255), (cursor_x, cursor_y), 8)       # Center dot (white)
    
    # ===== 2. GESTURE INDICATORS (top-right corner) =====
    status_font = pygame.font.Font(None, 32)
    status_y = 10
    
    if is_scrolling:
        if scroll_direction > 0:
            gesture_text = status_font.render("👍 SCROLLING UP", True, (0, 255, 100))  # Green
        else:
            gesture_text = status_font.render("👎 SCROLLING DOWN", True, (255, 100, 100))  # Red
        screen.blit(gesture_text, (WINDOW_WIDTH - 280, status_y))
        status_y += 30
    
    if is_v_gesture_active and voice_ui_state in ("WAKE", "LISTENING", "PROCESSING"):
        gesture_text = status_font.render("✌️ VOICE ACTIVE", True, (255, 255, 0))  # Yellow
        screen.blit(gesture_text, (WINDOW_WIDTH - 250, status_y))
        status_y += 30
    
    # ===== 3. VOICE OVERLAY STATE =====
    overlay_font = pygame.font.Font(None, 48)
    small_overlay_font = pygame.font.Font(None, 30)
    pulse = abs((frame_count % 40) - 20) / 20
    mic_color = (120, 120, 120) if voice_ui_state == "IDLE" else (0, 200 + int(55 * pulse), 0)
    pygame.draw.circle(screen, mic_color, (80, WINDOW_HEIGHT - 80), 22, 3)

    if voice_ui_state in ("WAKE", "LISTENING"):
        listening_text = overlay_font.render("Listening...", True, (0, 255, 0))
        screen.blit(listening_text, listening_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))
        bar_w = int(220 * max(0.1, audio_level))
        pygame.draw.rect(screen, (0, 255, 120), (WINDOW_WIDTH // 2 - 110, WINDOW_HEIGHT // 2 + 35, bar_w, 12), border_radius=6)
    elif voice_ui_state == "PROCESSING":
        thinking = overlay_font.render("Thinking...", True, (120, 220, 255))
        screen.blit(thinking, thinking.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))
        pygame.draw.circle(screen, (120, 220, 255), (WINDOW_WIDTH // 2 + 110, WINDOW_HEIGHT // 2), 8 + int(8 * pulse))
    elif voice_ui_state == "SPEAKING":
        speaking = small_overlay_font.render("HoloDesk speaking... (Palm to stop)", True, (255, 120, 255))
        screen.blit(speaking, (WINDOW_WIDTH - 390, WINDOW_HEIGHT - 40))
    elif voice_ui_state == "UNAVAILABLE":
        unavailable = overlay_font.render("Voice unavailable", True, (255, 120, 120))
        screen.blit(unavailable, unavailable.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))

    # What HoloDesk is doing, in words. Read from the disk twice a second.
    if frame_count % 15 == 0:
        live_line = live.now()
    if live_line:
        screen.blit(small_overlay_font.render(live_line[:90].encode("latin-1", "replace").decode("latin-1"), True, (200, 230, 255)), (120, WINDOW_HEIGHT - 92))

    # ===== 4. SCREEN VISION STATUS (Step 7) =====
    if screen_status_timer > 0:
        screen_status_timer -= 1
        sv_font = pygame.font.Font(None, 30)
        if is_analyzing_screen:
            # Pulsing cyan while GPT-4o is thinking
            pulse = abs((frame_count % 60) - 30) / 30  # 0.0 to 1.0
            r = int(0 + 100 * pulse)
            sv_color = (r, 220, 255)
        else:
            sv_color = (100, 255, 180)  # Green when done
        sv_text = sv_font.render(f"[Vision] {screen_status_text}", True, sv_color)
        screen.blit(sv_text, (10, WINDOW_HEIGHT - 65))
    
    # ===== 5. STATUS DOT (bottom-left: green = working, red = no hand) =====
    status_dot_color = (0, 255, 0) if hand_detected else (255, 0, 0)  # Green or red
    pygame.draw.circle(screen, status_dot_color, (20, WINDOW_HEIGHT - 20), 8)
    
    # ===== 6. FPS COUNTER (optional, top-left, small) =====
    fps = clock.get_fps()
    small_font = pygame.font.Font(None, 24)
    fps_text = small_font.render(f"FPS: {int(fps)}", True, (150, 150, 150))  # Gray
    screen.blit(fps_text, (10, 10))
    
    # ===== 7. ESC KEY HINT (bottom-right) =====
    hint_font = pygame.font.Font(None, 20)
    esc_hint = hint_font.render("Press ESC to exit", True, (100, 100, 100))  # Dark gray
    screen.blit(esc_hint, (WINDOW_WIDTH - 150, WINDOW_HEIGHT - 25)) 

    # ===== STEP 6: RE-ASSERT ALWAYS-ON-TOP (every 60 frames = once per second) =====
    # Windows might try to remove always-on-top when other apps request focus
    # So we re-apply it periodically to ensure it stays on top!
    if WIN32_AVAILABLE and hwnd and frame_count % 60 == 0:
        try:
            win32gui.SetWindowPos(
                hwnd,
                win32con.HWND_TOPMOST,
                0, 0, 0, 0,
                win32con.SWP_NOMOVE | win32con.SWP_NOSIZE
            )
        except Exception:
            pass  # Silently fail if window handle is invalid

    #8. Update display
    pygame.display.flip() # update the display to show the new frame
    clock.tick(FPS_CAP)
    frame_count += 1  # Increment frame counter

# ==============CLEAN UP==============
voice_thread.running = False
camera_thread.stop()
vision_thread.stop()
pygame.quit()
# A closed overlay left python.exe alive holding ~870 MB (a worker thread kept
# the process up), and the next start died with "mkl_malloc: failed to allocate".
os._exit(0)
