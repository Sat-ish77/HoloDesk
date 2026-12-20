# Graph Report - holodesk-main  (2026-12-19)

## Corpus Check
- 121 files · ~123,973 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .example 1, .jsonl 1)

## Summary
- 2225 nodes · 5668 edges · 133 communities (85 shown, 48 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 527 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c88f6ed3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- desktop.py
- say
- TaskAgent
- test_speech.py
- .ensure_page
- MemoryStore
- Risk
- MemoryAgent
- 🧠 HoloDesk
- test_remote.py
- ReplyEngine
- OrchestratorAgent
- VoiceAssistantThread
- Database
- main.py
- OpenAIClient
- HoloDesk Project State
- GestureDetector
- computer.py
- os
- GroqClient
- re
- live_tasks.py
- job_apply.py
- test_tools.py
- 12. Production Checklist — Every Step
- Holodesk v2 full architecture.md
- system.py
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
- test_browser_tools.py
- logging
- bench_remote.py
- test_integration.py
- serve
- Alerts
- ui.py
- HoloDesk (brain v3)
- Handoff round 3: interact with any page element, not per-site selectors
- browser.py
- gmail_draft_reply
- Tasks
- build
- gmail.py
- test_outreach.py
- FakeElement
- playwright_controller.py
- ToolContext
- helpers.py
- with_page
- CodeBridge
- login_autofill
- muse.py
- ApplyError
- test_ui_loop.py
- test_phone.py
- parse_agenda
- TwilioPhone
- Monitors
- _LazyPlaywright
- live_tasks.md
- TelegramSender
- JobApply
- Store
- own_meter
- test_code_bridge.py
- paid
- Policy
- test_routine.py
- _frozen_tabs
- shift
- record
- Planner
- HoloDesk guide
- test_tasks.py
- JobAgent
- Night
- run_evals.py
- Transient
- CodexBridge
- test_instant.py
- build_engine
- Run
- test_job_apply.py
- speak
- Design: one loop that sees, acts and checks (round 4)
- Tool
- screen_agent.py
- read_google
- is_yes
- FakeTelegram
- FakeDisplay
- Handoff round 2: browser reliability (after the first live voice test)
- used_percent
- meter
- redact_obj
- test_two_calls_at_the_same_moment_cannot_book_the_same_cents
- Third-party notices

## God Nodes (most connected - your core abstractions)
1. `ToolContext` - 99 edges
2. `ToolError` - 97 edges
3. `say()` - 89 edges
4. `make_engine()` - 85 edges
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
- `3. Fixes I (Claude Opus, local) made. Please review them and suggest improvements` --references--> `browser_open_result()`  [INFERRED]
  docs/HANDOFF_ROUND2.md → brain/tools/browser.py
- `Risks` --references--> `computer_task()`  [INFERRED]
  docs/DESIGN_AGENT_LOOP.md → brain/tools/computer.py

## Import Cycles
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 4-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`

## Communities (133 total, 48 thin omitted)

### Community 0 - "desktop.py"
Cohesion: 0.10
Nodes (38): open_in_automation(), build(), clipboard(), close_app(), _find_window(), _focus(), focus_window(), _foreground_title() (+30 more)

### Community 1 - "say"
Cohesion: 0.09
Nodes (65): detect_language(), Reply, call(), make_engine(), say(), test_send_shows_the_draft_and_waits_for_yes(), checked_engine(), _shell() (+57 more)

### Community 3 - "test_speech.py"
Cohesion: 0.08
Nodes (24): CloudSTT, _drop_prompt_echo(), _env(), _looks_like_silence(), _prompt(), transcribe_command(), clean_for_speech(), _env() (+16 more)

### Community 4 - ".ensure_page"
Cohesion: 0.18
Nodes (4): _debug_port(), PlaywrightController, _tab_visibility(), _visible_page()

### Community 5 - "MemoryStore"
Cohesion: 0.12
Nodes (14): MemoryStore, _norm(), _overlap(), redact(), tokenize(), test_audit_keeps_structure_and_redacts_values(), test_facts_dedupe_and_update(), test_forget_removes_matching_facts_only() (+6 more)

### Community 6 - "Risk"
Cohesion: 0.13
Nodes (14): _find_tool(), classify_shell(), Decision, is_plain_no(), _is_read_only(), Risk, shell_effects(), describe() (+6 more)

### Community 8 - "🧠 HoloDesk"
Cohesion: 0.08
Nodes (23): Adding a tool, Architecture, First run, HoloDesk Brain v3, Nepali, Phone setup (5 minutes), Running 24/7, What changed (+15 more)

### Community 9 - "test_remote.py"
Cohesion: 0.31
Nodes (18): drain(), FakeSTT, make_bridge(), test_a_message_sent_while_a_task_runs_is_its_own_task_and_only_stop_reaches_it(), test_a_task_cut_off_by_a_crash_is_told_what_it_already_did(), test_an_open_question_waits_for_its_answer_and_a_queued_task_does_not_answer_it(), test_dangerous_action_from_phone_waits_for_yes(), test_empty_allowlist_obeys_nobody() (+10 more)

### Community 10 - "ReplyEngine"
Cohesion: 0.06
Nodes (15): _is_stop(), _join_spelled(), _json(), ReplyEngine, _signature(), _t(), _Task, 1. Is the approach right? (+7 more)

### Community 14 - "main.py"
Cohesion: 0.07
Nodes (4): ask_ai(), setup_transparent_window(), stop_ai_speech(), CameraThread

### Community 16 - "HoloDesk Project State"
Cohesion: 0.12
Nodes (16): API Keys Required, Architecture Decisions Made (Permanent Cuts), Current Status: Step 7 COMPLETE, Dependencies (requirement.txt), File Structure (Current), For New Chat Session, Gestures, Gestures + Voice Commands (Full List) (+8 more)

### Community 18 - "computer.py"
Cohesion: 0.12
Nodes (13): computer_task(), _result(), 1. What the user wants (their words, condensed), 3. Your task: think first, then build ONE general loop, 4. Rules, Handoff round 4: one obedient agent that sees, acts and checks, _Block, _Client (+5 more)

### Community 19 - "os"
Cohesion: 0.06
Nodes (9): generate_briefing(), _insert_demo_data(), on_startup(), _parse_facts(), _env(), _acquire_lock(), _setup_logging(), is_wake() (+1 more)

### Community 20 - "GroqClient"
Cohesion: 0.15
Nodes (3): ChatAgent, ChatResult, GroqClient

### Community 21 - "re"
Cohesion: 0.05
Nodes (41): is_live(), best_proof(), build(), check_letter(), content(), entries(), _hits(), KitError (+33 more)

### Community 22 - "live_tasks.py"
Cohesion: 0.12
Nodes (24): check_attached(), check_downloads(), check_form(), check_liked(), check_note(), check_result_opened(), check_sent(), check_stopped() (+16 more)

### Community 23 - "job_apply.py"
Cohesion: 0.09
Nodes (19): Answers, ask_text(), choose(), fact_fits(), fit(), kind(), norm(), plain() (+11 more)

### Community 24 - "test_tools.py"
Cohesion: 0.13
Nodes (16): build_default_registry(), test_tools_are_registered_with_the_right_risk(), test_system_tools_work_on_this_machine(), home(), test_a_floating_helper_is_not_the_window_the_user_works_in(), test_binary_and_missing_files_fail_cleanly(), test_catalogue_is_valid_for_the_openai_tool_format(), test_credential_files_are_off_limits() (+8 more)

### Community 25 - "12. Production Checklist — Every Step"
Cohesion: 0.18
Nodes (11): 12. Production Checklist — Every Step, Phase 0: Foundation, Phase 1: Data Layer, Phase 2: Face ID, Phase 3: Screen Vision, Phase 4: Calendar, Phase 5: Morning Briefing, Phase 6: Chatbot Panel (+3 more)

### Community 26 - "Holodesk v2 full architecture.md"
Cohesion: 0.22
Nodes (8): 10. Improvement Tracking — How HoloDesk Gets Better, 13. Folder Structure, 16. Tech Stack Reference, 2. Why This Is Different, Ambient Multi-Agent Desktop Co-pilot, HoloDesk v2 — Full Production Architecture, TABLE OF CONTENTS, The One-Line Pitch

### Community 27 - "system.py"
Cohesion: 0.14
Nodes (22): plain_list(), build(), close_programs(), windows(), _foreground_title(), kill_process(), list_processes(), _match_processes() (+14 more)

### Community 28 - "5. Agent System — Every Agent Explained"
Cohesion: 0.25
Nodes (8): 5.1 OrchestratorAgent — The Brain, 5.2 ScreenAgent — Eyes on Your Desktop, 5.3 MemoryAgent — The Learning System, 5.4 CalendarAgent — Schedule Awareness, 5.5 VoiceAgent — Speech In and Out, 5.6 TaskAgent — Does Things For You, 5.7 ChatAgent — Conversation Handler, 5. Agent System — Every Agent Explained

### Community 29 - "4. Threading Model — The Foundation"
Cohesion: 0.29
Nodes (7): 4.1 Why Threading Matters Here, 4.2 Thread Architecture, 4.3 Queue Architecture, 4.4 Camera Thread — Production Implementation, 4.5 Gesture Detector — The Debounce Fix, 4.6 Main Render Loop — Never Blocks, 4. Threading Model — The Foundation

### Community 31 - "_outcome"
Cohesion: 0.17
Nodes (11): job(), job(), _outcome(), _plain(), _resolve(), _settle(), describe(), label() (+3 more)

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
Cohesion: 0.18
Nodes (23): click(), type_(), ref_of(), test_a_click_that_opens_a_tab_makes_it_the_current_tab(), test_click_returns_what_changed_and_the_fresh_view(), test_comment_button_only_opens_the_box_until_something_is_typed(), test_compose_resolves_a_contact_by_name_and_reads_the_draft_back(), test_compose_says_what_is_missing() (+15 more)

### Community 49 - "reminders.py"
Cohesion: 0.16
Nodes (10): build(), due(), load(), remind_me(), reminders(), remove(), _save(), rig() (+2 more)

### Community 53 - "Meter"
Cohesion: 0.13
Nodes (6): Meter, most_tokens(), _tokens(), _usd(), test_the_limits_are_in_the_code_and_env_can_only_lower_them(), test_the_other_paid_clients_go_through_the_same_meter()

### Community 55 - "test_browser_tools.py"
Cohesion: 0.05
Nodes (21): browser_open_result(), connected_controller(), FakeBrowser, FakeContext, FakeKeyboard, FakePage, tab(), test_a_failed_open_is_an_error_and_never_a_second_chrome() (+13 more)

### Community 57 - "bench_remote.py"
Cohesion: 0.18
Nodes (5): claude_code_task(), main(), check_open(), close_calculator(), title_in_front()

### Community 58 - "test_integration.py"
Cohesion: 0.13
Nodes (12): BrainConfig, OpenAICompatibleBackend, resolve_models(), _completion(), FakeHTTP, Resp, test_backend_parses_tool_calls_including_double_encoded_arguments(), test_backend_raises_on_client_error() (+4 more)

### Community 59 - "serve"
Cohesion: 0.33
Nodes (5): serve(), do_GET(), do_POST(), _ok(), _send()

### Community 61 - "ui.py"
Cohesion: 0.09
Nodes (35): _type_ref_risk(), build(), _channel(), _click_risk(), _descendants(), _is_holodesk_chrome(), _is_password(), _is_window_ref() (+27 more)

### Community 62 - "HoloDesk (brain v3)"
Cohesion: 0.50
Nodes (3): HoloDesk (brain v3), Rules, Save tokens

### Community 64 - "Handoff round 3: interact with any page element, not per-site selectors"
Cohesion: 0.18
Nodes (10): 1. Goal (the user's words, condensed), 1b. Long-term architecture (design for it now, build it in later rounds), 2. Live voice test of round 2 (2026-11-13, Windows, real mic), 4. What I (Claude Opus, local) fixed this round. Review briefly, 5. Done means, 6. Your notes for the next round, Handoff round 3: interact with any page element, not per-site selectors, Most likely to need a fix after the live test (+2 more)

### Community 65 - "browser.py"
Cohesion: 0.11
Nodes (22): job(), _click_ref_risk(), _click_risk(), _first_run_note(), _gmail(), job(), job(), job() (+14 more)

### Community 66 - "gmail_draft_reply"
Cohesion: 0.13
Nodes (18): browser_play_pause(), gmail_draft_reply(), 1. Where things stand (verified 2026-11-12/13 on the user's Windows laptop), 2. Known problems (not your task unless listed in section 3), 3. The task: Playwright browser tools, 4. Done means, 5. How the user will test on Windows, Handoff: stitch Playwright browser tools into brain v3 (+10 more)

### Community 68 - "build"
Cohesion: 0.11
Nodes (33): limit(), browser_back(), browser_click_ref(), browser_close_tab(), browser_new_tab(), job(), browser_read_page(), job() (+25 more)

### Community 69 - "gmail.py"
Cohesion: 0.19
Nodes (17): job(), job(), _gmail_draft(), job(), is_visible(), click_send(), compose(), compose_box() (+9 more)

### Community 70 - "test_outreach.py"
Cohesion: 0.13
Nodes (12): cards(), desk(), mine(), muse_says(), person(), pretend(), test_a_shared_school_is_read_from_their_own_education(), test_a_wrong_box_no_box_or_a_limit_presses_nothing() (+4 more)

### Community 72 - "playwright_controller.py"
Cohesion: 0.18
Nodes (18): click(), click_best(), close_tab(), fill_field(), list_tabs(), _locator(), new_tab(), job() (+10 more)

### Community 73 - "ToolContext"
Cohesion: 0.14
Nodes (30): build(), delete_path(), find_files(), list_directory(), move_path(), _move_risk(), open_path(), read_text_file() (+22 more)

### Community 74 - "helpers.py"
Cohesion: 0.09
Nodes (22): FakeBackend, FallbackBackend, LLMBackend, LLMError, LLMResponse, make_backend(), _parse_tool_calls(), ToolCall (+14 more)

### Community 75 - "with_page"
Cohesion: 0.22
Nodes (6): browser_call(), open_in_automation_browser(), release(), with_page(), job(), _worker_loop()

### Community 76 - "CodeBridge"
Cohesion: 0.13
Nodes (3): CodeBridge, effects(), repos()

### Community 77 - "login_autofill"
Cohesion: 0.47
Nodes (5): _first_visible(), login_autofill(), password_filled(), pick_saved(), submit()

### Community 78 - "muse.py"
Cohesion: 0.14
Nodes (11): OverBudget, _ask(), _facts(), mind(), _Nobody, pick_jobs(), pick_people(), reword() (+3 more)

### Community 79 - "ApplyError"
Cohesion: 0.22
Nodes (5): master(), Outreach, ApplyError, test_an_unclear_send_is_never_pressed_again(), dies()

### Community 80 - "test_ui_loop.py"
Cohesion: 0.18
Nodes (17): harness(), engine_for(), test_form_task_checks_the_page_and_the_honest_refusal(), test_like_task_passes_only_when_the_page_shows_it_and_one_question_was_asked(), act(), loop(), test_a_like_that_did_not_take_cannot_be_reported_as_done(), test_a_window_is_seen_as_a_map_with_u_refs() (+9 more)

### Community 81 - "test_phone.py"
Cohesion: 0.16
Nodes (10): FakeSTT, FakeTwilio, phone_for(), Resp, test_a_call_briefs_takes_an_instruction_and_ends_on_goodbye(), test_a_dangerous_step_waits_for_yes_on_the_call(), test_a_failed_dial_is_reported_not_raised(), test_every_listening_turn_records_with_the_absolute_hold_url() (+2 more)

### Community 82 - "parse_agenda"
Cohesion: 0.29
Nodes (4): parse_agenda(), parse_mail(), job(), test_parsers()

### Community 83 - "TwilioPhone"
Cohesion: 0.12
Nodes (4): CallSchedule, TwilioPhone, test_from_env_needs_every_setting(), test_the_schedule_rings_once_per_listed_minute()

### Community 84 - "Monitors"
Cohesion: 0.21
Nodes (4): Monitors, read_sensors(), test_battery_alert_fires_once_then_rearms(), test_disk_and_sustained_ram_alerts()

### Community 87 - "TelegramSender"
Cohesion: 0.17
Nodes (4): _done(), TelegramBridge, TelegramSender, main()

### Community 88 - "JobApply"
Cohesion: 0.08
Nodes (19): applied(), choices(), click_named(), filled_form(), form_frame(), JobApply, facts_of(), fill_in() (+11 more)

### Community 89 - "Store"
Cohesion: 0.16
Nodes (5): page(), pay(), job_key(), Store, test_an_applied_job_stays_applied_and_comes_back_after_a_week()

### Community 90 - "own_meter"
Cohesion: 0.20
Nodes (4): chromium(), _no_installed_apps(), own_meter(), tab()

### Community 91 - "test_code_bridge.py"
Cohesion: 0.16
Nodes (12): judge(), plain_command(), question(), test_a_risky_command_waits_for_the_tap(), test_a_stranger_cannot_start_or_approve(), test_codex_resumes_its_own_session_not_claudes(), test_git_branch_deletes_are_not_read_only(), test_judge() (+4 more)

### Community 92 - "paid"
Cohesion: 0.15
Nodes (12): price(), ask(), Http, paid(), planner(), test_a_refused_call_is_free_and_an_unanswered_one_is_not(), test_a_task_a_day_and_the_approved_dollar_stop_before_the_call(), test_cost_command_and_only_your_tap_lifts_the_day() (+4 more)

### Community 93 - "Policy"
Cohesion: 0.23
Nodes (5): PendingAction, Policy, test_audit_never_raises(), test_decisions(), test_pending_expires()

### Community 94 - "test_routine.py"
Cohesion: 0.18
Nodes (7): git(), hand(), test_both_wake_phrases_work_the_way_they_are_heard(), test_night_work_lands_on_its_own_branch_only_when_the_test_passes(), test_pointing_moves_pinching_clicks_once_and_other_hands_do_nothing(), test_three_fingers_change_tabs_and_volume(), HandControl

### Community 95 - "_frozen_tabs"
Cohesion: 0.33
Nodes (3): _frozen_tabs(), test_a_leftover_search_tab_is_closed_and_a_frozen_tab_of_yours_is_only_named(), connect()

### Community 99 - "HoloDesk guide"
Cohesion: 0.13
Nodes (14): AI cost limits, Gestures (desktop app, needs the camera), HoloDesk guide, HoloDesk or ElevateU's Auto Apply?, Job cards, Start and stop, Telegram, Things to say or type (+6 more)

### Community 100 - "test_tasks.py"
Cohesion: 0.19
Nodes (6): Blocked, rig(), test_a_killed_process_carries_on_after_its_last_finished_step(), test_a_long_run_says_so_now_and_then_and_repeated_crashes_park_it(), long(), test_what_cannot_be_undone_runs_once_and_an_unclear_one_is_never_repeated()

### Community 103 - "run_evals.py"
Cohesion: 0.23
Nodes (8): _env(), _env_bool(), _env_ids(), _env_int(), load_config(), main(), run_case(), stub_registry()

### Community 104 - "Transient"
Cohesion: 0.22
Nodes (6): Stopped, Transient, Yielded, test_a_passing_fault_is_retried_three_times_then_parked_with_the_reason(), flaky(), go()

### Community 105 - "CodexBridge"
Cohesion: 0.13
Nodes (6): CodexBridge, Quiet, QuietClaude, QuietCodex, rig(), test_nobody_is_asked_at_night()

### Community 106 - "test_instant.py"
Cohesion: 0.29
Nodes (7): match(), instant_engine(), test_a_failed_instant_command_goes_to_the_model(), test_instant_runs_without_the_model_and_is_logged(), test_kill_switch_covers_instant_commands(), test_match(), test_start_menu_apps_are_cached_and_codex_finds_its_app()

### Community 107 - "build_engine"
Cohesion: 0.22
Nodes (5): build_engine(), _lazy(), _make_screen_agent(), _make_task_agent(), main()

### Community 109 - "test_job_apply.py"
Cohesion: 0.26
Nodes (8): fill_one(), preview(), test_a_changed_form_is_shown_again_not_sent(), test_an_unclear_submit_is_never_pressed_again_until_you_say_so(), test_lever_forms_are_read_as_questions_not_as_single_boxes(), test_missing_answers_skip_stop_and_no_confirmation(), test_preview_then_one_approved_submit_then_tracker(), test_resume_and_letter_go_to_their_own_boxes_and_a_lost_resume_blocks_the_submit()

### Community 110 - "speak"
Cohesion: 0.40
Nodes (4): analyze_screen(), _run(), speak(), record_tts_finished()

### Community 111 - "Design: one loop that sees, acts and checks (round 4)"
Cohesion: 0.50
Nodes (3): Design: one loop that sees, acts and checks (round 4), Risks, Verdict on the current architecture

### Community 112 - "Tool"
Cohesion: 0.10
Nodes (6): build(), _keys(), run_action(), _Screen, Tool, ToolRegistry

### Community 114 - "read_google"
Cohesion: 0.22
Nodes (8): _automation_on(), _debug_port_open(), _find_chrome_executable(), is_enabled(), _launch_automation_chrome(), _profile_dir(), read_google(), test_chrome_is_launched_with_notification_prompts_off()

### Community 115 - "is_yes"
Cohesion: 0.17
Nodes (13): _answers_pending_confirmation(), is_no(), is_yes(), _norm_reply(), 1. The user, the goal, the machine, 3. Evals and measurements (all real), 6. Current architecture (files to know), 7. Verified vs not verified (+5 more)

### Community 118 - "Handoff round 2: browser reliability (after the first live voice test)"
Cohesion: 0.40
Nodes (4): 1. What happened in the live voice test (2026-11-13, Windows, real mic), 3. Fixes I (Claude Opus, local) made. Please review them and suggest improvements, 4. Done means, Handoff round 2: browser reliability (after the first live voice test)

### Community 119 - "used_percent"
Cohesion: 0.40
Nodes (3): used_percent(), walk(), test_night_stops_before_the_limit_and_never_commits_a_key()

## Knowledge Gaps
- **48 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TaskAgent` connect `TaskAgent` to `browser.py`, `build_engine`, `main.py`, `OpenAIClient`, `GroqClient`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Are the 63 inferred relationships involving `ToolContext` (e.g. with `_find_tool()` and `ReplyEngine`) actually correct?**
  _`ToolContext` has 63 INFERRED edges - model-reasoned connections that need verification._
- **Should `desktop.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09643605870020965 - nodes in this community are weakly interconnected._
- **Why does `ToolError` connect `desktop.py` to `browser.py`, `gmail_draft_reply`, `say`, `build`, `record`, `Risk`, `ToolContext`, `ReplyEngine`, `helpers.py`, `test_page_map.py`, `Tool`, `reminders.py`, `computer.py`, `test_ui_loop.py`, `test_browser_tools.py`, `test_tools.py`, `system.py`, `ui.py`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `ToolError` (e.g. with `ReplyEngine` and `_move_risk()`) actually correct?**
  _`ToolError` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `say` be split into smaller, more focused modules?**
  _Cohesion score 0.09115805946791862 - nodes in this community are weakly interconnected._
- **Why does `ToolContext` connect `ToolContext` to `desktop.py`, `Risk`, `ReplyEngine`, `computer.py`, `os`, `live_tasks.py`, `test_tools.py`, `system.py`, `test_page_map.py`, `reminders.py`, `test_browser_tools.py`, `test_integration.py`, `ui.py`, `browser.py`, `gmail_draft_reply`, `build`, `test_ui_loop.py`, `test_phone.py`, `TelegramSender`, `Tool`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._