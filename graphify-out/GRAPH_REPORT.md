# Graph Report - holodesk-main  (2026-12-19)

## Corpus Check
- 123 files · ~126,585 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .example 1, .jsonl 1)

## Summary
- 2275 nodes · 5818 edges · 140 communities (95 shown, 45 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 536 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0a193f2b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- desktop.py
- say
- TaskAgent
- test_speech.py
- .ensure_page
- MemoryStore
- people.py
- MemoryAgent
- 🧠 HoloDesk
- test_remote.py
- _Task
- OrchestratorAgent
- VoiceAssistantThread
- Database
- main.py
- ._muse
- HoloDesk Project State
- GestureDetector
- computer.py
- os
- GroqClient
- re
- live_tasks.py
- job_apply.py
- ToolContext
- 12. Production Checklist — Every Step
- Holodesk v2 full architecture.md
- Risk
- 5. Agent System — Every Agent Explained
- 4. Threading Model — The Foundation
- FakeLocator
- _outcome
- 14. 3-Week Sprint Plan
- 15. Division of Work
- 7. API Strategy — Which AI for What
- 8. UI Architecture
- 9. Security & Privacy — Technical Guarantees
- 11. Background Processing — What's Real
- 1. What We Are Building
- 3. Full System Architecture
- 6. Data Architecture — Memory & Privacy
- test_page_map.py
- reminders.py
- Meter
- NoToken
- FakePage
- test_bridge.py
- bench_remote.py
- test_integration.py
- serve
- ReplyEngine
- ui.py
- HoloDesk (brain v3)
- Handoff round 3: interact with any page element, not per-site selectors
- fill_in
- test_browser_tools.py
- Tasks
- browser.py
- gmail.py
- test_outreach.py
- FakeElement
- playwright_controller.py
- ToolError
- helpers.py
- with_page
- CodeBridge
- login_autofill
- muse.py
- ApplyError
- test_ui_loop.py
- test_phone.py
- alerts.py
- daemon.py
- Monitors
- _LazyPlaywright
- live_tasks.md
- TelegramSender
- JobApply
- Store
- own_meter
- test_code_bridge.py
- paid
- vision_thread.py
- test_routine.py
- _frozen_tabs
- shift
- FakeBrowser
- Planner
- HoloDesk guide
- test_tasks.py
- JobAgent
- Night
- run_evals.py
- _gmail_draft
- HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)
- test_instant.py
- build_engine
- Blocked
- test_job_apply.py
- speak
- _join_spelled
- Tool
- generate_briefing
- 4. Every problem found live, its root cause, the fix (non-email)
- is_yes
- FakeTelegram
- FakeDisplay
- FakeKeyboard
- used_percent
- resolve_models
- test_alerts.py
- test_two_calls_at_the_same_moment_cannot_book_the_same_cents
- Third-party notices
- write
- judge
- run_task
- tab
- .__init__

## God Nodes (most connected - your core abstractions)
1. `ToolContext` - 99 edges
2. `ToolError` - 97 edges
3. `say()` - 92 edges
4. `make_engine()` - 89 edges
5. `call()` - 80 edges
6. `Risk` - 67 edges
7. `Reply` - 58 edges
8. `TaskAgent` - 55 edges
9. `ReplyEngine` - 55 edges
10. `Tool` - 48 edges

## Surprising Connections (you probably didn't know these)
- `Step 7: Screen Vision (NEW)` --references--> `analyze_screen()`  [INFERRED]
  PROJECT_STATE.md → app/main.py
- `4. What I (Claude Opus, local) fixed this round. Review briefly` --references--> `_join_spelled()`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `1. Goal (the user's words, condensed)` --references--> `Reply`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `Risks` --references--> `computer_task()`  [INFERRED]
  docs/DESIGN_AGENT_LOOP.md → brain/tools/computer.py
- `3. Your task: think first, then build ONE general loop` --references--> `computer_task()`  [INFERRED]
  docs/HANDOFF_ROUND4.md → brain/tools/computer.py

## Import Cycles
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 4-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`

## Communities (140 total, 45 thin omitted)

### Community 0 - "desktop.py"
Cohesion: 0.12
Nodes (30): build(), clipboard(), close_app(), _find_window(), _focus(), focus_window(), _foreground_title(), _from_task_agent() (+22 more)

### Community 1 - "say"
Cohesion: 0.08
Nodes (67): detect_language(), _is_stop(), Reply, ToolCall, call(), make_engine(), record(), handler() (+59 more)

### Community 2 - "TaskAgent"
Cohesion: 0.05
Nodes (3): ScreenAgent, TaskAgent, OpenAIClient

### Community 3 - "test_speech.py"
Cohesion: 0.06
Nodes (25): TwilioPhone, CloudSTT, _drop_prompt_echo(), _env(), _looks_like_silence(), _prompt(), transcribe_command(), clean_for_speech() (+17 more)

### Community 4 - ".ensure_page"
Cohesion: 0.19
Nodes (3): PlaywrightController, _tab_visibility(), _visible_page()

### Community 5 - "MemoryStore"
Cohesion: 0.11
Nodes (16): MemoryStore, _norm(), _overlap(), redact(), redact_obj(), tokenize(), note(), test_audit_keeps_structure_and_redacts_values() (+8 more)

### Community 6 - "people.py"
Cohesion: 0.13
Nodes (11): find(), read(), job_(), LinkedInStop, read_people(), _school(), school_line(), searches() (+3 more)

### Community 7 - "MemoryAgent"
Cohesion: 0.07
Nodes (3): _get_active_window(), _is_blocked(), MemoryAgent

### Community 8 - "🧠 HoloDesk"
Cohesion: 0.08
Nodes (23): Adding a tool, Architecture, First run, HoloDesk Brain v3, Nepali, Phone setup (5 minutes), Running 24/7, What changed (+15 more)

### Community 9 - "test_remote.py"
Cohesion: 0.31
Nodes (18): drain(), FakeSTT, make_bridge(), test_a_message_sent_while_a_task_runs_is_its_own_task_and_only_stop_reaches_it(), test_a_task_cut_off_by_a_crash_is_told_what_it_already_did(), test_an_open_question_waits_for_its_answer_and_a_queued_task_does_not_answer_it(), test_dangerous_action_from_phone_waits_for_yes(), test_empty_allowlist_obeys_nobody() (+10 more)

### Community 10 - "_Task"
Cohesion: 0.22
Nodes (4): _json(), _signature(), _t(), _Task

### Community 14 - "main.py"
Cohesion: 0.07
Nodes (3): ask_ai(), setup_transparent_window(), stop_ai_speech()

### Community 15 - "._muse"
Cohesion: 0.16
Nodes (10): answer(), Bridge, _clipboard(), paste(), press(), question(), _tab(), _typed() (+2 more)

### Community 16 - "HoloDesk Project State"
Cohesion: 0.12
Nodes (16): API Keys Required, Architecture Decisions Made (Permanent Cuts), Current Status: Step 7 COMPLETE, Dependencies (requirement.txt), File Structure (Current), For New Chat Session, Gestures, Gestures + Voice Commands (Full List) (+8 more)

### Community 18 - "computer.py"
Cohesion: 0.09
Nodes (14): build(), computer_task(), _keys(), _png(), _result(), run_action(), _Screen, _Block (+6 more)

### Community 19 - "os"
Cohesion: 0.07
Nodes (10): meter(), _parse_tool_calls(), refresh_start_apps(), start_apps(), _save(), _env(), main(), read_sensors() (+2 more)

### Community 20 - "GroqClient"
Cohesion: 0.16
Nodes (3): ChatAgent, ChatResult, GroqClient

### Community 21 - "re"
Cohesion: 0.06
Nodes (30): _parse_facts(), is_live(), best_proof(), build(), check_letter(), content(), entries(), _hits() (+22 more)

### Community 22 - "live_tasks.py"
Cohesion: 0.15
Nodes (21): check_attached(), check_downloads(), check_form(), check_liked(), check_note(), check_result_opened(), check_sent(), check_stopped() (+13 more)

### Community 23 - "job_apply.py"
Cohesion: 0.11
Nodes (20): Answers, ask_text(), choose(), fact_fits(), fit(), kind(), norm(), plain() (+12 more)

### Community 24 - "ToolContext"
Cohesion: 0.13
Nodes (21): build_default_registry(), _bs(), build(), forget_memory(), get_datetime(), _need_memory(), notify_phone(), recall_memory() (+13 more)

### Community 25 - "12. Production Checklist — Every Step"
Cohesion: 0.18
Nodes (11): 12. Production Checklist — Every Step, Phase 0: Foundation, Phase 1: Data Layer, Phase 2: Face ID, Phase 3: Screen Vision, Phase 4: Calendar, Phase 5: Morning Briefing, Phase 6: Chatbot Panel (+3 more)

### Community 26 - "Holodesk v2 full architecture.md"
Cohesion: 0.22
Nodes (8): 10. Improvement Tracking — How HoloDesk Gets Better, 13. Folder Structure, 16. Tech Stack Reference, 2. Why This Is Different, Ambient Multi-Agent Desktop Co-pilot, HoloDesk v2 — Full Production Architecture, TABLE OF CONTENTS, The One-Line Pitch

### Community 27 - "Risk"
Cohesion: 0.07
Nodes (39): classify_shell(), Decision, _is_read_only(), PendingAction, Policy, Risk, shell_effects(), build() (+31 more)

### Community 28 - "5. Agent System — Every Agent Explained"
Cohesion: 0.25
Nodes (8): 5.1 OrchestratorAgent — The Brain, 5.2 ScreenAgent — Eyes on Your Desktop, 5.3 MemoryAgent — The Learning System, 5.4 CalendarAgent — Schedule Awareness, 5.5 VoiceAgent — Speech In and Out, 5.6 TaskAgent — Does Things For You, 5.7 ChatAgent — Conversation Handler, 5. Agent System — Every Agent Explained

### Community 29 - "4. Threading Model — The Foundation"
Cohesion: 0.29
Nodes (7): 4.1 Why Threading Matters Here, 4.2 Thread Architecture, 4.3 Queue Architecture, 4.4 Camera Thread — Production Implementation, 4.5 Gesture Detector — The Debounce Fix, 4.6 Main Render Loop — Never Blocks, 4. Threading Model — The Foundation

### Community 31 - "_outcome"
Cohesion: 0.12
Nodes (17): job(), job(), _is_liked(), _look(), _outcome(), _plain(), _remember(), _resolve() (+9 more)

### Community 32 - "14. 3-Week Sprint Plan"
Cohesion: 0.50
Nodes (4): 14. 3-Week Sprint Plan, Week 1 — Solid Foundation (Days 1-7), Week 2 — Power Features (Days 8-14), Week 3 — Polish + Wow Factor (Days 15-21)

### Community 33 - "15. Division of Work"
Cohesion: 0.50
Nodes (4): 15. Division of Work, Friend — Systems + UI, Sat — AI Brain + Agent Logic, Sync Points (Both must attend)

### Community 34 - "7. API Strategy — Which AI for What"
Cohesion: 0.50
Nodes (4): 7.1 Routing Decision Matrix, 7.2 LLM Router With Automatic Fallback, 7.3 Groq Client, 7. API Strategy — Which AI for What

### Community 35 - "8. UI Architecture"
Cohesion: 0.50
Nodes (4): 8.1 Overlay Layer Stack, 8.2 Chatbot Panel Layout, 8.3 3D Stress Object — Pure Math, No Game Engine, 8. UI Architecture

### Community 36 - "9. Security & Privacy — Technical Guarantees"
Cohesion: 0.50
Nodes (4): 9.1 What Leaves the Device, 9.2 Privacy Dashboard, 9.3 Encrypted SQLite (Production), 9. Security & Privacy — Technical Guarantees

### Community 37 - "11. Background Processing — What's Real"
Cohesion: 0.67
Nodes (3): 11.1 Honest Constraints, 11.2 The Solution: Analysis on Wake, 11. Background Processing — What's Real

### Community 38 - "1. What We Are Building"
Cohesion: 0.67
Nodes (3): 1. What We Are Building, The core experience:, What makes this genuinely novel:

### Community 39 - "3. Full System Architecture"
Cohesion: 0.67
Nodes (3): 3.1 Bird's Eye View, 3.2 Data Flow Principles, 3. Full System Architecture

### Community 40 - "6. Data Architecture — Memory & Privacy"
Cohesion: 0.67
Nodes (3): 6.1 SQLite Schema, 6.2 Thread-Safe Database Wrapper, 6. Data Architecture — Memory & Privacy

### Community 45 - "test_page_map.py"
Cohesion: 0.10
Nodes (38): build(), click(), _is_window_ref(), look(), _summary(), type_(), wait_for_page(), job() (+30 more)

### Community 49 - "reminders.py"
Cohesion: 0.14
Nodes (11): build(), due(), load(), remind_me(), reminders(), remove(), _save(), Alerts (+3 more)

### Community 53 - "Meter"
Cohesion: 0.16
Nodes (6): Meter, price(), _tokens(), _usd(), test_the_limits_are_in_the_code_and_env_can_only_lower_them(), test_the_other_paid_clients_go_through_the_same_meter()

### Community 55 - "FakePage"
Cohesion: 0.16
Nodes (3): FakePage, test_open_result_falls_back_to_generic_results_on_other_sites(), test_play_pause_falls_back_when_the_key_does_nothing_and_off_youtube()

### Community 56 - "test_bridge.py"
Cohesion: 0.14
Nodes (11): arrived(), decision(), _dropped(), cards(), hunted(), mine(), test_a_hunt_pastes_into_muse_and_sends_nothing_until_you_say_so(), test_a_saved_file_is_read_by_itself_and_only_for_this_hunt() (+3 more)

### Community 57 - "bench_remote.py"
Cohesion: 0.29
Nodes (4): main(), check_open(), close_calculator(), title_in_front()

### Community 58 - "test_integration.py"
Cohesion: 0.17
Nodes (9): most_tokens(), OpenAICompatibleBackend, _completion(), FakeHTTP, Resp, test_backend_parses_tool_calls_including_double_encoded_arguments(), test_backend_raises_on_client_error(), test_backend_retries_rate_limits_then_succeeds() (+1 more)

### Community 59 - "serve"
Cohesion: 0.39
Nodes (5): serve(), do_GET(), do_POST(), _ok(), _send()

### Community 61 - "ui.py"
Cohesion: 0.10
Nodes (28): _click_ref_risk(), _click_risk(), _known(), _ref_summary(), _type_ref_risk(), _where(), _channel(), _click_risk() (+20 more)

### Community 62 - "HoloDesk (brain v3)"
Cohesion: 0.50
Nodes (3): HoloDesk (brain v3), Rules, Save tokens

### Community 64 - "Handoff round 3: interact with any page element, not per-site selectors"
Cohesion: 0.20
Nodes (9): 1. Goal (the user's words, condensed), 1b. Long-term architecture (design for it now, build it in later rounds), 4. What I (Claude Opus, local) fixed this round. Review briefly, 5. Done means, 6. Your notes for the next round, Handoff round 3: interact with any page element, not per-site selectors, Most likely to need a fix after the live test, Round 4 hooks (+1 more)

### Community 65 - "fill_in"
Cohesion: 0.14
Nodes (12): choices(), filled_form(), form_frame(), fill_in(), open_form(), job(), look(), check() (+4 more)

### Community 66 - "test_browser_tools.py"
Cohesion: 0.10
Nodes (20): gmail_page(), sendable_page(), test_a_failed_open_is_an_error_and_never_a_second_chrome(), test_back_counts_as_done_when_the_page_changed_despite_a_timeout(), test_back_goes_back_and_says_when_it_cannot(), test_brain_starts_without_playwright_and_reports_it(), test_draft_reply_needs_gmail_and_an_open_email(), test_draft_reply_opens_reply_writes_and_does_not_send() (+12 more)

### Community 68 - "browser.py"
Cohesion: 0.07
Nodes (57): _automation_on(), browser_back(), browser_click_ref(), browser_close_tab(), browser_new_tab(), browser_open_result(), job(), browser_play_pause() (+49 more)

### Community 69 - "gmail.py"
Cohesion: 0.30
Nodes (11): click(), type_into(), click_send(), compose(), _fill(), fill_message(), fill_recipient(), fill_subject() (+3 more)

### Community 70 - "test_outreach.py"
Cohesion: 0.13
Nodes (12): invite(), cards(), desk(), mine(), muse_says(), person(), pretend(), test_a_wrong_box_no_box_or_a_limit_presses_nothing() (+4 more)

### Community 72 - "playwright_controller.py"
Cohesion: 0.18
Nodes (17): click_best(), close_tab(), fill_field(), _find_chrome_executable(), _launch_automation_chrome(), list_tabs(), new_tab(), open_url() (+9 more)

### Community 73 - "ToolError"
Cohesion: 0.17
Nodes (21): _find_tool(), build(), delete_path(), find_files(), list_directory(), move_path(), _move_risk(), open_path() (+13 more)

### Community 74 - "helpers.py"
Cohesion: 0.10
Nodes (20): FakeBackend, FallbackBackend, LLMBackend, LLMError, LLMResponse, make_backend(), test_fallback_answers_when_primary_fails(), groq_down() (+12 more)

### Community 75 - "with_page"
Cohesion: 0.15
Nodes (10): browser_call(), _debug_port(), _debug_port_open(), open_in_automation_browser(), job(), release(), with_page(), job() (+2 more)

### Community 76 - "CodeBridge"
Cohesion: 0.14
Nodes (3): plain_list(), CodeBridge, effects()

### Community 77 - "login_autofill"
Cohesion: 0.47
Nodes (5): _first_visible(), login_autofill(), password_filled(), pick_saved(), submit()

### Community 78 - "muse.py"
Cohesion: 0.13
Nodes (13): OverBudget, _ask(), _facts(), mind(), _Nobody, pick_jobs(), pick_people(), reword() (+5 more)

### Community 79 - "ApplyError"
Cohesion: 0.20
Nodes (5): master(), Outreach, ApplyError, test_an_unclear_send_is_never_pressed_again(), dies()

### Community 80 - "test_ui_loop.py"
Cohesion: 0.19
Nodes (16): harness(), test_form_task_checks_the_page_and_the_honest_refusal(), test_like_task_passes_only_when_the_page_shows_it_and_one_question_was_asked(), act(), loop(), test_a_like_that_did_not_take_cannot_be_reported_as_done(), test_a_window_is_seen_as_a_map_with_u_refs(), test_a_window_with_no_controls_points_to_the_other_eyes() (+8 more)

### Community 81 - "test_phone.py"
Cohesion: 0.13
Nodes (12): call_me(), FakeSTT, FakeTwilio, phone_for(), Resp, test_a_call_briefs_takes_an_instruction_and_ends_on_goodbye(), test_a_dangerous_step_waits_for_yes_on_the_call(), test_a_failed_dial_is_reported_not_raised() (+4 more)

### Community 82 - "alerts.py"
Cohesion: 0.11
Nodes (6): pay(), claude_code_task(), parse_agenda(), parse_mail(), job(), test_parsers()

### Community 83 - "daemon.py"
Cohesion: 0.13
Nodes (6): repos(), CallSchedule, _acquire_lock(), main(), _setup_logging(), test_the_schedule_rings_once_per_listed_minute()

### Community 84 - "Monitors"
Cohesion: 0.33
Nodes (3): Monitors, test_battery_alert_fires_once_then_rearms(), test_disk_and_sustained_ram_alerts()

### Community 87 - "TelegramSender"
Cohesion: 0.16
Nodes (4): _done(), TelegramBridge, TelegramSender, Run

### Community 88 - "JobApply"
Cohesion: 0.10
Nodes (8): click_named(), _fit_for_telegram(), JobApply, facts_of(), load(), mark_applied(), missing(), values()

### Community 89 - "Store"
Cohesion: 0.24
Nodes (3): job_key(), Store, test_an_applied_job_stays_applied_and_comes_back_after_a_week()

### Community 90 - "own_meter"
Cohesion: 0.17
Nodes (5): chromium(), _no_installed_apps(), own_bridge(), own_meter(), tab()

### Community 91 - "test_code_bridge.py"
Cohesion: 0.15
Nodes (10): CodexBridge, plain_command(), question(), rig(), test_a_risky_command_waits_for_the_tap(), test_a_stranger_cannot_start_or_approve(), test_codex_resumes_its_own_session_not_claudes(), test_plain_command_unwraps_only_a_bare_wrapper() (+2 more)

### Community 92 - "paid"
Cohesion: 0.17
Nodes (14): ask(), git(), Http, paid(), planner(), test_a_refused_call_is_free_and_an_unanswered_one_is_not(), test_a_task_a_day_and_the_approved_dollar_stop_before_the_call(), test_both_wake_phrases_work_the_way_they_are_heard() (+6 more)

### Community 94 - "test_routine.py"
Cohesion: 0.21
Nodes (4): hand(), test_pointing_moves_pinching_clicks_once_and_other_hands_do_nothing(), test_three_fingers_change_tabs_and_volume(), HandControl

### Community 95 - "_frozen_tabs"
Cohesion: 0.33
Nodes (3): _frozen_tabs(), test_a_leftover_search_tab_is_closed_and_a_frozen_tab_of_yours_is_only_named(), connect()

### Community 97 - "FakeBrowser"
Cohesion: 0.16
Nodes (6): connected_controller(), FakeBrowser, test_controller_keeps_its_tab_unless_chrome_is_sure_the_user_moved(), test_controller_notices_a_killed_chrome_that_still_looks_connected(), test_controller_rebuilds_a_dead_connection_instead_of_failing(), test_controller_reports_an_error_when_chrome_cannot_come_back()

### Community 99 - "HoloDesk guide"
Cohesion: 0.12
Nodes (15): AI cost limits, Gestures (desktop app, needs the camera), HoloDesk guide, HoloDesk or ElevateU's Auto Apply?, How Muse decides, Job cards, Start and stop, Telegram (+7 more)

### Community 100 - "test_tasks.py"
Cohesion: 0.16
Nodes (8): ask(), Transient, rig(), test_a_killed_process_carries_on_after_its_last_finished_step(), test_a_passing_fault_is_retried_three_times_then_parked_with_the_reason(), flaky(), go(), test_what_cannot_be_undone_runs_once_and_an_unclear_one_is_never_repeated()

### Community 102 - "Night"
Cohesion: 0.14
Nodes (6): Night, Quiet, QuietClaude, QuietCodex, sh(), test_nobody_is_asked_at_night()

### Community 103 - "run_evals.py"
Cohesion: 0.23
Nodes (8): _env(), _env_bool(), _env_ids(), _env_int(), load_config(), main(), run_case(), stub_registry()

### Community 104 - "_gmail_draft"
Cohesion: 0.24
Nodes (9): job(), _gmail_draft(), job(), is_visible(), _locator(), read_text(), compose_box(), compose_open() (+1 more)

### Community 105 - "HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)"
Cohesion: 0.20
Nodes (7): 10. Rounds 4 and 5 (cloud, 2026-11-14 and 15), 1. The user, the goal, the machine, 3. Evals and measurements (all real), 7. Verified vs not verified, 8. Open problems, 9. Process lessons for whoever continues, HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)

### Community 106 - "test_instant.py"
Cohesion: 0.24
Nodes (7): match(), instant_engine(), test_a_failed_instant_command_goes_to_the_model(), test_instant_runs_without_the_model_and_is_logged(), test_kill_switch_covers_instant_commands(), test_match(), test_start_menu_apps_are_cached_and_codex_finds_its_app()

### Community 107 - "build_engine"
Cohesion: 0.24
Nodes (6): build_engine(), _lazy(), _make_screen_agent(), _make_task_agent(), BrainConfig, test_brain_is_off_without_a_key()

### Community 108 - "Blocked"
Cohesion: 0.15
Nodes (5): Blocked, Stopped, Yielded, test_a_long_run_says_so_now_and_then_and_repeated_crashes_park_it(), long()

### Community 109 - "test_job_apply.py"
Cohesion: 0.31
Nodes (6): preview(), test_a_changed_form_is_shown_again_not_sent(), test_an_unclear_submit_is_never_pressed_again_until_you_say_so(), test_missing_answers_skip_stop_and_no_confirmation(), test_preview_then_one_approved_submit_then_tracker(), test_resume_and_letter_go_to_their_own_boxes_and_a_lost_resume_blocks_the_submit()

### Community 110 - "speak"
Cohesion: 0.14
Nodes (10): analyze_screen(), _run(), speak(), record_tts_finished(), 1. What the user wants (their words, condensed), 2. What happened with email alone (a two-day saga, still not good), 3. Your task: think first, then build ONE general loop, 4. Rules (+2 more)

### Community 111 - "_join_spelled"
Cohesion: 0.22
Nodes (7): _join_spelled(), 1. Is the approach right?, 2. Earlier fixes by Claude Opus (from commit messages and diffs only), 3. Top 3 risks, Design: how HoloDesk sees and acts on any UI (round 3), test_short_spelled_runs_stay_upper_case(), test_spelled_names_are_joined()

### Community 112 - "Tool"
Cohesion: 0.15
Nodes (8): Tool, ToolRegistry, test_a_confirmed_action_that_failed_can_be_retried_once_without_asking_again(), test_a_reminder_is_not_looked_for_on_the_screen(), test_only_the_newest_view_of_the_screen_stays_in_context(), test_shelved_tools_are_off_the_menu_until_find_tool_brings_them_in(), test_a_picture_only_after_a_cheaper_look_or_when_you_ask_for_it(), test_free_up_memory_asks_once_and_names_the_apps()

### Community 113 - "generate_briefing"
Cohesion: 0.25
Nodes (3): generate_briefing(), _insert_demo_data(), on_startup()

### Community 114 - "4. Every problem found live, its root cause, the fix (non-email)"
Cohesion: 0.25
Nodes (6): 1. Where things stand (verified 2026-11-12/13 on the user's Windows laptop), 2. Known problems (not your task unless listed in section 3), 4. Done means, 5. How the user will test on Windows, Handoff: stitch Playwright browser tools into brain v3, 4. Every problem found live, its root cause, the fix (non-email)

### Community 115 - "is_yes"
Cohesion: 0.29
Nodes (8): _answers_pending_confirmation(), is_no(), is_plain_no(), is_yes(), _norm_reply(), 6. Current architecture (files to know), test_spoken_confirmations_from_the_live_test(), test_yes_no_in_both_languages()

### Community 119 - "used_percent"
Cohesion: 0.40
Nodes (3): used_percent(), walk(), test_night_stops_before_the_limit_and_never_commits_a_key()

### Community 120 - "resolve_models"
Cohesion: 0.29
Nodes (3): resolve_models(), test_models_are_auto_selected_from_what_the_provider_serves(), test_models_fall_back_when_the_provider_lists_nothing()

### Community 133 - "write"
Cohesion: 0.33
Nodes (4): write(), by_hand(), inbox(), test_the_address_decides_what_is_direct()

### Community 134 - "judge"
Cohesion: 0.40
Nodes (3): judge(), test_judge(), shell()

### Community 135 - "run_task"
Cohesion: 0.40
Nodes (3): main(), run_task(), Task

## Knowledge Gaps
- **45 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TaskAgent` connect `TaskAgent` to `build_engine`, `browser.py`, `GroqClient`, `main.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 63 inferred relationships involving `ToolContext` (e.g. with `_find_tool()` and `ReplyEngine`) actually correct?**
  _`ToolContext` has 63 INFERRED edges - model-reasoned connections that need verification._
- **Should `desktop.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12091038406827881 - nodes in this community are weakly interconnected._
- **Why does `ReplyEngine` connect `ReplyEngine` to `say`, `MemoryStore`, `run_evals.py`, `._instant`, `HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)`, `_Task`, `build_engine`, `._covered`, `helpers.py`, `muse.py`, `speak`, `Tool`, `ToolError`, `4. Every problem found live, its root cause, the fix (non-email)`, `is_yes`, `ToolContext`, `Risk`, `._ensure_models`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `ToolError` (e.g. with `ReplyEngine` and `_move_risk()`) actually correct?**
  _`ToolError` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `say` be split into smaller, more focused modules?**
  _Cohesion score 0.08210526315789474 - nodes in this community are weakly interconnected._
- **Why does `make_engine()` connect `say` to `MemoryStore`, `test_remote.py`, `re`, `job_apply.py`, `ToolContext`, `Risk`, `test_page_map.py`, `test_bridge.py`, `test_integration.py`, `ReplyEngine`, `test_browser_tools.py`, `test_outreach.py`, `ToolError`, `helpers.py`, `test_ui_loop.py`, `test_phone.py`, `paid`, `test_instant.py`, `build_engine`, `test_job_apply.py`, `Tool`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._