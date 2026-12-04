# Live task eval

Ten real tasks through the real model and real Chrome, each with a machine check.

    python scripts\live_tasks.py --email you@example.com     # all ten; 3, 4, 8 send mail to this address
    python scripts\live_tasks.py --only 1,5,10               # the tasks that need no login

Before running: `.env` has the model key, the "HoloDesk Automation" Chrome is logged in to Gmail and
Facebook, nothing private is on screen. Results are written to `evals/LIVE_RESULTS.md` (pass, time,
proof per task). A task counts only when its check passes, not when the model says it is done.
