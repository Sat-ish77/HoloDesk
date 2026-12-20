# Graph Report - holodesk-main  (2026-12-19)

## Corpus Check
- 118 files · ~115,696 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .example 1, .jsonl 1)

## Summary
- 2091 nodes · 5278 edges · 127 communities (84 shown, 43 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 507 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dc4dd262`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- desktop.py
- say
- TaskAgent
- test_speech.py
- .ensure_page
- MemoryStore
- browser_open_result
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
- time
- GroqClient
- re
- live_tasks.py
- job_apply.py
- ToolContext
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
- test_code_bridge.py
- reminders.py
- FakePage
- daemon.py
- test_browser_tools.py
- test_page_map.py
- build_engine
- test_integration.py
- alerts.py
- open_in_automation
- ui.py
- HoloDesk (brain v3)
- Handoff round 3: interact with any page element, not per-site selectors
- browser.py
- browser_play_pause
- Tasks
- build
- gmail.py
- _visible_page
- FakeElement
- playwright_controller.py
- ToolError
- helpers.py
- _gmail_draft
- CodeBridge
- login_autofill
- test_ui_loop.py
- test_screen.py
- test_phone.py
- policy.py
- _LazyPlaywright
- live_tasks.md
- TelegramSender
- ._submit
- Store
- Meter
- llm.py
- Risk
- call
- test_routine.py
- Policy
- TelegramBridge
- ._hunt
- Planner
- HoloDesk guide
- test_tasks.py
- JobAgent
- Night
- HandControl
- Transient
- Quiet
- test_instant.py
- JobApply
- own_meter
- test_job_apply.py
- speak
- Handoff round 4: one obedient agent that sees, acts and checks
- ToolRegistry
- Monitors
- FakeTelegram
- HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)
- judge
- ._strip_echo_prefix
- CodexBridge
- rig
- used_percent
- Third-party notices

## God Nodes (most connected - your core abstractions)
1. `ToolContext` - 99 edges
2. `ToolError` - 97 edges
3. `say()` - 83 edges
4. `call()` - 79 edges
5. `make_engine()` - 79 edges
6. `Risk` - 67 edges
7. `Reply` - 57 edges
8. `TaskAgent` - 55 edges
9. `ReplyEngine` - 54 edges
10. `Tool` - 46 edges

## Surprising Connections (you probably didn't know these)
- `4. What I (Claude Opus, local) fixed this round. Review briefly` --references--> `_join_spelled()`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `1. Goal (the user's words, condensed)` --references--> `Reply`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `Risks` --references--> `computer_task()`  [INFERRED]
  docs/DESIGN_AGENT_LOOP.md → brain/tools/computer.py
- `3. Your task: think first, then build ONE general loop` --references--> `computer_task()`  [INFERRED]
  docs/HANDOFF_ROUND4.md → brain/tools/computer.py
- `1. What happened in the live voice test (2026-11-13, Windows, real mic)` --references--> `look_at_screen()`  [INFERRED]
  docs/HANDOFF_ROUND2.md → brain/tools/desktop.py

## Import Cycles
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 4-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`

## Communities (127 total, 43 thin omitted)

### Community 0 - "desktop.py"
Cohesion: 0.11
Nodes (33): build(), clipboard(), close_app(), _find_window(), _focus(), focus_window(), _foreground_title(), _from_task_agent() (+25 more)

### Community 1 - "say"
Cohesion: 0.12
Nodes (43): detect_language(), Reply, Tool, make_engine(), say(), checked_engine(), _shell(), test_a_confirmed_action_that_failed_can_be_retried_once_without_asking_again() (+35 more)

### Community 3 - "test_speech.py"
Cohesion: 0.05
Nodes (27): CallSchedule, TwilioPhone, CloudSTT, _drop_prompt_echo(), _env(), _looks_like_silence(), _prompt(), transcribe_command() (+19 more)

### Community 4 - ".ensure_page"
Cohesion: 0.13
Nodes (10): _automation_on(), _debug_port(), _debug_port_open(), _find_chrome_executable(), is_enabled(), _launch_automation_chrome(), PlaywrightController, _profile_dir() (+2 more)

### Community 5 - "MemoryStore"
Cohesion: 0.08
Nodes (20): MemoryStore, _norm(), _overlap(), redact(), redact_obj(), tokenize(), note(), main() (+12 more)

### Community 6 - "browser_open_result"
Cohesion: 0.22
Nodes (9): browser_open_result(), 1. What happened in the live voice test (2026-11-13, Windows, real mic), 3. Fixes I (Claude Opus, local) made. Please review them and suggest improvements, 4. Done means, Handoff round 2: browser reliability (after the first live voice test), test_open_result_clicks_the_nth_video_and_reports_it(), test_open_result_falls_back_to_generic_results_on_other_sites(), test_open_result_says_when_there_are_too_few_or_none() (+1 more)

### Community 7 - "MemoryAgent"
Cohesion: 0.07
Nodes (3): _get_active_window(), _is_blocked(), MemoryAgent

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
Cohesion: 0.05
Nodes (9): generate_briefing(), ask_ai(), setup_transparent_window(), stop_ai_speech(), _insert_demo_data(), on_startup(), CameraThread, record_tts_finished() (+1 more)

### Community 16 - "HoloDesk Project State"
Cohesion: 0.13
Nodes (14): API Keys Required, Architecture Decisions Made (Permanent Cuts), Current Status: Step 7 COMPLETE, Dependencies (requirement.txt), File Structure (Current), For New Chat Session, Gestures, Gestures + Voice Commands (Full List) (+6 more)

### Community 18 - "computer.py"
Cohesion: 0.08
Nodes (14): build(), computer_task(), _keys(), _png(), _result(), run_action(), _Screen, _Block (+6 more)

### Community 19 - "time"
Cohesion: 0.07
Nodes (16): meter(), load_config(), _parse_facts(), _parse_tool_calls(), shell_effects(), refresh_start_apps(), start_apps(), main() (+8 more)

### Community 20 - "GroqClient"
Cohesion: 0.16
Nodes (3): ChatAgent, ChatResult, GroqClient

### Community 21 - "re"
Cohesion: 0.06
Nodes (35): best_proof(), build(), check_letter(), content(), entries(), _hits(), KitError, letter() (+27 more)

### Community 22 - "live_tasks.py"
Cohesion: 0.12
Nodes (24): check_attached(), check_downloads(), check_form(), check_liked(), check_note(), check_result_opened(), check_sent(), check_stopped() (+16 more)

### Community 23 - "job_apply.py"
Cohesion: 0.08
Nodes (21): is_live(), Answers, ask_text(), choose(), fact_fits(), fit(), kind(), norm() (+13 more)

### Community 24 - "ToolContext"
Cohesion: 0.15
Nodes (23): build_default_registry(), _bs(), build(), call_me(), forget_memory(), get_datetime(), _need_memory(), notify_phone() (+15 more)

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
Cohesion: 0.13
Nodes (15): job(), job(), _look(), _outcome(), _plain(), _remember(), _resolve(), _settle() (+7 more)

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

### Community 45 - "test_code_bridge.py"
Cohesion: 0.22
Nodes (8): plain_command(), question(), test_a_risky_command_waits_for_the_tap(), test_a_stranger_cannot_start_or_approve(), test_codex_resumes_its_own_session_not_claudes(), test_plain_command_unwraps_only_a_bare_wrapper(), test_stop_ends_it_and_resume_continues_the_same_session(), until()

### Community 49 - "reminders.py"
Cohesion: 0.10
Nodes (12): build(), due(), load(), remind_me(), reminders(), remove(), _save(), Alerts (+4 more)

### Community 53 - "FakePage"
Cohesion: 0.09
Nodes (5): job(), FakeContext, FakeKeyboard, FakePage, tab()

### Community 54 - "daemon.py"
Cohesion: 0.17
Nodes (4): _acquire_lock(), main(), _setup_logging(), main()

### Community 55 - "test_browser_tools.py"
Cohesion: 0.09
Nodes (19): gmail_draft_reply(), connected_controller(), FakeBrowser, gmail_page(), sendable_page(), test_a_failed_open_is_an_error_and_never_a_second_chrome(), test_back_counts_as_done_when_the_page_changed_despite_a_timeout(), test_back_goes_back_and_says_when_it_cannot() (+11 more)

### Community 56 - "test_page_map.py"
Cohesion: 0.18
Nodes (23): click(), type_(), ref_of(), test_a_click_that_opens_a_tab_makes_it_the_current_tab(), test_click_returns_what_changed_and_the_fresh_view(), test_comment_button_only_opens_the_box_until_something_is_typed(), test_compose_resolves_a_contact_by_name_and_reads_the_draft_back(), test_compose_says_what_is_missing() (+15 more)

### Community 57 - "build_engine"
Cohesion: 0.17
Nodes (10): build_engine(), _lazy(), _make_screen_agent(), _make_task_agent(), BrainConfig, _env(), _env_bool(), _env_ids() (+2 more)

### Community 58 - "test_integration.py"
Cohesion: 0.20
Nodes (8): OpenAICompatibleBackend, _completion(), FakeHTTP, Resp, test_backend_parses_tool_calls_including_double_encoded_arguments(), test_backend_raises_on_client_error(), test_backend_retries_rate_limits_then_succeeds(), test_system_tools_work_on_this_machine()

### Community 59 - "alerts.py"
Cohesion: 0.10
Nodes (12): page(), pay(), serve(), do_GET(), do_POST(), _ok(), _send(), parse_agenda() (+4 more)

### Community 60 - "open_in_automation"
Cohesion: 0.33
Nodes (4): _first_run_note(), open_in_automation(), test_everything_is_off_until_enabled(), test_the_separate_chrome_profile_is_explained_once()

### Community 61 - "ui.py"
Cohesion: 0.09
Nodes (32): _click_ref_risk(), _click_risk(), build(), _channel(), _click_risk(), _descendants(), _is_holodesk_chrome(), _is_password() (+24 more)

### Community 62 - "HoloDesk (brain v3)"
Cohesion: 0.50
Nodes (3): HoloDesk (brain v3), Rules, Save tokens

### Community 64 - "Handoff round 3: interact with any page element, not per-site selectors"
Cohesion: 0.18
Nodes (10): 1. Goal (the user's words, condensed), 1b. Long-term architecture (design for it now, build it in later rounds), 2. Live voice test of round 2 (2026-11-13, Windows, real mic), 4. What I (Claude Opus, local) fixed this round. Review briefly, 5. Done means, 6. Your notes for the next round, Handoff round 3: interact with any page element, not per-site selectors, Most likely to need a fix after the live test (+2 more)

### Community 65 - "browser.py"
Cohesion: 0.16
Nodes (15): job(), _gmail(), job(), job(), _host(), _is_liked(), _known(), _on_gmail() (+7 more)

### Community 66 - "browser_play_pause"
Cohesion: 0.18
Nodes (11): browser_play_pause(), 1. Where things stand (verified 2026-11-12/13 on the user's Windows laptop), 2. Known problems (not your task unless listed in section 3), 3. The task: Playwright browser tools, 4. Done means, 5. How the user will test on Windows, Handoff: stitch Playwright browser tools into brain v3, Playwright browser tools (added 2026-11-13; cloud only, never run against a real browser) (+3 more)

### Community 68 - "build"
Cohesion: 0.11
Nodes (33): browser_back(), browser_click_ref(), browser_close_tab(), browser_new_tab(), job(), browser_read_page(), job(), browser_type_ref() (+25 more)

### Community 69 - "gmail.py"
Cohesion: 0.28
Nodes (12): job(), job(), type_into(), click_send(), compose(), compose_open(), _fill(), fill_message() (+4 more)

### Community 72 - "playwright_controller.py"
Cohesion: 0.15
Nodes (15): browser_call(), close_tab(), list_tabs(), new_tab(), open_in_automation_browser(), job(), open_url(), page_text() (+7 more)

### Community 73 - "ToolError"
Cohesion: 0.19
Nodes (20): _find_tool(), build(), delete_path(), find_files(), list_directory(), move_path(), _move_risk(), open_path() (+12 more)

### Community 74 - "helpers.py"
Cohesion: 0.12
Nodes (17): FakeBackend, LLMError, LLMResponse, ToolCall, test_fallback_answers_when_primary_fails(), groq_down(), test_fallback_skips_primary_after_a_failure(), groq_down() (+9 more)

### Community 75 - "_gmail_draft"
Cohesion: 0.24
Nodes (10): _gmail_draft(), job(), job(), click(), is_visible(), _locator(), press_key(), read_text() (+2 more)

### Community 77 - "login_autofill"
Cohesion: 0.31
Nodes (8): click_best(), fill_field(), _first_visible(), login_autofill(), password_filled(), pick_saved(), submit(), snapshot()

### Community 80 - "test_ui_loop.py"
Cohesion: 0.21
Nodes (15): harness(), engine_for(), test_form_task_checks_the_page_and_the_honest_refusal(), test_like_task_passes_only_when_the_page_shows_it_and_one_question_was_asked(), act(), loop(), test_a_like_that_did_not_take_cannot_be_reported_as_done(), test_an_email_with_look_click_type_alone() (+7 more)

### Community 81 - "test_screen.py"
Cohesion: 0.12
Nodes (13): look(), display(), FakeDisplay, _images(), test_a_click_in_the_picture_lands_on_the_matching_screen_point(), test_a_click_that_changes_nothing_is_reported_as_a_possible_miss(), test_a_pixel_click_is_held_when_its_name_or_what_is_under_it_is_risky(), test_a_private_window_is_not_captured() (+5 more)

### Community 83 - "test_phone.py"
Cohesion: 0.16
Nodes (10): FakeSTT, FakeTwilio, phone_for(), Resp, test_a_call_briefs_takes_an_instruction_and_ends_on_goodbye(), test_a_dangerous_step_waits_for_yes_on_the_call(), test_a_failed_dial_is_reported_not_raised(), test_every_listening_turn_records_with_the_absolute_hold_url() (+2 more)

### Community 84 - "policy.py"
Cohesion: 0.15
Nodes (8): _answers_pending_confirmation(), is_no(), is_plain_no(), _is_read_only(), is_yes(), _norm_reply(), test_spoken_confirmations_from_the_live_test(), test_yes_no_in_both_languages()

### Community 88 - "._submit"
Cohesion: 0.14
Nodes (10): click_named(), _fit_for_telegram(), form_frame(), look(), check(), press(), mark_applied(), missing() (+2 more)

### Community 89 - "Store"
Cohesion: 0.26
Nodes (3): job_key(), Store, test_an_applied_job_stays_applied_and_comes_back_after_a_week()

### Community 90 - "Meter"
Cohesion: 0.16
Nodes (6): Meter, limit(), OverBudget, price(), Http, test_calls_are_priced_and_a_task_and_a_day_stop_at_their_limit()

### Community 91 - "llm.py"
Cohesion: 0.17
Nodes (6): FallbackBackend, LLMBackend, make_backend(), resolve_models(), test_models_are_auto_selected_from_what_the_provider_serves(), test_models_fall_back_when_the_provider_lists_nothing()

### Community 92 - "Risk"
Cohesion: 0.28
Nodes (10): classify_shell(), Decision, Risk, test_git_branch_deletes_are_not_read_only(), test_anything_that_could_change_something_still_asks(), test_catastrophic_commands_are_blocked(), test_changing_commands_need_confirmation(), test_lookups_never_ask() (+2 more)

### Community 93 - "call"
Cohesion: 0.17
Nodes (16): call(), test_send_shows_the_draft_and_waits_for_yes(), test_blocked_tool_never_runs_and_model_is_told(), test_confirmation_is_per_source(), test_halt_clears_pending_confirmation(), test_halt_mid_task_stops_the_loop_and_stale_steering_is_dropped(), first(), test_new_words_mid_task_override_the_plan() (+8 more)

### Community 94 - "test_routine.py"
Cohesion: 0.17
Nodes (8): is_wake(), git(), planner(), shift(), test_both_wake_phrases_work_the_way_they_are_heard(), test_daily_work_is_queued_once_a_day_and_steps_aside_for_you(), test_night_work_lands_on_its_own_branch_only_when_the_test_passes(), test_three_days_make_a_habit_and_it_only_opens_programs_while_you_are_away()

### Community 95 - "Policy"
Cohesion: 0.23
Nodes (5): PendingAction, Policy, test_audit_never_raises(), test_decisions(), test_pending_expires()

### Community 97 - "._hunt"
Cohesion: 0.19
Nodes (3): slim(), facts_of(), load()

### Community 99 - "HoloDesk guide"
Cohesion: 0.15
Nodes (12): AI cost limits, Gestures (desktop app, needs the camera), HoloDesk guide, Job cards, Start and stop, Telegram, Things to say or type, Voice (desktop app) (+4 more)

### Community 100 - "test_tasks.py"
Cohesion: 0.19
Nodes (6): Blocked, rig(), test_a_killed_process_carries_on_after_its_last_finished_step(), test_a_long_run_says_so_now_and_then_and_repeated_crashes_park_it(), long(), test_what_cannot_be_undone_runs_once_and_an_unclear_one_is_never_repeated()

### Community 103 - "HandControl"
Cohesion: 0.21
Nodes (4): hand(), test_pointing_moves_pinching_clicks_once_and_other_hands_do_nothing(), test_three_fingers_change_tabs_and_volume(), HandControl

### Community 104 - "Transient"
Cohesion: 0.20
Nodes (7): ask(), Stopped, Transient, Yielded, test_a_passing_fault_is_retried_three_times_then_parked_with_the_reason(), flaky(), go()

### Community 105 - "Quiet"
Cohesion: 0.20
Nodes (4): Quiet, QuietClaude, QuietCodex, test_nobody_is_asked_at_night()

### Community 106 - "test_instant.py"
Cohesion: 0.29
Nodes (7): match(), instant_engine(), test_a_failed_instant_command_goes_to_the_model(), test_instant_runs_without_the_model_and_is_logged(), test_kill_switch_covers_instant_commands(), test_match(), test_start_menu_apps_are_cached_and_codex_finds_its_app()

### Community 108 - "own_meter"
Cohesion: 0.20
Nodes (4): chromium(), _no_installed_apps(), own_meter(), tab()

### Community 109 - "test_job_apply.py"
Cohesion: 0.31
Nodes (6): preview(), test_a_changed_form_is_shown_again_not_sent(), test_an_unclear_submit_is_never_pressed_again_until_you_say_so(), test_missing_answers_skip_stop_and_no_confirmation(), test_preview_then_one_approved_submit_then_tracker(), test_resume_and_letter_go_to_their_own_boxes_and_a_lost_resume_blocks_the_submit()

### Community 110 - "speak"
Cohesion: 0.28
Nodes (6): analyze_screen(), _run(), speak(), 6. Current architecture (files to know), Step 7: Screen Vision (NEW), What Was Built in Each Step

### Community 111 - "Handoff round 4: one obedient agent that sees, acts and checks"
Cohesion: 0.22
Nodes (6): 1. What the user wants (their words, condensed), 2. What happened with email alone (a two-day saga, still not good), 3. Your task: think first, then build ONE general loop, 4. Rules, 5. Your notes, Handoff round 4: one obedient agent that sees, acts and checks

### Community 113 - "Monitors"
Cohesion: 0.33
Nodes (3): Monitors, test_battery_alert_fires_once_then_rearms(), test_disk_and_sustained_ram_alerts()

### Community 115 - "HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)"
Cohesion: 0.29
Nodes (6): 1. The user, the goal, the machine, 3. Evals and measurements (all real), 7. Verified vs not verified, 8. Open problems, 9. Process lessons for whoever continues, HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)

### Community 116 - "judge"
Cohesion: 0.40
Nodes (3): judge(), test_judge(), shell()

### Community 119 - "rig"
Cohesion: 0.40
Nodes (4): job(), rig(), chat(), elevate()

### Community 120 - "used_percent"
Cohesion: 0.40
Nodes (3): used_percent(), walk(), test_night_stops_before_the_limit_and_never_commits_a_key()

## Knowledge Gaps
- **43 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ToolContext` connect `ToolContext` to `desktop.py`, `browser_open_result`, `ReplyEngine`, `computer.py`, `time`, `live_tasks.py`, `system.py`, `reminders.py`, `daemon.py`, `test_browser_tools.py`, `test_page_map.py`, `test_integration.py`, `ui.py`, `browser.py`, `browser_play_pause`, `build`, `ToolError`, `test_ui_loop.py`, `test_screen.py`, `test_phone.py`, `policy.py`, `TelegramSender`, `TelegramBridge`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Are the 63 inferred relationships involving `ToolContext` (e.g. with `_find_tool()` and `ReplyEngine`) actually correct?**
  _`ToolContext` has 63 INFERRED edges - model-reasoned connections that need verification._
- **Should `desktop.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10685249709639953 - nodes in this community are weakly interconnected._
- **Why does `TaskAgent` connect `TaskAgent` to `browser.py`, `.open_web_in_browser`, `._schedule_power_action`, `main.py`, `OpenAIClient`, `._resolve_app_name`, `GroqClient`, `build_engine`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `ToolError` (e.g. with `ReplyEngine` and `_move_risk()`) actually correct?**
  _`ToolError` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `say` be split into smaller, more focused modules?**
  _Cohesion score 0.1223529411764706 - nodes in this community are weakly interconnected._
- **Why does `make_engine()` connect `say` to `MemoryStore`, `test_remote.py`, `ReplyEngine`, `re`, `job_apply.py`, `ToolContext`, `test_browser_tools.py`, `build_engine`, `test_integration.py`, `ToolError`, `helpers.py`, `test_ui_loop.py`, `test_screen.py`, `test_phone.py`, `Risk`, `call`, `test_routine.py`, `test_instant.py`, `test_job_apply.py`, `ToolRegistry`, `rig`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._