# Graph Report - holodesk-next  (2026-12-21)

## Corpus Check
- 131 files · ~136,582 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .example 1, .jsonl 1)

## Summary
- 2449 nodes · 6326 edges · 144 communities (91 shown, 53 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 581 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0b2fe2e8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- desktop.py
- say
- TaskAgent
- computer.py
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
- Planner
- HoloDesk Project State
- GestureDetector
- computer_task
- json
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
- bench_remote.py
- test_integration.py
- test_low_latency.py
- ReplyEngine
- CloudSTT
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
- engine.py
- with_page
- CodeBridge
- TwilioPhone
- people.py
- ApplyError
- call
- test_phone.py
- fixture
- daemon.py
- build_engine
- _LazyPlaywright
- live_tasks.md
- TelegramBridge
- JobApply
- Store
- shut
- repos
- paid
- is_yes
- _frozen_tabs
- test_routine.py
- FakeBrowser
- code_bridge.py
- HoloDesk guide
- test_tasks.py
- JobAgent
- Night
- run_evals.py
- memory_agent.py
- HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)
- test_instant.py
- used_percent
- Run
- OpenAIClient
- speak
- Handoff: stitch Playwright browser tools into brain v3
- Risk
- _join_spelled
- HoloDesk: low latency, low cost
- _Screen
- FakeDisplay
- FakeKeyboard
- CameraThread
- Third-party notices
- prepare.py
- serve
- _Task
- CallSchedule
- .__init__
- test_jobs.py
- .__init__
- tab
- shift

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
- `3. Your task: think first, then build ONE general loop` --references--> `computer_task()`  [INFERRED]
  docs/HANDOFF_ROUND4.md → brain/tools/computer.py

## Import Cycles
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/__init__.py`
- 4-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`

## Communities (144 total, 53 thin omitted)

### Community 0 - "desktop.py"
Cohesion: 0.09
Nodes (40): build(), clipboard(), close_app(), _find_window(), _focus(), focus_window(), _foreground_title(), _from_task_agent() (+32 more)

### Community 1 - "say"
Cohesion: 0.10
Nodes (56): Reply, Tool, call(), make_engine(), test_send_shows_the_draft_and_waits_for_yes(), checked_engine(), _shell(), test_a_confirmed_action_that_failed_can_be_retried_once_without_asking_again() (+48 more)

### Community 3 - "computer.py"
Cohesion: 0.18
Nodes (5): build(), _keys(), _png(), _result(), run_action()

### Community 4 - ".ensure_page"
Cohesion: 0.15
Nodes (5): _debug_port(), PlaywrightController, _tab_visibility(), _visible_page(), open_tabs()

### Community 5 - "MemoryStore"
Cohesion: 0.05
Nodes (24): MemoryStore, _norm(), _overlap(), redact(), redact_obj(), tokenize(), resets_at(), PromptWatch (+16 more)

### Community 6 - "policy.py"
Cohesion: 0.19
Nodes (11): classify_shell(), Decision, _is_read_only(), Risk, test_git_branch_deletes_are_not_read_only(), test_anything_that_could_change_something_still_asks(), test_catastrophic_commands_are_blocked(), test_changing_commands_need_confirmation() (+3 more)

### Community 8 - "🧠 HoloDesk"
Cohesion: 0.08
Nodes (24): Adding a tool, Architecture, First run, HoloDesk Brain v3, Nepali, Not verified yet, Phone setup (5 minutes), Running 24/7 (+16 more)

### Community 9 - "ui.py"
Cohesion: 0.05
Nodes (45): _automation_on(), _click_ref_risk(), _click_risk(), _known(), _ref_summary(), _type_ref_risk(), _where(), changed() (+37 more)

### Community 12 - "VoiceAssistantThread"
Cohesion: 0.10
Nodes (5): VoiceAssistantThread, hear(), known(), read_tts_state(), 6. Current architecture (files to know)

### Community 14 - "main.py"
Cohesion: 0.09
Nodes (3): ask_ai(), setup_transparent_window(), stop_ai_speech()

### Community 15 - "Planner"
Cohesion: 0.19
Nodes (3): late(), Planner, test_a_slow_muse_loses_the_tab_after_five_minutes()

### Community 16 - "HoloDesk Project State"
Cohesion: 0.12
Nodes (16): API Keys Required, Architecture Decisions Made (Permanent Cuts), Current Status: Step 7 COMPLETE, Dependencies (requirement.txt), File Structure (Current), For New Chat Session, Gestures, Gestures + Voice Commands (Full List) (+8 more)

### Community 18 - "computer_task"
Cohesion: 0.16
Nodes (9): computer_task(), _Block, _Client, _Mouse, test_failed_action_skips_the_rest_of_the_batch(), test_pauses_before_irreversible_steps(), test_screenshot_click_then_report(), _use() (+1 more)

### Community 19 - "json"
Cohesion: 0.07
Nodes (9): generate_briefing(), _insert_demo_data(), on_startup(), _save(), pay(), desk(), now(), Stopped (+1 more)

### Community 20 - "GroqClient"
Cohesion: 0.16
Nodes (3): ChatAgent, ChatResult, GroqClient

### Community 21 - "re"
Cohesion: 0.06
Nodes (32): _parse_facts(), is_live(), best_proof(), build(), check_letter(), content(), entries(), _hits() (+24 more)

### Community 22 - "live_tasks.py"
Cohesion: 0.12
Nodes (25): check_attached(), check_downloads(), check_form(), check_liked(), check_note(), check_result_opened(), check_sent(), check_stopped() (+17 more)

### Community 23 - "job_apply.py"
Cohesion: 0.08
Nodes (26): ask_text(), choose(), fact_fits(), fit(), kind(), norm(), plain(), questions() (+18 more)

### Community 24 - "ToolContext"
Cohesion: 0.16
Nodes (23): build_default_registry(), _bs(), build(), forget_memory(), get_datetime(), _need_memory(), notify_phone(), recall_memory() (+15 more)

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
Cohesion: 0.17
Nodes (24): click(), _is_window_ref(), type_(), ref_of(), test_a_click_that_opens_a_tab_makes_it_the_current_tab(), test_click_returns_what_changed_and_the_fresh_view(), test_comment_button_only_opens_the_box_until_something_is_typed(), test_compose_resolves_a_contact_by_name_and_reads_the_draft_back() (+16 more)

### Community 49 - "reminders.py"
Cohesion: 0.11
Nodes (12): build(), due(), load(), remind_me(), reminders(), remove(), _save(), Alerts (+4 more)

### Community 53 - "Meter"
Cohesion: 0.15
Nodes (6): _k(), Meter, most_tokens(), _tokens(), _usd(), test_the_limits_are_in_the_code_and_env_can_only_lower_them()

### Community 54 - "Policy"
Cohesion: 0.23
Nodes (5): PendingAction, Policy, test_audit_never_raises(), test_decisions(), test_pending_expires()

### Community 55 - "FakePage"
Cohesion: 0.16
Nodes (3): FakePage, test_open_result_falls_back_to_generic_results_on_other_sites(), test_play_pause_falls_back_when_the_key_does_nothing_and_off_youtube()

### Community 56 - "test_bridge.py"
Cohesion: 0.07
Nodes (22): arrived(), ask(), Bridge, think(), write(), by_hand(), decision(), _dropped() (+14 more)

### Community 57 - "bench_remote.py"
Cohesion: 0.18
Nodes (5): claude_code_task(), main(), check_open(), close_calculator(), title_in_front()

### Community 58 - "test_integration.py"
Cohesion: 0.12
Nodes (12): BrainConfig, OpenAICompatibleBackend, resolve_models(), _completion(), FakeHTTP, Resp, test_backend_parses_tool_calls_including_double_encoded_arguments(), test_backend_raises_on_client_error() (+4 more)

### Community 59 - "test_low_latency.py"
Cohesion: 0.05
Nodes (46): Monitors, last(), Listener, question(), rig(), test_a_risky_command_waits_for_the_tap(), test_a_stranger_cannot_start_or_approve(), test_codex_resumes_its_own_session_not_claudes() (+38 more)

### Community 61 - "CloudSTT"
Cohesion: 0.08
Nodes (24): CloudSTT, _drop_prompt_echo(), _env(), _looks_like_silence(), _prompt(), transcribe_command(), clean_for_speech(), _env() (+16 more)

### Community 62 - "HoloDesk (brain v3)"
Cohesion: 0.50
Nodes (3): HoloDesk (brain v3), Rules, Save tokens

### Community 64 - "Handoff round 3: interact with any page element, not per-site selectors"
Cohesion: 0.20
Nodes (9): 1. Goal (the user's words, condensed), 1b. Long-term architecture (design for it now, build it in later rounds), 4. What I (Claude Opus, local) fixed this round. Review briefly, 5. Done means, 6. Your notes for the next round, Handoff round 3: interact with any page element, not per-site selectors, Most likely to need a fix after the live test, Round 4 hooks (+1 more)

### Community 66 - "test_browser_tools.py"
Cohesion: 0.11
Nodes (19): gmail_page(), sendable_page(), test_a_failed_open_is_an_error_and_never_a_second_chrome(), test_back_counts_as_done_when_the_page_changed_despite_a_timeout(), test_back_goes_back_and_says_when_it_cannot(), test_brain_starts_without_playwright_and_reports_it(), test_draft_reply_needs_gmail_and_an_open_email(), test_draft_reply_opens_reply_writes_and_does_not_send() (+11 more)

### Community 68 - "browser.py"
Cohesion: 0.08
Nodes (54): browser_back(), browser_click_ref(), browser_close_tab(), browser_new_tab(), browser_open_result(), job(), browser_play_pause(), job() (+46 more)

### Community 69 - "gmail.py"
Cohesion: 0.14
Nodes (24): job(), job(), _gmail_draft(), job(), click(), is_visible(), _locator(), press_key() (+16 more)

### Community 70 - "test_outreach.py"
Cohesion: 0.12
Nodes (13): invite(), cards(), desk(), mine(), muse_says(), person(), pretend(), test_a_shared_school_is_read_from_their_own_education() (+5 more)

### Community 72 - "playwright_controller.py"
Cohesion: 0.14
Nodes (22): click_best(), close_tab(), _debug_port_open(), fill_field(), _find_chrome_executable(), _first_visible(), _launch_automation_chrome(), list_tabs() (+14 more)

### Community 73 - "ToolError"
Cohesion: 0.15
Nodes (23): _find_tool(), build(), delete_path(), find_files(), list_directory(), move_path(), _move_risk(), open_path() (+15 more)

### Community 74 - "engine.py"
Cohesion: 0.07
Nodes (28): detect_language(), _is_stop(), FakeBackend, FallbackBackend, LLMBackend, LLMError, LLMResponse, make_backend() (+20 more)

### Community 75 - "with_page"
Cohesion: 0.20
Nodes (7): browser_call(), open_in_automation_browser(), release(), with_page(), job(), _worker_loop(), read_google()

### Community 76 - "CodeBridge"
Cohesion: 0.15
Nodes (5): CodeBridge, CodexBridge, plain_command(), QuietCodex, test_plain_command_unwraps_only_a_bare_wrapper()

### Community 77 - "TwilioPhone"
Cohesion: 0.14
Nodes (3): _env(), TwilioPhone, test_from_env_needs_every_setting()

### Community 78 - "people.py"
Cohesion: 0.08
Nodes (21): OverBudget, _ask(), _facts(), judge(), pick_people(), reword(), _rows(), check_note() (+13 more)

### Community 80 - "call"
Cohesion: 0.21
Nodes (18): say(), harness(), test_a_task_that_hangs_is_stopped_and_failed(), hang(), test_form_task_checks_the_page_and_the_honest_refusal(), test_like_task_passes_only_when_the_page_shows_it_and_one_question_was_asked(), test_an_edit_makes_the_old_yes_worthless(), act() (+10 more)

### Community 81 - "test_phone.py"
Cohesion: 0.14
Nodes (12): call_me(), FakeSTT, FakeTwilio, phone_for(), Resp, test_a_call_briefs_takes_an_instruction_and_ends_on_goodbye(), test_a_dangerous_step_waits_for_yes_on_the_call(), test_a_failed_dial_is_reported_not_raised() (+4 more)

### Community 82 - "fixture"
Cohesion: 0.14
Nodes (6): chromium(), _no_installed_apps(), own_bridge(), own_meter(), own_records(), tab()

### Community 83 - "daemon.py"
Cohesion: 0.12
Nodes (6): _acquire_lock(), main(), NoToken, _setup_logging(), main(), test_the_bot_token_never_reaches_the_log()

### Community 84 - "build_engine"
Cohesion: 0.22
Nodes (5): build_engine(), _lazy(), _make_screen_agent(), _make_task_agent(), main()

### Community 87 - "TelegramBridge"
Cohesion: 0.15
Nodes (5): meter(), _done(), is_decision(), TelegramBridge, TelegramSender

### Community 88 - "JobApply"
Cohesion: 0.07
Nodes (20): messages(), ApplyError, close_tab(), form_frame(), JobApply, fill_in(), open_form(), start() (+12 more)

### Community 89 - "Store"
Cohesion: 0.13
Nodes (9): Answers, page(), mind(), job_key(), Store, field(), test_an_applied_job_stays_applied_and_comes_back_after_a_week(), test_answers_come_from_you_or_a_named_fact_and_never_from_a_guess() (+1 more)

### Community 90 - "shut"
Cohesion: 0.40
Nodes (4): shut(), test_the_panel_way_posts_the_jobs_in_the_chat_and_waits_for_your_yes(), test_while_muse_has_the_tab_the_chat_takes_its_decision_and_nothing_else(), test_your_yes_opens_telegram_web_and_asks_the_side_panel()

### Community 91 - "repos"
Cohesion: 0.19
Nodes (4): judge(), repos(), test_judge(), shell()

### Community 92 - "paid"
Cohesion: 0.21
Nodes (8): price(), ask(), Http, paid(), test_a_refused_call_is_free_and_an_unanswered_one_is_not(), test_a_task_a_day_and_the_approved_dollar_stop_before_the_call(), test_cost_command_and_only_your_tap_lifts_the_day(), test_the_month_stops_even_on_an_approved_day()

### Community 94 - "is_yes"
Cohesion: 0.31
Nodes (7): _answers_pending_confirmation(), is_no(), is_plain_no(), is_yes(), _norm_reply(), test_spoken_confirmations_from_the_live_test(), test_yes_no_in_both_languages()

### Community 95 - "_frozen_tabs"
Cohesion: 0.33
Nodes (3): _frozen_tabs(), test_a_leftover_search_tab_is_closed_and_a_frozen_tab_of_yours_is_only_named(), connect()

### Community 96 - "test_routine.py"
Cohesion: 0.12
Nodes (12): git(), hand(), planner(), test_both_wake_phrases_work_the_way_they_are_heard(), test_daily_work_is_queued_once_a_day_and_steps_aside_for_you(), test_night_work_lands_on_its_own_branch_only_when_the_test_passes(), test_pointing_moves_pinching_clicks_once_and_other_hands_do_nothing(), test_three_days_make_a_habit_and_it_only_opens_programs_while_you_are_away() (+4 more)

### Community 97 - "FakeBrowser"
Cohesion: 0.16
Nodes (6): connected_controller(), FakeBrowser, test_controller_keeps_its_tab_unless_chrome_is_sure_the_user_moved(), test_controller_notices_a_killed_chrome_that_still_looks_connected(), test_controller_rebuilds_a_dead_connection_instead_of_failing(), test_controller_reports_an_error_when_chrome_cannot_come_back()

### Community 98 - "code_bridge.py"
Cohesion: 0.31
Nodes (4): plain_list(), shell_effects(), describe(), effects()

### Community 99 - "HoloDesk guide"
Cohesion: 0.12
Nodes (15): AI cost limits, Gestures (desktop app, needs the camera), HoloDesk guide, HoloDesk or ElevateU's Auto Apply?, How Muse decides, Job cards, Start and stop, Telegram (+7 more)

### Community 100 - "test_tasks.py"
Cohesion: 0.20
Nodes (6): rig(), test_a_killed_process_carries_on_after_its_last_finished_step(), test_a_passing_fault_is_retried_three_times_then_parked_with_the_reason(), flaky(), go(), test_what_cannot_be_undone_runs_once_and_an_unclear_one_is_never_repeated()

### Community 101 - "JobAgent"
Cohesion: 0.15
Nodes (4): JobAgent, slim(), facts_of(), load()

### Community 102 - "Night"
Cohesion: 0.14
Nodes (5): Night, Quiet, QuietClaude, sh(), test_nobody_is_asked_at_night()

### Community 103 - "run_evals.py"
Cohesion: 0.23
Nodes (8): _env(), _env_bool(), _env_ids(), _env_int(), load_config(), main(), run_case(), stub_registry()

### Community 105 - "HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)"
Cohesion: 0.25
Nodes (7): 10. Rounds 4 and 5 (cloud, 2026-11-14 and 15), 1. The user, the goal, the machine, 3. Evals and measurements (all real), 7. Verified vs not verified, 8. Open problems, 9. Process lessons for whoever continues, HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)

### Community 106 - "test_instant.py"
Cohesion: 0.20
Nodes (11): control(), match(), _plain(), instant_engine(), test_a_failed_instant_command_goes_to_the_model(), test_a_named_button_is_clicked_only_when_there_is_exactly_one_and_risky_ones_still_ask(), test_an_app_named_first_opens_while_you_still_talk_and_only_once(), test_instant_runs_without_the_model_and_is_logged() (+3 more)

### Community 107 - "used_percent"
Cohesion: 0.40
Nodes (3): used_percent(), walk(), test_night_stops_before_the_limit_and_never_commits_a_key()

### Community 108 - "Run"
Cohesion: 0.20
Nodes (4): Blocked, Run, test_a_long_run_says_so_now_and_then_and_repeated_crashes_park_it(), long()

### Community 110 - "speak"
Cohesion: 0.18
Nodes (9): analyze_screen(), _run(), speak(), record_tts_finished(), 1. What the user wants (their words, condensed), 2. What happened with email alone (a two-day saga, still not good), 3. Your task: think first, then build ONE general loop, 4. Rules (+1 more)

### Community 111 - "Handoff: stitch Playwright browser tools into brain v3"
Cohesion: 0.33
Nodes (5): 1. Where things stand (verified 2026-11-12/13 on the user's Windows laptop), 2. Known problems (not your task unless listed in section 3), 4. Done means, 5. How the user will test on Windows, Handoff: stitch Playwright browser tools into brain v3

### Community 112 - "Risk"
Cohesion: 0.14
Nodes (3): ToolRegistry, _images(), test_the_engine_shows_the_model_only_the_newest_picture()

### Community 114 - "_join_spelled"
Cohesion: 0.18
Nodes (8): _join_spelled(), 1. Is the approach right?, 2. Earlier fixes by Claude Opus (from commit messages and diffs only), 3. Top 3 risks, Design: how HoloDesk sees and acts on any UI (round 3), 4. Every problem found live, its root cause, the fix (non-email), test_short_spelled_runs_stay_upper_case(), test_spelled_names_are_joined()

### Community 115 - "HoloDesk: low latency, low cost"
Cohesion: 0.20
Nodes (9): HoloDesk: low latency, low cost, Measured on the laptop, Not proven yet, Old tabs, Proof you asked for, Result, To go live, What changed (+1 more)

### Community 125 - "prepare.py"
Cohesion: 0.19
Nodes (8): _chrome(), _coders(), hot(), _read_heat(), warm(), _windows(), is_enabled(), read_sensors()

### Community 126 - "serve"
Cohesion: 0.39
Nodes (5): serve(), do_GET(), do_POST(), _ok(), _send()

### Community 129 - "_Task"
Cohesion: 0.16
Nodes (3): _json(), _signature(), _Task

### Community 132 - "test_jobs.py"
Cohesion: 0.09
Nodes (16): read_reply(), hard_no(), decide(), judged(), make_agent(), mine(), test_a_hunt_filters_ranks_and_shows_cards_once(), test_good_jobs_get_through() (+8 more)

## Knowledge Gaps
- **53 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TaskAgent` connect `TaskAgent` to `.draft_email`, `browser.py`, `OpenAIClient`, `main.py`, `.open_web_in_browser`, `GroqClient`, `build_engine`, `._schedule_power_action`, `vision_thread.py`, `._resolve_app_name`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 67 inferred relationships involving `ToolContext` (e.g. with `_find_tool()` and `ReplyEngine`) actually correct?**
  _`ToolContext` has 67 INFERRED edges - model-reasoned connections that need verification._
- **Should `desktop.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08748114630467571 - nodes in this community are weakly interconnected._
- **Why does `ToolContext` connect `ToolContext` to `desktop.py`, `_Task`, `computer.py`, `ui.py`, `computer_task`, `json`, `live_tasks.py`, `system.py`, `test_page_map.py`, `reminders.py`, `test_integration.py`, `test_low_latency.py`, `ReplyEngine`, `test_browser_tools.py`, `browser.py`, `ToolError`, `engine.py`, `call`, `test_phone.py`, `daemon.py`, `TelegramBridge`, `Risk`, `._instant`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `ToolError` (e.g. with `ReplyEngine` and `_move_risk()`) actually correct?**
  _`ToolError` has 19 INFERRED edges - model-reasoned connections that need verification._
- **Should `say` be split into smaller, more focused modules?**
  _Cohesion score 0.10218579234972677 - nodes in this community are weakly interconnected._
- **Why does `ReplyEngine` connect `ReplyEngine` to `_Task`, `say`, `MemoryStore`, `policy.py`, `run_evals.py`, `ui.py`, `engine.py`, `_Task`, `ToolError`, `VoiceAssistantThread`, `people.py`, `Risk`, `_join_spelled`, `build_engine`, `Policy`, `._instant`, `ToolContext`, `test_integration.py`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._