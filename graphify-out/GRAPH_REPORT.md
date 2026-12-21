# Graph Report - holodesk-next  (2026-12-21)

## Corpus Check
- 132 files · ~140,926 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .example 1, .jsonl 1)

## Summary
- 2508 nodes · 6539 edges · 145 communities (93 shown, 52 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 602 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `393bdb5f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- desktop.py
- say
- TaskAgent
- test_low_latency.py
- browser.py
- MemoryStore
- policy.py
- MemoryAgent
- 🧠 HoloDesk
- ui.py
- _Task
- OrchestratorAgent
- VoiceAssistantThread
- Database
- main.py
- Planner
- HoloDesk Project State
- GestureDetector
- computer.py
- json
- GroqClient
- re
- live_tasks.py
- test_free_first.py
- ToolContext
- 12. Production Checklist — Every Step
- Holodesk v2 full architecture.md
- system.py
- 5. Agent System — Every Agent Explained
- 4. Threading Model — The Foundation
- FakeLocator
- wait_for_page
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
- Policy
- FakePage
- browser_new_tab
- time
- test_integration.py
- test_remote.py
- ReplyEngine
- CloudSTT
- HoloDesk (brain v3)
- Handoff round 3: interact with any page element, not per-site selectors
- OpenAIClient
- test_browser_tools.py
- Tasks
- build
- gmail.py
- test_outreach.py
- FakeElement
- playwright_controller.py
- ToolError
- engine.py
- Monitors
- CodeBridge
- tasks.py
- muse.py
- ApplyError
- call
- test_phone.py
- fixture
- daemon.py
- os
- _screen_view
- live_tasks.md
- TelegramBridge
- job_apply.py
- Store
- shut
- test_code_bridge.py
- test_routine.py
- instant.py
- is_yes
- test_a_leftover_search_tab_is_closed_and_a_frozen_tab_of_yours_is_only_named
- HandControl
- FakeBrowser
- budget.py
- HoloDesk guide
- test_tasks.py
- JobAgent
- wait_for_page
- Listener
- meter
- HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)
- test_instant.py
- FakeTelegram
- Run
- receipts.py
- speak
- Handoff: stitch Playwright browser tools into brain v3
- Risk
- _join_spelled
- HoloDesk: low latency, low cost
- gmail_page
- FakeDisplay
- FakeKeyboard
- Terminal
- NoToken
- Paid
- Third-party notices
- prepare.py
- serve
- _is_read_only
- ._handle_call
- test_two_calls_at_the_same_moment_cannot_book_the_same_cents
- .__init__
- test_jobs.py
- _pw
- tab
- shift

## God Nodes (most connected - your core abstractions)
1. `ToolContext` - 108 edges
2. `ToolError` - 98 edges
3. `say()` - 93 edges
4. `make_engine()` - 93 edges
5. `call()` - 83 edges
6. `Risk` - 69 edges
7. `ReplyEngine` - 61 edges
8. `Reply` - 59 edges
9. `TaskAgent` - 55 edges
10. `Tool` - 50 edges

## Surprising Connections (you probably didn't know these)
- `Step 7: Screen Vision (NEW)` --references--> `analyze_screen()`  [INFERRED]
  PROJECT_STATE.md → app/main.py
- `4. What I (Claude Opus, local) fixed this round. Review briefly` --references--> `_join_spelled()`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `1. Goal (the user's words, condensed)` --references--> `Reply`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `3. Fixes I (Claude Opus, local) made. Please review them and suggest improvements` --references--> `browser_open_result()`  [INFERRED]
  docs/HANDOFF_ROUND2.md → brain/tools/browser.py
- `Review of fixes A, B, C` --references--> `browser_play_pause()`  [INFERRED]
  docs/HANDOFF_ROUND2.md → brain/tools/browser.py

## Import Cycles
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/__init__.py`
- 4-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`

## Communities (145 total, 52 thin omitted)

### Community 0 - "desktop.py"
Cohesion: 0.10
Nodes (34): open_in_automation(), build(), clipboard(), close_app(), _find_window(), _focus(), focus_window(), _foreground_title() (+26 more)

### Community 1 - "say"
Cohesion: 0.11
Nodes (49): Reply, call(), say(), test_send_shows_the_draft_and_waits_for_yes(), checked_engine(), _shell(), test_a_new_request_instead_of_yes_does_not_run_the_held_step(), test_a_promise_with_no_tool_call_is_challenged_even_after_other_tools() (+41 more)

### Community 3 - "test_low_latency.py"
Cohesion: 0.12
Nodes (14): resets_at(), PromptWatch, read_prompt(), last(), picture(), running(), test_an_old_question_further_up_is_not_answered(), test_anything_else_is_shown_and_left_alone() (+6 more)

### Community 4 - "browser.py"
Cohesion: 0.16
Nodes (15): job(), _gmail(), gmail_attach(), job(), job(), _host(), _is_liked(), _known() (+7 more)

### Community 5 - "MemoryStore"
Cohesion: 0.12
Nodes (14): MemoryStore, _norm(), _overlap(), redact(), tokenize(), test_audit_keeps_structure_and_redacts_values(), test_facts_dedupe_and_update(), test_forget_removes_matching_facts_only() (+6 more)

### Community 6 - "policy.py"
Cohesion: 0.26
Nodes (10): classify_shell(), Decision, Risk, describe(), test_git_branch_deletes_are_not_read_only(), test_anything_that_could_change_something_still_asks(), test_catastrophic_commands_are_blocked(), test_changing_commands_need_confirmation() (+2 more)

### Community 8 - "🧠 HoloDesk"
Cohesion: 0.08
Nodes (22): Adding a tool, Architecture, First run, HoloDesk Brain v3, Phone setup (5 minutes), Running 24/7, What changed, Acknowledgments (+14 more)

### Community 9 - "ui.py"
Cohesion: 0.08
Nodes (39): _automation_on(), _click_ref_risk(), _click_risk(), build(), _channel(), _click_risk(), _descendants(), _is_holodesk_chrome() (+31 more)

### Community 10 - "_Task"
Cohesion: 0.18
Nodes (4): _is_stop(), _t(), _Task, test_stop_words()

### Community 12 - "VoiceAssistantThread"
Cohesion: 0.11
Nodes (3): VoiceAssistantThread, hear(), read_tts_state()

### Community 14 - "main.py"
Cohesion: 0.05
Nodes (7): _get_active_window(), _is_blocked(), ask_ai(), setup_transparent_window(), stop_ai_speech(), CameraThread, record_tts_finished()

### Community 16 - "HoloDesk Project State"
Cohesion: 0.12
Nodes (16): API Keys Required, Architecture Decisions Made (Permanent Cuts), Current Status: Step 7 COMPLETE, Dependencies (requirement.txt), File Structure (Current), For New Chat Session, Gestures, Gestures + Voice Commands (Full List) (+8 more)

### Community 18 - "computer.py"
Cohesion: 0.08
Nodes (16): build(), computer_task(), _keys(), _png(), _result(), run_action(), _Screen, 10. Rounds 4 and 5 (cloud, 2026-11-14 and 15) (+8 more)

### Community 19 - "json"
Cohesion: 0.06
Nodes (21): _parse_facts(), redact_obj(), is_live(), arrived(), ask(), Bridge, write(), by_hand() (+13 more)

### Community 20 - "GroqClient"
Cohesion: 0.10
Nodes (6): ChatAgent, ChatResult, generate_briefing(), _insert_demo_data(), on_startup(), GroqClient

### Community 21 - "re"
Cohesion: 0.06
Nodes (40): best_proof(), build(), check_letter(), content(), entries(), _hits(), KitError, letter() (+32 more)

### Community 22 - "live_tasks.py"
Cohesion: 0.12
Nodes (23): check_attached(), check_downloads(), check_form(), check_liked(), check_note(), check_result_opened(), check_sent(), check_stopped() (+15 more)

### Community 23 - "test_free_first.py"
Cohesion: 0.08
Nodes (22): fill_one(), text(), test_a_paid_model_is_only_asked_after_your_tap_and_only_for_that_task(), test_a_refused_price_at_the_laptop_goes_to_the_phone_and_never_to_the_old_router(), test_another_forms_open_questions_are_dropped(), test_known_things_never_reach_a_model(), test_sponsorship_is_answered_only_when_your_facts_settle_it(), test_the_limits_still_stop_a_task_you_allowed() (+14 more)

### Community 24 - "ToolContext"
Cohesion: 0.15
Nodes (25): build_default_registry(), _bs(), build(), call_me(), forget_memory(), get_datetime(), _need_memory(), notify_phone() (+17 more)

### Community 25 - "12. Production Checklist — Every Step"
Cohesion: 0.18
Nodes (11): 12. Production Checklist — Every Step, Phase 0: Foundation, Phase 1: Data Layer, Phase 2: Face ID, Phase 3: Screen Vision, Phase 4: Calendar, Phase 5: Morning Briefing, Phase 6: Chatbot Panel (+3 more)

### Community 26 - "Holodesk v2 full architecture.md"
Cohesion: 0.22
Nodes (8): 10. Improvement Tracking — How HoloDesk Gets Better, 13. Folder Structure, 16. Tech Stack Reference, 2. Why This Is Different, Ambient Multi-Agent Desktop Co-pilot, HoloDesk v2 — Full Production Architecture, TABLE OF CONTENTS, The One-Line Pitch

### Community 27 - "system.py"
Cohesion: 0.12
Nodes (25): shell_effects(), refresh_start_apps(), build(), close_programs(), windows(), _foreground_title(), kill_process(), list_processes() (+17 more)

### Community 28 - "5. Agent System — Every Agent Explained"
Cohesion: 0.25
Nodes (8): 5.1 OrchestratorAgent — The Brain, 5.2 ScreenAgent — Eyes on Your Desktop, 5.3 MemoryAgent — The Learning System, 5.4 CalendarAgent — Schedule Awareness, 5.5 VoiceAgent — Speech In and Out, 5.6 TaskAgent — Does Things For You, 5.7 ChatAgent — Conversation Handler, 5. Agent System — Every Agent Explained

### Community 29 - "4. Threading Model — The Foundation"
Cohesion: 0.29
Nodes (7): 4.1 Why Threading Matters Here, 4.2 Thread Architecture, 4.3 Queue Architecture, 4.4 Camera Thread — Production Implementation, 4.5 Gesture Detector — The Debounce Fix, 4.6 Main Render Loop — Never Blocks, 4. Threading Model — The Foundation

### Community 31 - "wait_for_page"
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

### Community 45 - "test_page_map.py"
Cohesion: 0.18
Nodes (23): click(), type_(), ref_of(), test_a_click_that_opens_a_tab_makes_it_the_current_tab(), test_click_returns_what_changed_and_the_fresh_view(), test_comment_button_only_opens_the_box_until_something_is_typed(), test_compose_resolves_a_contact_by_name_and_reads_the_draft_back(), test_compose_says_what_is_missing() (+15 more)

### Community 49 - "reminders.py"
Cohesion: 0.08
Nodes (16): build(), due(), load(), remind_me(), reminders(), remove(), _save(), Alerts (+8 more)

### Community 53 - "Meter"
Cohesion: 0.22
Nodes (4): Meter, price(), _usd(), test_a_yes_covers_one_model_and_background_work_is_never_paid()

### Community 54 - "Policy"
Cohesion: 0.24
Nodes (5): PendingAction, Policy, test_audit_never_raises(), test_decisions(), test_pending_expires()

### Community 55 - "FakePage"
Cohesion: 0.16
Nodes (3): FakePage, test_open_result_falls_back_to_generic_results_on_other_sites(), test_play_pause_falls_back_when_the_key_does_nothing_and_off_youtube()

### Community 56 - "browser_new_tab"
Cohesion: 0.20
Nodes (13): browser_close_tab(), browser_new_tab(), _url_for(), 1. What happened in the live voice test (2026-11-13, Windows, real mic), 2. Your task (in priority order), 3. Fixes I (Claude Opus, local) made. Please review them and suggest improvements, 4. Done means, 5. Your notes for the next round (+5 more)

### Community 57 - "time"
Cohesion: 0.14
Nodes (8): main(), run_case(), stub_registry(), claude_code_task(), main(), check_open(), title_in_front(), now()

### Community 58 - "test_integration.py"
Cohesion: 0.12
Nodes (12): BrainConfig, OpenAICompatibleBackend, resolve_models(), _completion(), FakeHTTP, Resp, test_backend_parses_tool_calls_including_double_encoded_arguments(), test_backend_raises_on_client_error() (+4 more)

### Community 59 - "test_remote.py"
Cohesion: 0.25
Nodes (22): says(), test_every_task_leaves_a_receipt(), test_only_a_spoken_change_reaches_the_running_task_and_one_too_late_is_its_own_task(), test_status_words_never_reach_a_model_or_the_queue(), drain(), FakeSTT, make_bridge(), test_a_message_sent_while_a_task_runs_is_its_own_task_and_only_stop_reaches_it() (+14 more)

### Community 61 - "CloudSTT"
Cohesion: 0.08
Nodes (24): CloudSTT, _drop_prompt_echo(), _env(), _looks_like_silence(), _prompt(), transcribe_command(), clean_for_speech(), _env() (+16 more)

### Community 62 - "HoloDesk (brain v3)"
Cohesion: 0.50
Nodes (3): HoloDesk (brain v3), Rules, Save tokens

### Community 64 - "Handoff round 3: interact with any page element, not per-site selectors"
Cohesion: 0.18
Nodes (10): 1. Goal (the user's words, condensed), 1b. Long-term architecture (design for it now, build it in later rounds), 2. Live voice test of round 2 (2026-11-13, Windows, real mic), 4. What I (Claude Opus, local) fixed this round. Review briefly, 5. Done means, 6. Your notes for the next round, Handoff round 3: interact with any page element, not per-site selectors, Most likely to need a fix after the live test (+2 more)

### Community 66 - "test_browser_tools.py"
Cohesion: 0.12
Nodes (14): test_a_failed_open_is_an_error_and_never_a_second_chrome(), test_back_counts_as_done_when_the_page_changed_despite_a_timeout(), test_back_goes_back_and_says_when_it_cannot(), test_brain_starts_without_playwright_and_reports_it(), test_everything_is_off_until_enabled(), test_normal_browser_is_used_only_when_automation_is_off(), test_open_result_clicks_the_nth_video_and_reports_it(), test_open_result_says_when_there_are_too_few_or_none() (+6 more)

### Community 67 - "Tasks"
Cohesion: 0.10
Nodes (4): offer(), _minutes(), Tasks, test_a_slow_muse_loses_the_tab_after_five_minutes()

### Community 68 - "build"
Cohesion: 0.21
Nodes (21): browser_back(), browser_click_ref(), browser_open_result(), job(), browser_play_pause(), browser_read_page(), browser_switch_tab(), browser_type_ref() (+13 more)

### Community 69 - "gmail.py"
Cohesion: 0.17
Nodes (19): job(), _gmail_draft(), job(), job(), is_visible(), click_send(), compose(), compose_box() (+11 more)

### Community 70 - "test_outreach.py"
Cohesion: 0.08
Nodes (21): invite(), answer(), cards(), hunted(), mine(), test_a_saved_file_is_read_by_itself_and_only_for_this_hunt(), test_muse_shows_the_jobs_that_still_wait(), test_only_applicable_jobs_on_the_employers_form_become_cards() (+13 more)

### Community 72 - "playwright_controller.py"
Cohesion: 0.05
Nodes (42): _chrome(), browser_call(), click(), click_best(), close_tab(), _debug_port_open(), fill_field(), _find_chrome_executable() (+34 more)

### Community 73 - "ToolError"
Cohesion: 0.19
Nodes (20): _find_tool(), build(), delete_path(), find_files(), list_directory(), move_path(), _move_risk(), open_path() (+12 more)

### Community 74 - "engine.py"
Cohesion: 0.08
Nodes (21): detect_language(), FakeBackend, FallbackBackend, LLMBackend, LLMError, LLMResponse, make_backend(), _parse_tool_calls() (+13 more)

### Community 75 - "Monitors"
Cohesion: 0.20
Nodes (5): Monitors, read_sensors(), test_heat_is_reported_once_after_three_hot_checks(), test_battery_alert_fires_once_then_rearms(), test_disk_and_sustained_ram_alerts()

### Community 76 - "CodeBridge"
Cohesion: 0.05
Nodes (15): plain_list(), CodeBridge, CodexBridge, effects(), plain_command(), repos(), Night, Quiet (+7 more)

### Community 77 - "tasks.py"
Cohesion: 0.18
Nodes (4): NeedsYes, _bill(), Stopped, Yielded

### Community 78 - "muse.py"
Cohesion: 0.23
Nodes (7): _ask(), _facts(), mind(), _Nobody, pick_people(), reword(), _rows()

### Community 80 - "call"
Cohesion: 0.18
Nodes (17): harness(), engine_for(), test_a_task_that_hangs_is_stopped_and_failed(), hang(), test_form_task_checks_the_page_and_the_honest_refusal(), test_like_task_passes_only_when_the_page_shows_it_and_one_question_was_asked(), act(), loop() (+9 more)

### Community 81 - "test_phone.py"
Cohesion: 0.07
Nodes (14): CallSchedule, TwilioPhone, FakeSTT, FakeTwilio, phone_for(), Resp, test_a_call_briefs_takes_an_instruction_and_ends_on_goodbye(), test_a_dangerous_step_waits_for_yes_on_the_call() (+6 more)

### Community 82 - "fixture"
Cohesion: 0.16
Nodes (7): allowed(), chromium(), _no_installed_apps(), own_bridge(), own_meter(), own_records(), tab()

### Community 83 - "daemon.py"
Cohesion: 0.12
Nodes (5): start_apps(), _acquire_lock(), main(), _setup_logging(), main()

### Community 84 - "os"
Cohesion: 0.13
Nodes (12): build_engine(), _lazy(), _make_screen_agent(), _make_task_agent(), _env(), _env_bool(), _env_ids(), _env_int() (+4 more)

### Community 85 - "_screen_view"
Cohesion: 0.22
Nodes (6): changed(), part(), _point(), _point_click(), _screen_view(), test_an_unchanged_screen_is_not_paid_for_again_and_a_small_change_sends_a_small_picture()

### Community 87 - "TelegramBridge"
Cohesion: 0.13
Nodes (6): _done(), is_decision(), TelegramBridge, TelegramSender, test_while_muse_has_the_tab_the_chat_takes_its_decision_and_nothing_else(), phone()

### Community 88 - "job_apply.py"
Cohesion: 0.05
Nodes (36): _debug_port(), ask_text(), job_key(), applied(), ApplyError, attached(), choices(), click_named() (+28 more)

### Community 89 - "Store"
Cohesion: 0.09
Nodes (19): Answers, choose(), fact_fits(), fit(), kind(), norm(), plain(), questions() (+11 more)

### Community 90 - "shut"
Cohesion: 0.50
Nodes (3): shut(), test_the_panel_way_posts_the_jobs_in_the_chat_and_waits_for_your_yes(), test_your_yes_opens_telegram_web_and_asks_the_side_panel()

### Community 91 - "test_code_bridge.py"
Cohesion: 0.18
Nodes (10): judge(), question(), rig(), test_a_risky_command_waits_for_the_tap(), test_a_stranger_cannot_start_or_approve(), test_codex_resumes_its_own_session_not_claudes(), test_judge(), shell() (+2 more)

### Community 92 - "test_routine.py"
Cohesion: 0.13
Nodes (17): is_wake(), ask(), git(), Http, paid(), planner(), test_a_refused_call_is_free_and_an_unanswered_one_is_not(), test_a_task_a_day_and_the_approved_dollar_stop_before_the_call() (+9 more)

### Community 93 - "instant.py"
Cohesion: 0.20
Nodes (5): control(), match(), _plain(), test_match(), test_words_about_holodesk_itself()

### Community 94 - "is_yes"
Cohesion: 0.23
Nodes (9): _answers_pending_confirmation(), known(), is_no(), is_plain_no(), is_yes(), _norm_reply(), 6. Current architecture (files to know), test_spoken_confirmations_from_the_live_test() (+1 more)

### Community 96 - "HandControl"
Cohesion: 0.21
Nodes (4): hand(), test_pointing_moves_pinching_clicks_once_and_other_hands_do_nothing(), test_three_fingers_change_tabs_and_volume(), HandControl

### Community 97 - "FakeBrowser"
Cohesion: 0.16
Nodes (6): connected_controller(), FakeBrowser, test_controller_keeps_its_tab_unless_chrome_is_sure_the_user_moved(), test_controller_notices_a_killed_chrome_that_still_looks_connected(), test_controller_rebuilds_a_dead_connection_instead_of_failing(), test_controller_reports_an_error_when_chrome_cannot_come_back()

### Community 98 - "budget.py"
Cohesion: 0.18
Nodes (4): _k(), most_tokens(), OverBudget, _tokens()

### Community 99 - "HoloDesk guide"
Cohesion: 0.12
Nodes (15): AI cost limits, Gestures (desktop app, needs the camera), HoloDesk guide, HoloDesk or ElevateU's Auto Apply?, How Muse decides, Job cards, Start and stop, Telegram (+7 more)

### Community 100 - "test_tasks.py"
Cohesion: 0.14
Nodes (10): Blocked, Transient, rig(), test_a_killed_process_carries_on_after_its_last_finished_step(), test_a_long_run_says_so_now_and_then_and_repeated_crashes_park_it(), long(), test_a_passing_fault_is_retried_three_times_then_parked_with_the_reason(), flaky() (+2 more)

### Community 101 - "JobAgent"
Cohesion: 0.12
Nodes (6): JobAgent, slim(), stale(), facts_of(), load(), test_old_papers_block_the_form_and_only_new_ones_open_it()

### Community 102 - "wait_for_page"
Cohesion: 0.18
Nodes (7): wait_for_page(), job(), Design: one loop that sees, acts and checks (round 4), Risks, The loop, Verdict on the current architecture, 5. Your notes

### Community 103 - "Listener"
Cohesion: 0.20
Nodes (3): Listener, listen(), test_a_known_command_ends_at_once_a_sentence_soon_and_unfinished_words_wait()

### Community 105 - "HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)"
Cohesion: 0.20
Nodes (9): gmail_discard_draft(), job(), 1. The user, the goal, the machine, 3. Evals and measurements (all real), 5. The email saga in detail (the reason for round 4), 7. Verified vs not verified, 8. Open problems, 9. Process lessons for whoever continues (+1 more)

### Community 106 - "test_instant.py"
Cohesion: 0.43
Nodes (6): instant_engine(), test_a_failed_instant_command_goes_to_the_model(), test_a_named_button_is_clicked_only_when_there_is_exactly_one_and_risky_ones_still_ask(), test_an_app_named_first_opens_while_you_still_talk_and_only_once(), test_instant_runs_without_the_model_and_is_logged(), test_kill_switch_covers_instant_commands()

### Community 108 - "Run"
Cohesion: 0.18
Nodes (3): ask(), note(), Run

### Community 110 - "speak"
Cohesion: 0.22
Nodes (8): analyze_screen(), _run(), speak(), 1. What the user wants (their words, condensed), 2. What happened with email alone (a two-day saga, still not good), 3. Your task: think first, then build ONE general loop, 4. Rules, Handoff round 4: one obedient agent that sees, acts and checks

### Community 111 - "Handoff: stitch Playwright browser tools into brain v3"
Cohesion: 0.33
Nodes (5): 1. Where things stand (verified 2026-11-12/13 on the user's Windows laptop), 2. Known problems (not your task unless listed in section 3), 4. Done means, 5. How the user will test on Windows, Handoff: stitch Playwright browser tools into brain v3

### Community 112 - "Risk"
Cohesion: 0.13
Nodes (12): Tool, ToolRegistry, make_engine(), test_a_confirmed_action_that_failed_can_be_retried_once_without_asking_again(), test_a_reminder_is_not_looked_for_on_the_screen(), test_a_tool_that_needs_an_ok_is_held_by_the_same_policy_and_resumed(), test_only_the_newest_view_of_the_screen_stays_in_context(), test_shelved_tools_are_off_the_menu_until_find_tool_brings_them_in() (+4 more)

### Community 114 - "_join_spelled"
Cohesion: 0.20
Nodes (8): _join_spelled(), 1. Is the approach right?, 2. Earlier fixes by Claude Opus (from commit messages and diffs only), 3. Top 3 risks, Design: how HoloDesk sees and acts on any UI (round 3), 4. Every problem found live, its root cause, the fix (non-email), test_short_spelled_runs_stay_upper_case(), test_spelled_names_are_joined()

### Community 115 - "HoloDesk: low latency, low cost"
Cohesion: 0.20
Nodes (9): HoloDesk: low latency, low cost, Measured on the laptop, Not proven yet, Old tabs, Proof you asked for, Result, To go live, What changed (+1 more)

### Community 116 - "gmail_page"
Cohesion: 0.38
Nodes (6): gmail_page(), sendable_page(), test_draft_reply_needs_gmail_and_an_open_email(), test_draft_reply_opens_reply_writes_and_does_not_send(), on_click(), test_send_reports_sent_only_when_gmail_confirms()

### Community 125 - "prepare.py"
Cohesion: 0.27
Nodes (5): _coders(), hot(), _read_heat(), warm(), _windows()

### Community 126 - "serve"
Cohesion: 0.39
Nodes (5): serve(), do_GET(), do_POST(), _ok(), _send()

### Community 132 - "test_jobs.py"
Cohesion: 0.11
Nodes (13): hard_no(), decide(), make_agent(), mine(), test_a_hunt_filters_ranks_and_shows_cards_once(), test_good_jobs_get_through(), test_hard_filters_say_why(), test_muse_can_drop_a_job_but_never_bring_one_back() (+5 more)

### Community 136 - "_pw"
Cohesion: 0.25
Nodes (5): limit(), job(), job(), _first_run_note(), _pw()

## Knowledge Gaps
- **52 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TaskAgent` connect `TaskAgent` to `OpenAIClient`, `browser.py`, `main.py`, `.open_web_in_browser`, `GroqClient`, `os`, `browser_new_tab`, `._schedule_power_action`, `._resolve_app_name`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 67 inferred relationships involving `ToolContext` (e.g. with `_find_tool()` and `ReplyEngine`) actually correct?**
  _`ToolContext` has 67 INFERRED edges - model-reasoned connections that need verification._
- **Should `desktop.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10253699788583509 - nodes in this community are weakly interconnected._
- **Why does `ToolContext` connect `ToolContext` to `desktop.py`, `._handle_call`, `test_low_latency.py`, `browser.py`, `ui.py`, `_Task`, `computer.py`, `json`, `live_tasks.py`, `system.py`, `test_page_map.py`, `reminders.py`, `browser_new_tab`, `test_integration.py`, `ReplyEngine`, `test_browser_tools.py`, `build`, `ToolError`, `engine.py`, `call`, `test_phone.py`, `daemon.py`, `_screen_view`, `TelegramBridge`, `instant.py`, `wait_for_page`, `HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)`, `Risk`, `._instant`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `ToolError` (e.g. with `ReplyEngine` and `_move_risk()`) actually correct?**
  _`ToolError` has 19 INFERRED edges - model-reasoned connections that need verification._
- **Should `say` be split into smaller, more focused modules?**
  _Cohesion score 0.1138763197586727 - nodes in this community are weakly interconnected._
- **Why does `ToolError` connect `ToolError` to `desktop.py`, `test_browser_tools.py`, `browser.py`, `build`, `_pw`, `ui.py`, `engine.py`, `test_page_map.py`, `Risk`, `reminders.py`, `computer.py`, `call`, `gmail_page`, `_screen_view`, `ToolContext`, `system.py`, `ReplyEngine`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._