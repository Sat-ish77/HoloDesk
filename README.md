# HoloDesk

**A transparent, always-on-top AI overlay for Windows, driven by hand gestures and voice.**

HoloDesk floats above every app. Wave a peace sign to talk to it, point to move the cursor, give a thumbs-up to scroll, and ask it what's on your screen. It runs on a regular laptop: **no GPU required**.

![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Platform: Windows](https://img.shields.io/badge/platform-Windows-blue) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-yellow)

---

## Features

| | Feature | How it works |
|---|---|---|
| ✋ | **Hand cursor** | MediaPipe tracks 21 hand landmarks; your index finger drives the cursor |
| ✌️ | **Gesture-activated voice** | Peace sign → speak once → mic turns off (no always-on listening) |
| 🎙️ | **Local speech-to-text** | `faster-whisper` on CPU, with auto-gain and VAD tuning; optional Moonshine fallback |
| 🧠 | **AI chat** | Anything that isn't a command goes to an LLM via Groq |
| 👁️ | **Screen vision** | "What's on my screen?", "explain this error", "explain this code" → GPT-4o Vision |
| 🖥️ | **Desktop tasks** | Open apps and sites, timers, weather, screenshots, window control, shutdown/restart |
| 🧭 | **Multi-intent orchestrator** | One command can trigger several agents, run in parallel when it makes sense |
| 📊 | **Habit memory + morning briefing** | Optional background logger records app usage locally; HoloDesk narrates a briefing on startup |
| 🔊 | **Interruptible speech** | Windows SAPI TTS; an open palm stops it instantly |
| 👻 | **Transparent overlay** | Color-key transparency via `pywin32`, always on top |

---

## Quick start

> **Requirements:** Windows 10/11, Python 3.11+, a webcam and a microphone.

```powershell
git clone https://github.com/Sat-ish77/HoloDesk.git
cd HoloDesk

python -m venv .venv
.venv\Scripts\activate
pip install -r requirement.txt

copy .env.example .env      # then add your keys
python app/main.py
```

Run from a terminal, not an IDE debug button (debugpy can drop the connection and crash the overlay).

Optional:

```powershell
python app/main.py --demo   # seeds 14 days of sample usage data so the briefing has something to say
python start_logger.py      # background app-usage logger that feeds the habit memory
```

### API keys

| Variable | Used for | Required? |
|---|---|---|
| `GROQ_API_KEY` | Chat + morning briefing | Yes ([free tier](https://console.groq.com)) |
| `OPENAI_API_KEY` | Screen vision (GPT-4o) | Only for screen features; falls back gracefully if missing |

### Voice tuning (optional `.env` settings)

| Variable | Default | What it does |
|---|---|---|
| `HOLODESK_VOICE_DEBUG` | `0` | Print RMS / VAD / Whisper confidence logs |
| `HOLODESK_AUTO_GAIN` | `1` | Normalize quiet microphones |
| `HOLODESK_AUTO_GAIN_TARGET_RMS` | `220` | Target loudness for auto-gain |
| `HOLODESK_INPUT_GAIN` | `1.0` | Manual gain multiplier |
| `HOLODESK_VAD_START_THRESHOLD` | `240` | Energy needed to start recording |
| `HOLODESK_WHISPER_NO_SPEECH_THRESHOLD` | `0.55` | Reject silence/noise transcripts |
| `ENABLE_MOONSHINE_FALLBACK` | `0` | Use Moonshine when Whisper is unsure (needs `MOONSHINE_MODEL_PATH`) |

---

## Controls

### Gestures

| Gesture | Action |
|---|---|
| ✌️ Peace sign | Start a voice command (single use) |
| 🤏 Pinch | Grab / drag |
| 👍 Thumbs up (once) | Start scrolling up (stays on) |
| 👎 Thumbs down (once) | Start scrolling down (stays on) |
| ✋ Open palm | Stop scrolling **and** stop AI speech |

### Example voice commands

- "What's on my screen?" / "Explain this error" / "Explain this code"
- "Open Chrome" / "Open YouTube" / "Open notepad"
- "Set a timer for 10 minutes" / "What's the weather?"
- "Take a screenshot" / "Close window" / "Minimize"
- "Scroll down" / "Stop"
- Anything else → AI answers out loud

---

## Architecture

```
 Webcam ──► core/camera_thread ──► core/vision_thread ──► vision/gesture_detector
                                                               │
 Mic ──► VAD + auto-gain ──► faster-whisper (CPU) ◄────────────┘ (peace sign starts listening)
                                   │
                                   ▼
                        core/queues.command_queue
                                   │
                                   ▼
                       agents/orchestrator  (intent detection, parallel dispatch)
            ┌──────────────┬───────────────┬────────────────┬─────────────────┐
            ▼              ▼               ▼                ▼
       task_agent     screen_agent     chat_agent      memory_agent
     (apps, timers,   (GPT-4o vision)   (Groq LLM)     (SQLite habits,
      web, system)                                      morning briefing)
                                   │
                                   ▼
                    voice_reply_queue ──► SAPI TTS + Pygame overlay
```

```
HoloDesk/
├── app/            # main.py (overlay + voice loop), startup.py (briefing, --demo seeding)
├── agents/         # orchestrator, task, screen, chat, memory, morning_briefing
├── connectors/     # Groq and OpenAI clients
├── core/           # camera/vision threads, shared queues
├── vision/         # gesture detection
├── storage/        # thread-safe SQLite wrapper + schema
├── start_logger.py # standalone habit logger
└── PROJECT_STATE.md  # detailed build log and design decisions
```

All usage data stays local in `data/holodesk.db` (git-ignored). Screen vision applies a privacy blocklist before any screenshot leaves your machine.

---

## Roadmap

- [ ] Phone remote control (text/voice from your phone → actions on the laptop)
- [ ] Outbound briefing calls (Twilio)
- [ ] Nepali language understanding
- [ ] Browser automation agent (Playwright)
- [ ] Slide-in chat panel UI
- [ ] Cross-platform support (macOS/Linux)

---

## Contributing

Issues and pull requests are welcome. Good places to start:

- Gesture accuracy in different lighting conditions
- New task-agent intents (see `agents/orchestrator.py` → `_detect_intents`)
- Making the overlay work on macOS/Linux

Please open an issue first for larger changes. Never commit `.env` or anything in `data/`.

---

## Acknowledgments

[MediaPipe](https://developers.google.com/mediapipe) · [faster-whisper](https://github.com/SYSTRAN/faster-whisper) · [Groq](https://groq.com/) · [Pygame](https://www.pygame.org/) · [OpenAI](https://platform.openai.com/)

## License

[MIT](LICENSE) © 2026 Satish Wagle
