# HoloDesk guide

How to use it today. "Tested" means it was run for real on the laptop. "Not tested" means the code is there, but nobody has checked it in front of the camera or microphone lately.

HoloDesk has two halves. You can run either one, or both.

| | What it is | Starts |
|---|---|---|
| **Background helper** | No window. Listens to Telegram, runs tasks, watches the laptop | By itself when you sign in to Windows |
| **Desktop app** | See-through window with microphone, camera and spoken replies | When you start it |

## Start and stop

Start the desktop app:

```powershell
cd C:\Users\Dipendra\Desktop\holodesk-main; python app\main.py
```

Close it with **Esc** (click its window first).

Restart the background helper:

```powershell
Stop-ScheduledTask 'HoloDesk Daemon'; Start-ScheduledTask 'HoloDesk Daemon'
```

Turn it off until you next sign in:

```powershell
Stop-ScheduledTask 'HoloDesk Daemon'
```

## Voice (desktop app)

1. Press **Space**, show a **peace sign**, or say **"hey holo"** or **"hey desk"**.
2. Say what you want, in English or Nepali.
3. It keeps listening after each answer, so you don't need to wake it again.

- **Chain commands** with "and then" or "after that": "open Notepad and then search for MCP".
- **End the conversation:** "that's all", "stop listening", "go to sleep", "goodbye", "pugyo".
- **Stop it while it talks or works:** show an open palm. It does not hear you while it is speaking.

## Gestures (desktop app, needs the camera)

| Gesture | What it does |
|---|---|
| Peace sign | Starts listening |
| Open palm | Stops scrolling, speech and the running task |
| Thumbs up / thumbs down | Scrolls up / down until you show a palm |
| Point | Moves a dot inside the HoloDesk window, **not** your mouse |
| Pinch | Drags the card in the HoloDesk window, **not** other apps |

**Hand mouse.** Press **M** in the HoloDesk window to turn it on or off. It starts off.

| Gesture | What it does |
|---|---|
| Point | Moves the real mouse |
| Pinch while pointing | Clicks once |
| Three fingers up, move sideways | Next / previous tab |
| Three fingers up, move up or down | Volume up / down |

## Things to say or type

These run at once, with no AI call:

- "open ChatGPT" (or Chrome, Notepad, Claude, Codex, any Start menu app)
- "scroll down", "volume up", "mute", "next tab", "go back", "refresh", "new tab"
- "take a screenshot"
- "what's using my RAM", "free up memory" (asks before closing anything)

Anything else goes to the AI: "email Asha that I'm running late", "remind me at 6 to call home", "what's on my screen".

## Telegram

Send text or a voice note to your bot. Only your account is obeyed.

| Command | What it does |
|---|---|
| `/status` | Laptop health |
| `/screenshot` | Picture of the screen |
| `/ram` | What uses memory, and what is safe to close |
| `/stop` | Refuse every action until `/resume` |
| `/resume` | Work again |
| `/log` | The last actions it ran |
| `/hunt` | Finds jobs now, filters them and posts them for Muse |
| `/muse` | Posts the jobs that still wait for Muse |
| `/muse end` | Takes the Telegram tab back from Muse |
| `/cards` | Opens the job cards on the laptop |
| `/report` | Today's jobs, people written to, follow-ups and AI cost |
| `/cost` | What the AI cost today and this month, per task |
| `/reach_N` | Finds the right people at a company you applied to |
| `/jobs` or `/jobs data analyst` | Ranked jobs from ElevateU |
| `/apply_1` | Fills that job's form and shows you a picture |
| `/submit_N` / `/skip_N` | Send that exact form, or drop it |
| `/followups` | Who to write to again, 7 days after applying |
| `/claude`, `/codex` | Run a coding task in one of your repos |
| `/night` | What it will code tonight, and what it did last night |
| `/night add repo: task \| test: command` | Adds a small coding task for tonight |
| `/tasks`, `/cancel_N`, `/retry_N` | The task queue |
| `/help` | The full list |

## How Muse decides

1. A hunt saves its jobs in `data/bridge/inbox.json` and posts them in this chat.
2. Tap **Ask Muse**. HoloDesk opens this chat in Telegram Web in its Chrome and asks the Muse extension's side panel to judge them. This is free and does not touch the AI limits.
3. Muse writes its decision into the chat as one message. HoloDesk saves it in `data/bridge/outbox.json` and closes the Telegram tab.
4. Only jobs Muse calls applicable, on the employer's own form, become cards. The rest are skipped: aggregators like Adzuna, forms it can't fill, no sponsorship, poor fit. You see each reason, and `data/bridge/log.jsonl` keeps it.

**While Muse has the tab it can't approve anything for you.** Its taps look the same as yours, so for that time the chat takes only its decision, `/stop` and `/muse end`. Submit, send and every other order are refused, from your phone too. It ends when Muse answers, or after 5 minutes.

What it needs in HoloDesk's Chrome: Telegram Web signed in, and Muse's side panel open. If the panel is closed, click the Muse icon there once.

Muse can read everything in this chat while the tab is open. HoloDesk never gives it the Telegram token, a login or a key. Don't ask Muse yourself to press Submit or Yes in Telegram: outside a review HoloDesk would take that as your own tap.

## Job cards

Each card shows the job, pay, sponsorship evidence, your resume and letter, people to write to and the link. Tap one:

- **Apply** fills the form and shows you a picture. It is sent only when you then tap **Submit**.
- **Skip** drops the job for good.
- **Edit** changes the resume layout (1, 2 or 3) or the letter.

If a form asks something new, you get all the questions in one message. Reply "1 yes 2 no". It remembers your answers.

Applied on the company's site yourself? Tap **I applied myself** so it moves on to the people.

**Muse** (Meta's AI), through its paid API, also writes the letters, fills open form answers and judges people. Your resume facts, form facts and the job text go to Meta for that. Fixed rules check everything it returns. Without money or a connection, plain versions are used.

## Writing to recruiters

After you apply, it looks on LinkedIn for a recruiter, HR, a hiring manager and alumni of your school, and sends you one card per person with the note, your resume and letter.

- **Yes, send** sends exactly that text as a LinkedIn invitation. A changed note needs a new yes.
- **No** drops them. **Edit** changes the note: `/reword_3 shorter`, `/reword_3 Hi Ana, ...`, or `/reword_3 ana@company.com` to send it by Gmail.
- Three people per company at most, nine messages a day, and a reminder after 7 days.
- It says you share a school only after reading it in that person's Education section.
- If LinkedIn shows a limit or a check, everything stops until you look and tap `/unpause`.

LinkedIn does not allow tools like this and can limit an account that uses one. The small numbers lower that risk; they do not remove it.

## HoloDesk or ElevateU's Auto Apply?

Use HoloDesk and keep ElevateU's Auto Apply **paused**. Both can fill forms, and running both could work on the same job. HoloDesk uses your ElevateU job list, profile and saved answers, but builds the resume from your real one. You don't need to connect the extension.

## What it does by itself

| When | What |
|---|---|
| 1 to 5 am | Coding tasks from `data/backlog.md`, at most 3, on separate branches. It never pushes |
| From 6 am | One job hunt |
| 9 am | Morning brief |
| From 7 pm | Daily report |
| While you are away | Opens up to 2 programs you usually use at that hour, after it has seen the habit on 3 days |

It learns program names and hours only, and keeps them on this laptop. To turn parts off, put `HOLODESK_PLANNER_OFF=hunt,night,report,open` in `.env`.

## AI cost limits

These are written in the code. `.env` can lower them, never raise them.

| Limit | Amount |
|---|---|
| Per day | $0.25 |
| Per day after you tap **Allow up to $1.00 today** | $1.00, that day only |
| Per task | $0.10 |
| Per month | $7.00 |

- Before each AI call it books the most that call can cost. If that does not fit, the call is not made.
- At 80% you get a Telegram warning. At the limit the AI stops. Opening apps, volume, screenshots and other simple commands keep working and cost nothing.
- `/cost` shows today, this month, and the cost of each task. The evening report has it too.
- It counts OpenAI, Muse and Claude calls together. Groq's free speech to text costs nothing. `/claude` and `/codex` use your plans, not the API.
- The small model does the work. The strong one gets two turns at most, after two failed steps or a failed check.
- It reads a window's controls or the page before it takes a picture of the screen.

## When it asks first

- **No question:** opening apps, looking things up, status, screenshots, searching.
- **One plain question per task:** deleting, sending, closing programs, publishing, installing.
- **Always your tap:** submitting a job application.

## What works today

| | Status |
|---|---|
| Opening apps, status, screenshot, RAM check | Tested |
| `/claude` and `/codex` coding tasks | Tested |
| Job search and form filling, stopping before submit | Tested |
| Reminders, Gmail and Calendar alerts | Tested |
| Coming back after a crash | Tested, about 15 seconds |
| Voice notes | Tested with a computer-made voice, not yours |
| Job filters | Tested on 598 real job posts |
| A whole `/hunt` on the real ElevateU | Tested before Muse was added to it: 54 jobs read, about 3 minutes |
| Opening this chat in Telegram Web and typing into Muse's real side panel | Tested, not sent |
| Filling a real form (Palantir) up to the preview | Tested, not submitted |
| Resume and letter | Tested with the real AI, about 2 cents each job |
| Finding people on LinkedIn, with proof of a shared school | Tested, reading only |
| The daily cost stop | Tested for real: the call was refused and cost nothing |
| Night coding | Tested with one small real task |

## What does not work, or is not proven

- **Pressing Submit on a real company's form:** never tested, on purpose. Check the first one closely.
- **Sending a real LinkedIn note or recruiter email:** tested on pretend pages only. Check your first one on LinkedIn.
- **Muse's answers,** in its side panel and through the API: tested with a stand-in, not yet with the real one.
- **Mouse control by picture:** now uses a much cheaper model, not tried live yet.
- **Resume layout 1 (your MTX resume):** missing. Save it as `data\resume\master.pdf`. Layouts 2 and 3 work.
- **Resumes from ElevateU can be made up,** so HoloDesk makes its own from your real one.
- **The hand mouse:** tested with made-up hand positions only, not a camera.
- **Voice and gestures in a real room:** not tested since the last changes.
- **Coming back after a full reboot:** not tested. Windows must sign in by itself, or you sign in first.
- **Phone calls (Twilio):** not set up.
- **While the laptop sleeps or has no Wi-Fi,** it cannot answer you.
