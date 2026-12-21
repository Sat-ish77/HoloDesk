# Graph Report - holodesk-next  (2026-12-21)

## Corpus Check
- 131 files · ~136,562 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .example 1, .jsonl 1)

## Summary
- 2448 nodes · 6320 edges · 149 communities (93 shown, 56 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 581 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a3fa0098`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- desktop.py
- say
- TaskAgent
- tts.py
- .ensure_page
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
- Bridge
- HoloDesk Project State
- GestureDetector
- computer.py
- time
- ChatAgent
- re
- live_tasks.py
- answers.py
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
- test_bridge.py
- job_apply.py
- test_integration.py
- test_low_latency.py
- ReplyEngine
- stt.py
- HoloDesk (brain v3)
- Handoff round 3: interact with any page element, not per-site selectors
- OpenAIClient
- test_browser_tools.py
- Tasks
- browser.py
- gmail.py
- test_outreach.py
- FakeElement
- playwright_controller.py
- ToolError
- LLMError
- with_page
- CodeBridge
- TwilioPhone
- muse.py
- ApplyError
- call
- test_phone.py
- alerts.py
- os
- gmail_page
- _LazyPlaywright
- live_tasks.md
- TelegramBridge
- JobApply
- Store
- shut
- test_code_bridge.py
- paid
- vision_thread.py
- HandControl
- test_a_leftover_search_tab_is_closed_and_a_frozen_tab_of_yours_is_only_named
- test_routine.py
- FakeBrowser
- GroqClient
- HoloDesk guide
- test_tasks.py
- JobAgent
- Night
- engine.py
- _gmail_draft
- PromptWatch
- test_instant.py
- Quiet
- Run
- test_job_apply.py
- speak
- CloudSTT
- Risk
- _join_spelled
- HoloDesk: low latency, low cost
- Monitors
- FakeDisplay
- FakeKeyboard
- ._listener
- Listener
- FakeTelegram
- Third-party notices
- monitors.py
- serve
- CallSchedule
- .__init__
- decide
- ._reply
- hunted
- warm
- .__init__
- tab
- shift
- test_two_calls_at_the_same_moment_cannot_book_the_same_cents
- record

## God Nodes (most connected - your core abstractions)
1. `ToolContext` - 108 edges
2. `ToolError` - 98 edges
3. `say()` - 95 edges
4. `make_engine()` - 89 edges
5. `call()` - 83 edges
6. `Risk` - 69 edges
7. `ReplyEngine` - 60 edges
8. `Reply` - 58 edges
9. `TaskAgent` - 55 edges
10. `Tool` - 50 edges

## Surprising Connections (you probably didn't know these)
- `Step 7: Screen Vision (NEW)` --references--> `analyze_screen()`  [INFERRED]
  PROJECT_STATE.md → app/main.py
- `4. What I (Claude Opus, local) fixed this round. Review briefly` --references--> `_join_spelled()`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `1. Goal (the user's words, condensed)` --references--> `Reply`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `Risks` --references--> `computer_task()`  [INFERRED]
  docs/DESIGN_AGENT_LOOP.md → brain/tools/computer.py
- `1. What happened in the live voice test (2026-11-13, Windows, real mic)` --references--> `look_at_screen()`  [INFERRED]
  docs/HANDOFF_ROUND2.md → brain/tools/desktop.py

## Import Cycles
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/__init__.py`
- 4-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`

## Communities (149 total, 56 thin omitted)

### Community 0 - "desktop.py"
Cohesion: 0.10
Nodes (34): open_in_automation(), build(), clipboard(), close_app(), _find_window(), _focus(), focus_window(), _foreground_title() (+26 more)

### Community 1 - "say"
Cohesion: 0.11
Nodes (53): Reply, ToolCall, make_engine(), say(), test_send_shows_the_draft_and_waits_for_yes(), _shell(), test_a_confirmed_action_that_failed_can_be_retried_once_without_asking_again(), test_a_new_request_instead_of_yes_does_not_run_the_held_step() (+45 more)

### Community 3 - "tts.py"
Cohesion: 0.22
Nodes (9): clean_for_speech(), _env(), is_nepali(), pick_voice(), speak_neural(), synthesize(), wants_neural(), test_markdown_and_urls_are_not_read_aloud() (+1 more)

### Community 4 - ".ensure_page"
Cohesion: 0.10
Nodes (10): _chrome(), _debug_port(), _debug_port_open(), _frozen_tabs(), is_enabled(), PlaywrightController, _tab_visibility(), _visible_page() (+2 more)

### Community 5 - "MemoryStore"
Cohesion: 0.08
Nodes (20): detect_language(), MemoryStore, _norm(), _overlap(), redact(), tokenize(), main(), check_open() (+12 more)

### Community 6 - "policy.py"
Cohesion: 0.13
Nodes (17): _answers_pending_confirmation(), known(), classify_shell(), Decision, is_no(), is_plain_no(), _is_read_only(), is_yes() (+9 more)

### Community 7 - "MemoryAgent"
Cohesion: 0.07
Nodes (3): _get_active_window(), _is_blocked(), MemoryAgent

### Community 8 - "🧠 HoloDesk"
Cohesion: 0.08
Nodes (23): Adding a tool, Architecture, First run, HoloDesk Brain v3, Nepali, Phone setup (5 minutes), Running 24/7, What changed (+15 more)

### Community 9 - "ui.py"
Cohesion: 0.07
Nodes (35): _automation_on(), _click_ref_risk(), _click_risk(), _known(), _ref_summary(), _type_ref_risk(), _where(), changed() (+27 more)

### Community 10 - "_Task"
Cohesion: 0.17
Nodes (3): ask(), _t(), _Task

### Community 14 - "main.py"
Cohesion: 0.09
Nodes (3): ask_ai(), setup_transparent_window(), stop_ai_speech()

### Community 15 - "Bridge"
Cohesion: 0.27
Nodes (3): ask(), Bridge, leave()

### Community 16 - "HoloDesk Project State"
Cohesion: 0.12
Nodes (16): API Keys Required, Architecture Decisions Made (Permanent Cuts), Current Status: Step 7 COMPLETE, Dependencies (requirement.txt), File Structure (Current), For New Chat Session, Gestures, Gestures + Voice Commands (Full List) (+8 more)

### Community 18 - "computer.py"
Cohesion: 0.05
Nodes (27): computer_task(), _keys(), _png(), _result(), run_action(), _Screen, 1. What the user wants (their words, condensed), 2. What happened with email alone (a two-day saga, still not good) (+19 more)

### Community 19 - "time"
Cohesion: 0.06
Nodes (11): meter(), redact_obj(), _coders(), late(), repos(), resets_at(), desk(), now() (+3 more)

### Community 21 - "re"
Cohesion: 0.05
Nodes (43): best_proof(), build(), check_letter(), content(), entries(), _hits(), KitError, letter() (+35 more)

### Community 22 - "live_tasks.py"
Cohesion: 0.12
Nodes (24): check_attached(), check_downloads(), check_form(), check_liked(), check_note(), check_result_opened(), check_sent(), check_stopped() (+16 more)

### Community 23 - "answers.py"
Cohesion: 0.14
Nodes (14): Answers, choose(), fact_fits(), fit(), kind(), norm(), plain(), questions() (+6 more)

### Community 24 - "ToolContext"
Cohesion: 0.15
Nodes (21): build_default_registry(), _bs(), build(), forget_memory(), get_datetime(), _need_memory(), notify_phone(), recall_memory() (+13 more)

### Community 25 - "12. Production Checklist — Every Step"
Cohesion: 0.18
Nodes (11): 12. Production Checklist — Every Step, Phase 0: Foundation, Phase 1: Data Layer, Phase 2: Face ID, Phase 3: Screen Vision, Phase 4: Calendar, Phase 5: Morning Briefing, Phase 6: Chatbot Panel (+3 more)

### Community 26 - "Holodesk v2 full architecture.md"
Cohesion: 0.22
Nodes (8): 10. Improvement Tracking — How HoloDesk Gets Better, 13. Folder Structure, 16. Tech Stack Reference, 2. Why This Is Different, Ambient Multi-Agent Desktop Co-pilot, HoloDesk v2 — Full Production Architecture, TABLE OF CONTENTS, The One-Line Pitch

### Community 27 - "system.py"
Cohesion: 0.15
Nodes (21): build(), close_programs(), windows(), _foreground_title(), kill_process(), list_processes(), _match_processes(), _memory_by_app() (+13 more)

### Community 28 - "5. Agent System — Every Agent Explained"
Cohesion: 0.25
Nodes (8): 5.1 OrchestratorAgent — The Brain, 5.2 ScreenAgent — Eyes on Your Desktop, 5.3 MemoryAgent — The Learning System, 5.4 CalendarAgent — Schedule Awareness, 5.5 VoiceAgent — Speech In and Out, 5.6 TaskAgent — Does Things For You, 5.7 ChatAgent — Conversation Handler, 5. Agent System — Every Agent Explained

### Community 29 - "4. Threading Model — The Foundation"
Cohesion: 0.29
Nodes (7): 4.1 Why Threading Matters Here, 4.2 Thread Architecture, 4.3 Queue Architecture, 4.4 Camera Thread — Production Implementation, 4.5 Gesture Detector — The Debounce Fix, 4.6 Main Render Loop — Never Blocks, 4. Threading Model — The Foundation

### Community 31 - "wait_for_page"
Cohesion: 0.09
Nodes (20): job(), job(), _is_liked(), _look(), _outcome(), _plain(), _remember(), _resolve() (+12 more)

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
Cohesion: 0.12
Nodes (32): click(), look(), type_(), ref_of(), test_a_click_that_opens_a_tab_makes_it_the_current_tab(), test_click_returns_what_changed_and_the_fresh_view(), test_comment_button_only_opens_the_box_until_something_is_typed(), test_compose_resolves_a_contact_by_name_and_reads_the_draft_back() (+24 more)

### Community 49 - "reminders.py"
Cohesion: 0.11
Nodes (12): build(), due(), load(), remind_me(), reminders(), remove(), _save(), Alerts (+4 more)

### Community 53 - "Meter"
Cohesion: 0.16
Nodes (6): _k(), Meter, most_tokens(), price(), _tokens(), _usd()

### Community 54 - "Policy"
Cohesion: 0.23
Nodes (5): PendingAction, Policy, test_audit_never_raises(), test_decisions(), test_pending_expires()

### Community 55 - "FakePage"
Cohesion: 0.16
Nodes (3): FakePage, test_open_result_falls_back_to_generic_results_on_other_sites(), test_play_pause_falls_back_when_the_key_does_nothing_and_off_youtube()

### Community 56 - "test_bridge.py"
Cohesion: 0.08
Nodes (19): arrived(), think(), write(), by_hand(), decision(), _dropped(), gist(), inbox() (+11 more)

### Community 57 - "job_apply.py"
Cohesion: 0.10
Nodes (7): is_live(), pay(), applied(), attached(), fill(), fill_one(), claude_code_task()

### Community 58 - "test_integration.py"
Cohesion: 0.07
Nodes (21): BrainConfig, FallbackBackend, LLMBackend, make_backend(), OpenAICompatibleBackend, resolve_models(), 1. Where things stand (verified 2026-11-12/13 on the user's Windows laptop), 2. Known problems (not your task unless listed in section 3) (+13 more)

### Community 59 - "test_low_latency.py"
Cohesion: 0.12
Nodes (33): NoToken, last(), picture(), running(), test_anything_else_is_shown_and_left_alone(), test_every_task_leaves_a_receipt(), test_nothing_is_allowed_before_you_grant_the_window(), test_only_a_spoken_change_reaches_the_running_task_and_one_too_late_is_its_own_task() (+25 more)

### Community 60 - "ReplyEngine"
Cohesion: 0.11
Nodes (3): ReplyEngine, run_case(), stub_registry()

### Community 61 - "stt.py"
Cohesion: 0.13
Nodes (6): _drop_prompt_echo(), _env(), _looks_like_silence(), _prompt(), transcribe_command(), test_prompt_echo_on_silence_is_dropped_but_short_words_survive()

### Community 62 - "HoloDesk (brain v3)"
Cohesion: 0.50
Nodes (3): HoloDesk (brain v3), Rules, Save tokens

### Community 64 - "Handoff round 3: interact with any page element, not per-site selectors"
Cohesion: 0.20
Nodes (9): 1. Goal (the user's words, condensed), 1b. Long-term architecture (design for it now, build it in later rounds), 4. What I (Claude Opus, local) fixed this round. Review briefly, 5. Done means, 6. Your notes for the next round, Handoff round 3: interact with any page element, not per-site selectors, Most likely to need a fix after the live test, Round 4 hooks (+1 more)

### Community 66 - "test_browser_tools.py"
Cohesion: 0.12
Nodes (13): test_a_failed_open_is_an_error_and_never_a_second_chrome(), test_back_counts_as_done_when_the_page_changed_despite_a_timeout(), test_back_goes_back_and_says_when_it_cannot(), test_brain_starts_without_playwright_and_reports_it(), test_normal_browser_is_used_only_when_automation_is_off(), test_open_result_clicks_the_nth_video_and_reports_it(), test_open_result_says_when_there_are_too_few_or_none(), test_play_pause_toggles_and_reports_the_real_state() (+5 more)

### Community 67 - "Tasks"
Cohesion: 0.05
Nodes (10): Planner, _minutes(), Tasks, chromium(), _no_installed_apps(), own_bridge(), own_meter(), own_records() (+2 more)

### Community 68 - "browser.py"
Cohesion: 0.08
Nodes (55): browser_back(), browser_click_ref(), browser_close_tab(), browser_new_tab(), browser_open_result(), job(), browser_play_pause(), job() (+47 more)

### Community 69 - "gmail.py"
Cohesion: 0.26
Nodes (13): job(), job(), type_into(), click_send(), compose(), compose_open(), _fill(), fill_message() (+5 more)

### Community 70 - "test_outreach.py"
Cohesion: 0.14
Nodes (14): invite(), cards(), desk(), mine(), muse_says(), person(), pretend(), answer() (+6 more)

### Community 72 - "playwright_controller.py"
Cohesion: 0.14
Nodes (22): click_best(), close_tab(), fill_field(), _find_chrome_executable(), _first_visible(), _launch_automation_chrome(), list_tabs(), login_autofill() (+14 more)

### Community 73 - "ToolError"
Cohesion: 0.22
Nodes (18): _find_tool(), build(), delete_path(), find_files(), list_directory(), move_path(), _move_risk(), open_path() (+10 more)

### Community 74 - "LLMError"
Cohesion: 0.12
Nodes (17): FakeBackend, LLMError, LLMResponse, _Nobody, test_fallback_answers_when_primary_fails(), groq_down(), test_fallback_skips_primary_after_a_failure(), groq_down() (+9 more)

### Community 75 - "with_page"
Cohesion: 0.22
Nodes (6): browser_call(), open_in_automation_browser(), release(), with_page(), job(), _worker_loop()

### Community 76 - "CodeBridge"
Cohesion: 0.14
Nodes (3): plain_list(), CodeBridge, describe()

### Community 78 - "muse.py"
Cohesion: 0.18
Nodes (8): OverBudget, _ask(), _facts(), pick_people(), reword(), _rows(), check_note(), test_notes_keep_to_the_facts_and_a_shared_school_needs_proof()

### Community 79 - "ApplyError"
Cohesion: 0.18
Nodes (6): messages(), Outreach, ApplyError, test_muse_is_shown_no_secret_and_no_contact(), test_an_unclear_send_is_never_pressed_again(), dies()

### Community 80 - "call"
Cohesion: 0.17
Nodes (22): build(), call(), harness(), engine_for(), test_form_task_checks_the_page_and_the_honest_refusal(), test_like_task_passes_only_when_the_page_shows_it_and_one_question_was_asked(), test_stop_task_is_judged_on_the_reply_and_what_ran(), slow_open() (+14 more)

### Community 81 - "test_phone.py"
Cohesion: 0.14
Nodes (12): call_me(), FakeSTT, FakeTwilio, phone_for(), Resp, test_a_call_briefs_takes_an_instruction_and_ends_on_goodbye(), test_a_dangerous_step_waits_for_yes_on_the_call(), test_a_failed_dial_is_reported_not_raised() (+4 more)

### Community 82 - "alerts.py"
Cohesion: 0.27
Nodes (4): parse_agenda(), parse_mail(), job(), test_parsers()

### Community 83 - "os"
Cohesion: 0.09
Nodes (12): build_engine(), _lazy(), _make_screen_agent(), _make_task_agent(), mind(), _env(), main(), _acquire_lock() (+4 more)

### Community 84 - "gmail_page"
Cohesion: 0.38
Nodes (6): gmail_page(), sendable_page(), test_draft_reply_needs_gmail_and_an_open_email(), test_draft_reply_opens_reply_writes_and_does_not_send(), on_click(), test_send_reports_sent_only_when_gmail_confirms()

### Community 87 - "TelegramBridge"
Cohesion: 0.16
Nodes (5): _done(), is_decision(), TelegramBridge, TelegramSender, test_while_muse_has_the_tab_the_chat_takes_its_decision_and_nothing_else()

### Community 88 - "JobApply"
Cohesion: 0.07
Nodes (15): ask_text(), choices(), click_named(), close_tab(), _fit_for_telegram(), JobApply, facts_of(), fill_in() (+7 more)

### Community 89 - "Store"
Cohesion: 0.17
Nodes (5): page(), job_key(), Store, test_an_applied_job_stays_applied_and_comes_back_after_a_week(), test_a_shared_school_is_read_from_their_own_education()

### Community 90 - "shut"
Cohesion: 0.50
Nodes (3): shut(), test_the_panel_way_posts_the_jobs_in_the_chat_and_waits_for_your_yes(), test_your_yes_opens_telegram_web_and_asks_the_side_panel()

### Community 91 - "test_code_bridge.py"
Cohesion: 0.11
Nodes (15): CodexBridge, judge(), plain_command(), QuietCodex, question(), rig(), test_a_risky_command_waits_for_the_tap(), test_a_stranger_cannot_start_or_approve() (+7 more)

### Community 92 - "paid"
Cohesion: 0.23
Nodes (8): ask(), Http, paid(), test_a_refused_call_is_free_and_an_unanswered_one_is_not(), test_a_task_a_day_and_the_approved_dollar_stop_before_the_call(), test_cost_command_and_only_your_tap_lifts_the_day(), test_the_month_stops_even_on_an_approved_day(), test_warning_at_80_percent_and_the_stop_each_reach_the_phone_once()

### Community 96 - "test_routine.py"
Cohesion: 0.17
Nodes (11): is_wake(), git(), hand(), planner(), test_both_wake_phrases_work_the_way_they_are_heard(), test_daily_work_is_queued_once_a_day_and_steps_aside_for_you(), test_night_work_lands_on_its_own_branch_only_when_the_test_passes(), test_pointing_moves_pinching_clicks_once_and_other_hands_do_nothing() (+3 more)

### Community 97 - "FakeBrowser"
Cohesion: 0.16
Nodes (6): connected_controller(), FakeBrowser, test_controller_keeps_its_tab_unless_chrome_is_sure_the_user_moved(), test_controller_notices_a_killed_chrome_that_still_looks_connected(), test_controller_rebuilds_a_dead_connection_instead_of_failing(), test_controller_reports_an_error_when_chrome_cannot_come_back()

### Community 98 - "GroqClient"
Cohesion: 0.18
Nodes (4): generate_briefing(), _insert_demo_data(), on_startup(), GroqClient

### Community 99 - "HoloDesk guide"
Cohesion: 0.12
Nodes (15): AI cost limits, Gestures (desktop app, needs the camera), HoloDesk guide, HoloDesk or ElevateU's Auto Apply?, How Muse decides, Job cards, Start and stop, Telegram (+7 more)

### Community 100 - "test_tasks.py"
Cohesion: 0.14
Nodes (9): Stopped, Transient, Yielded, rig(), test_a_killed_process_carries_on_after_its_last_finished_step(), test_a_passing_fault_is_retried_three_times_then_parked_with_the_reason(), flaky(), go() (+1 more)

### Community 103 - "engine.py"
Cohesion: 0.09
Nodes (16): ChatResult, _env(), _env_bool(), _env_ids(), _env_int(), load_config(), _is_stop(), _json() (+8 more)

### Community 104 - "_gmail_draft"
Cohesion: 0.24
Nodes (10): _gmail_draft(), job(), job(), click(), is_visible(), _locator(), press_key(), read_text() (+2 more)

### Community 105 - "PromptWatch"
Cohesion: 0.16
Nodes (4): PromptWatch, read_prompt(), Terminal, test_an_old_question_further_up_is_not_answered()

### Community 106 - "test_instant.py"
Cohesion: 0.19
Nodes (11): control(), match(), _plain(), instant_engine(), test_a_failed_instant_command_goes_to_the_model(), test_an_app_named_first_opens_while_you_still_talk_and_only_once(), test_instant_runs_without_the_model_and_is_logged(), test_kill_switch_covers_instant_commands() (+3 more)

### Community 107 - "Quiet"
Cohesion: 0.14
Nodes (6): Quiet, QuietClaude, used_percent(), walk(), test_night_stops_before_the_limit_and_never_commits_a_key(), test_nobody_is_asked_at_night()

### Community 108 - "Run"
Cohesion: 0.18
Nodes (4): Blocked, Run, test_a_long_run_says_so_now_and_then_and_repeated_crashes_park_it(), long()

### Community 109 - "test_job_apply.py"
Cohesion: 0.12
Nodes (15): filled_form(), form_frame(), open_form(), look(), check(), press(), scan(), submit() (+7 more)

### Community 110 - "speak"
Cohesion: 0.40
Nodes (4): analyze_screen(), _run(), speak(), record_tts_finished()

### Community 111 - "CloudSTT"
Cohesion: 0.34
Nodes (9): CloudSTT, FakeHTTP, Resp, test_failures_return_empty_so_the_caller_falls_back(), test_forced_language_is_sent_and_not_retried(), test_nepali_mistaken_for_hindi_is_retried_as_nepali(), test_noise_is_not_turned_into_words(), test_personal_names_from_env_reach_the_bias_prompt() (+1 more)

### Community 112 - "Risk"
Cohesion: 0.12
Nodes (11): Risk, build(), Tool, ToolRegistry, checked_engine(), test_a_named_button_is_clicked_only_when_there_is_exactly_one_and_risky_ones_still_ask(), test_a_picture_only_after_a_cheaper_look_or_when_you_ask_for_it(), _images() (+3 more)

### Community 114 - "_join_spelled"
Cohesion: 0.18
Nodes (8): _join_spelled(), 1. Is the approach right?, 2. Earlier fixes by Claude Opus (from commit messages and diffs only), 3. Top 3 risks, Design: how HoloDesk sees and acts on any UI (round 3), 4. Every problem found live, its root cause, the fix (non-email), test_short_spelled_runs_stay_upper_case(), test_spelled_names_are_joined()

### Community 115 - "HoloDesk: low latency, low cost"
Cohesion: 0.20
Nodes (9): HoloDesk: low latency, low cost, Measured on the laptop, Not proven yet, Old tabs, Proof you asked for, Result, To go live, What changed (+1 more)

### Community 116 - "Monitors"
Cohesion: 0.31
Nodes (4): Monitors, test_heat_is_reported_once_after_three_hot_checks(), test_battery_alert_fires_once_then_rearms(), test_disk_and_sustained_ram_alerts()

### Community 121 - "Listener"
Cohesion: 0.25
Nodes (3): Listener, listen(), test_a_known_command_ends_at_once_a_sentence_soon_and_unfinished_words_wait()

### Community 125 - "monitors.py"
Cohesion: 0.29
Nodes (3): hot(), _read_heat(), read_sensors()

### Community 126 - "serve"
Cohesion: 0.39
Nodes (5): serve(), do_GET(), do_POST(), _ok(), _send()

### Community 132 - "decide"
Cohesion: 0.33
Nodes (6): decide(), judged(), make_agent(), test_a_hunt_filters_ranks_and_shows_cards_once(), test_muse_can_drop_a_job_but_never_bring_one_back(), test_the_layout_you_pick_is_used_for_the_next_cards()

### Community 134 - "hunted"
Cohesion: 0.40
Nodes (3): hunted(), body(), mine()

## Knowledge Gaps
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TaskAgent` connect `TaskAgent` to `.complete`, `OpenAIClient`, `GroqClient`, `browser.py`, `main.py`, `.open_web_in_browser`, `time`, `os`, `._schedule_power_action`, `._resolve_app_name`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 67 inferred relationships involving `ToolContext` (e.g. with `_find_tool()` and `ReplyEngine`) actually correct?**
  _`ToolContext` has 67 INFERRED edges - model-reasoned connections that need verification._
- **Should `desktop.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10253699788583509 - nodes in this community are weakly interconnected._
- **Why does `ToolContext` connect `ToolContext` to `desktop.py`, `._handle_call`, `ui.py`, `_Task`, `computer.py`, `time`, `live_tasks.py`, `system.py`, `wait_for_page`, `test_page_map.py`, `reminders.py`, `test_integration.py`, `test_low_latency.py`, `ReplyEngine`, `test_browser_tools.py`, `browser.py`, `ToolError`, `call`, `test_phone.py`, `os`, `TelegramBridge`, `engine.py`, `Risk`, `._instant`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `ToolError` (e.g. with `ReplyEngine` and `_move_risk()`) actually correct?**
  _`ToolError` has 19 INFERRED edges - model-reasoned connections that need verification._
- **Should `say` be split into smaller, more focused modules?**
  _Cohesion score 0.11363636363636363 - nodes in this community are weakly interconnected._
- **Why does `ReplyEngine` connect `ReplyEngine` to `._handle_call`, `say`, `MemoryStore`, `policy.py`, `engine.py`, `ToolError`, `_Task`, `LLMError`, `VoiceAssistantThread`, `muse.py`, `Risk`, `_join_spelled`, `os`, `computer.py`, `Policy`, `._instant`, `ToolContext`, `test_integration.py`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._