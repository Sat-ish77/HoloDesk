# HoloDesk: low latency, low cost

December 21, 2026. Branch `low-latency`, not merged. The live HoloDesk was not restarted and still runs the old code.

## Result

- Known commands are free. Most answer in under 0.2 s on the laptop.
- A spoken command is understood 0.7 s after the last word. Before, HoloDesk waited 5 s of silence and then transcribed.
- "Stop" ends a running task in 0.05 s or less, even while a model is thinking.
- A new Telegram message always waits its turn.
- Job judging no longer needs Telegram Web or the Muse side panel.
- 430 tests pass. All dry runs together cost about $0.065. Nothing was submitted or sent to anyone.

## Measured on the laptop

Telegram was a stand-in in these runs: the live HoloDesk owns the real bot, and only one program may read it. The real network adds about 0.13 s each way once connected (2.2 s for the first contact).

| What | Time | Paid calls | Cost |
|---|---|---|---|
| "scroll down" | 0.14 s | 0 | $0 |
| "ss" (screenshot) | 0.14 s, before 7 to 8 s | 0, before 2 | $0, before about $0.0034 |
| "cost", "what are you doing" | under 0.01 s | 0 | $0 |
| "switch to notepad" | 0.04 s | 0 | $0 |
| "status" | 1.15 s | 0 | $0 |
| "open notepad", until its window is there | 2.0 s | 0 | $0 |
| Voice: known command, last word to understood | 0.7 s | 0 | $0 |
| Voice: other sentence, last word to understood | 1.2 s | 0 | $0 |
| Voice: "Open notepad and write a ..." | Notepad opens 1.2 s before the sentence ends | 0 | $0 |
| Short question to the small model | 1.7 s | 1 | $0.0004 to $0.003 |
| Stuck screen, one picture | 2.9 s | 1 | $0.0010 |
| The same screen again | 0.13 s | 0 | $0 |
| Reading a window's controls | 1.0 s | 0 | $0 |
| Muse judges 9 jobs | 17 s | 1 | $0.0104 |
| Resume and letter for one job | 34 s | 2 | $0.0174 |
| One form to preview | 60 s, first try 81 s | 1 | $0.0060 to $0.0084 |
| Typing the form's fields only | 6 to 10 s | 0 | $0 |

The form step is not fast yet. Muse's answer takes 11 to 14 s of it; the rest is mostly the employer's page and ElevateU loading.

## Proof you asked for

| Proof | Result |
|---|---|
| Two Telegram messages queue | Yes. The second got "Queued as #2, place 1" and was answered after the first |
| Stop interrupts at once | Yes, 0.01 to 0.05 s. The next task then ran by itself |
| Cap stop | Yes. With $0.25 used: refused in 0.07 s, no paid call. Known commands still work |
| One form to preview, no submit | Yes. A real employer's form, 25 fields, picture and receipt written, Submit switched off. Eight answers were stand-ins from a throwaway copy |
| Exact resume | Yes. The file in the employer's page was byte for byte `data/resume/master.pdf` |
| Claude Code prompts | Yes, on a pretend window. `git status` allowed in 0.8 s; `rm -rf build` pictured and not touched |

## Where the money goes

Every paid call passes the same limits: $0.25 a day, $1 after your tap, $0.10 a task, $7 a month, warning at 80%, stop at 100%.

| Call site | Model | Used for | Speed |
|---|---|---|---|
| `brain/engine.py`, the task loop | gpt-5.4-mini; gpt-5.5 for at most 2 turns when stuck | your requests | 1.2 to 2.6 s |
| `brain/engine.py`, final check | gpt-5.4-mini | is it really done | not timed |
| `brain/engine.py`, memory and diary | gpt-5.4-mini | facts about you; now only when you speak about yourself | not timed |
| `brain/tools/desktop.py`, `look_at_screen` | gpt-5.4-mini, before gpt-4o | reading the screen | 2.0 s |
| `connectors/openai_client.py` | gpt-4o | reserve for the line above | not used |
| `agents/task_agent.py` | gpt-4o-mini | old planner | 1 call today |
| `brain/tools/computer.py` | claude-haiku-5-5 | mouse control when all else fails | never run live |
| `jobs/muse.py`, `kit.py`, `answers.py` | muse-spark-1.3 | judging, letters, form answers | 11 to 20 s |
| `speech/stt.py` | whisper-large-v3 on Groq | your voice, free tier | 0.2 to 0.3 s |

Claude Code and Codex run on your plans, never on an API key.

December 19 to 21, dry runs included: gpt-5.5 $0.61 in 13 calls, muse-spark-1.3 $0.14 in 16, gpt-5.4-mini $0.07 in 36. The 13 gpt-5.5 calls were most of the money, all from before the limits.

## What changed

1. **Instant commands.** Screenshot, status, cost, pause, stop, switch window or tab, click a named button, type a saved fact, open a folder. A named button is clicked only when exactly one has that name, and risky ones still ask.
2. **Getting ready while you talk.** Pauses are read as they happen. An app named first opens at once. Nothing risky starts before you finish.
3. **Screen.** Window and page controls first. An unchanged screen is never sent twice in a task; a small change sends only that part.
4. **Telegram.** One status message per task that changes in place. `/pause`, `/continue`, `/skip`, `/change ...`, `/receipt`, `/watch`, `/tabs`. `/cost` shows model, tokens, seconds and what is left.
5. **Jobs.** Rules drop what can't be filled, then Muse judges in one call. If Muse is out of reach, the best matches become cards and say so. `/muse ask` still offers the side panel.
6. **Resume.** Layout 1 is your own file, 2 is plain for Workday-type sites, 3 is impact first and the default. The layout you pick with Edit is now kept for the next cards.
7. **Receipts.** Task, time, wait, cost, steps, result, approval and pictures. For forms, only the names of the fields.
8. **Claude Code and Codex.** When a plan runs out, HoloDesk carries on by itself after it resets. `/watch <repo>` watches one window you opened, for 8 hours at most.
9. **Health.** Heat is now reported, next to battery, unplugged, disk, memory, locked and back online.

## Not proven yet

- The real microphone. Voice was measured with a recorded computer voice through the overlay's own recording loop.
- The real bot on your phone with this version.
- `/watch` on a real Claude Code or Codex window, and carrying on after a real plan reset. A reset that comes after HoloDesk restarts is forgotten; `/claude resume` does it by hand.
- Muse called all 8 fillable jobs "applicable". It is told to leave doubts to you, so your own look at each card still matters.
- A stopped task shows the most it could have cost, not the real cost, because the answer had not arrived.
- Gestures were not changed or measured. LinkedIn was not touched.

## Old tabs

Left open: three job forms from December 19, one Meta AI page and one more job form. One of the forms holds a written answer of about 200 letters. `/tabs` lists old forms and closes them only on your tap.

## To go live

After approval: merge `low-latency`, restart HoloDesk, then try "ss", a voice command and one form from the phone. The spending record gained one column, which the old version ignores, so going back is safe.
