# Graph Report - holodesk-main  (2026-12-19)

## Corpus Check
- 118 files · ~117,097 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .example 1, .jsonl 1)

## Summary
- 2109 nodes · 5330 edges · 115 communities (75 shown, 40 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 512 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `16f5595b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- desktop.py
- say
- TaskAgent
- test_speech.py
- .ensure_page
- MemoryStore
- test_browser_tools.py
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
- test_jobs.py
- reminders.py
- FakePage
- daemon.py
- FakeBrowser
- logging
- os
- test_integration.py
- serve
- Alerts
- ui.py
- HoloDesk (brain v3)
- Handoff round 3: interact with any page element, not per-site selectors
- browser.py
- _run
- Tasks
- build
- gmail.py
- _visible_page
- FakeElement
- playwright_controller.py
- ToolError
- helpers.py
- with_page
- CodeBridge
- login_autofill
- sys
- LLMError
- test_ui_loop.py
- FakeKeyboard
- parse_agenda
- test_phone.py
- typing
- _LazyPlaywright
- live_tasks.md
- TelegramSender
- JobApply
- Store
- Meter
- gmail_page
- CameraThread
- tab
- test_routine.py
- test_a_leftover_search_tab_is_closed_and_a_frozen_tab_of_yours_is_only_named
- shift
- record
- Planner
- HoloDesk guide
- test_tasks.py
- JobAgent
- Night
- Transient
- Quiet
- test_instant.py
- test_job_apply.py
- speak
- gmail_compose
- ToolRegistry
- HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)
- threading
- CodexBridge
- Third-party notices

## God Nodes (most connected - your core abstractions)
1. `ToolContext` - 99 edges
2. `ToolError` - 97 edges
3. `say()` - 84 edges
4. `make_engine()` - 80 edges
5. `call()` - 79 edges
6. `Risk` - 67 edges
7. `Reply` - 57 edges
8. `TaskAgent` - 55 edges
9. `ReplyEngine` - 54 edges
10. `Tool` - 46 edges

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

## Communities (115 total, 40 thin omitted)

### Community 0 - "desktop.py"
Cohesion: 0.10
Nodes (35): build(), clipboard(), close_app(), _find_window(), _focus(), focus_window(), _foreground_title(), _from_task_agent() (+27 more)

### Community 1 - "say"
Cohesion: 0.11
Nodes (59): detect_language(), Reply, Tool, call(), make_engine(), say(), test_send_shows_the_draft_and_waits_for_yes(), checked_engine() (+51 more)

### Community 3 - "test_speech.py"
Cohesion: 0.09
Nodes (24): CloudSTT, _drop_prompt_echo(), _env(), _looks_like_silence(), _prompt(), transcribe_command(), clean_for_speech(), _env() (+16 more)

### Community 4 - ".ensure_page"
Cohesion: 0.13
Nodes (7): _automation_on(), _debug_port(), _debug_port_open(), _frozen_tabs(), is_enabled(), PlaywrightController, read_google()

### Community 5 - "MemoryStore"
Cohesion: 0.11
Nodes (16): MemoryStore, _norm(), _overlap(), redact(), redact_obj(), tokenize(), note(), test_audit_keeps_structure_and_redacts_values() (+8 more)

### Community 6 - "test_browser_tools.py"
Cohesion: 0.13
Nodes (13): test_a_failed_open_is_an_error_and_never_a_second_chrome(), test_back_counts_as_done_when_the_page_changed_despite_a_timeout(), test_back_goes_back_and_says_when_it_cannot(), test_brain_starts_without_playwright_and_reports_it(), test_normal_browser_is_used_only_when_automation_is_off(), test_open_result_clicks_the_nth_video_and_reports_it(), test_open_result_says_when_there_are_too_few_or_none(), test_play_pause_toggles_and_reports_the_real_state() (+5 more)

### Community 8 - "🧠 HoloDesk"
Cohesion: 0.08
Nodes (23): Adding a tool, Architecture, First run, HoloDesk Brain v3, Nepali, Phone setup (5 minutes), Running 24/7, What changed (+15 more)

### Community 9 - "test_remote.py"
Cohesion: 0.09
Nodes (31): plain_command(), Monitors, question(), test_a_risky_command_waits_for_the_tap(), test_a_stranger_cannot_start_or_approve(), test_codex_resumes_its_own_session_not_claudes(), test_plain_command_unwraps_only_a_bare_wrapper(), test_stop_ends_it_and_resume_continues_the_same_session() (+23 more)

### Community 10 - "ReplyEngine"
Cohesion: 0.06
Nodes (13): _join_spelled(), _json(), ReplyEngine, _signature(), _t(), _Task, 1. Is the approach right?, 2. Earlier fixes by Claude Opus (from commit messages and diffs only) (+5 more)

### Community 14 - "main.py"
Cohesion: 0.08
Nodes (3): ask_ai(), setup_transparent_window(), stop_ai_speech()

### Community 16 - "HoloDesk Project State"
Cohesion: 0.12
Nodes (16): API Keys Required, Architecture Decisions Made (Permanent Cuts), Current Status: Step 7 COMPLETE, Dependencies (requirement.txt), File Structure (Current), For New Chat Session, Gestures, Gestures + Voice Commands (Full List) (+8 more)

### Community 18 - "computer.py"
Cohesion: 0.07
Nodes (20): build(), computer_task(), _keys(), _png(), _result(), run_action(), _Screen, 1. What the user wants (their words, condensed) (+12 more)

### Community 19 - "time"
Cohesion: 0.10
Nodes (9): meter(), load_config(), _is_stop(), _parse_facts(), start_apps(), main(), run_case(), stub_registry() (+1 more)

### Community 20 - "GroqClient"
Cohesion: 0.16
Nodes (3): ChatAgent, ChatResult, GroqClient

### Community 21 - "re"
Cohesion: 0.08
Nodes (25): best_proof(), build(), check_letter(), content(), entries(), _hits(), KitError, letter() (+17 more)

### Community 22 - "live_tasks.py"
Cohesion: 0.11
Nodes (25): check_attached(), check_downloads(), check_form(), check_liked(), check_note(), check_result_opened(), check_sent(), check_stopped() (+17 more)

### Community 23 - "job_apply.py"
Cohesion: 0.12
Nodes (11): Answers, ask_text(), choose(), fact_fits(), fit(), kind(), norm(), plain() (+3 more)

### Community 24 - "ToolContext"
Cohesion: 0.15
Nodes (23): build_default_registry(), _bs(), build(), call_me(), forget_memory(), get_datetime(), _need_memory(), notify_phone() (+15 more)

### Community 25 - "12. Production Checklist — Every Step"
Cohesion: 0.18
Nodes (11): 12. Production Checklist — Every Step, Phase 0: Foundation, Phase 1: Data Layer, Phase 2: Face ID, Phase 3: Screen Vision, Phase 4: Calendar, Phase 5: Morning Briefing, Phase 6: Chatbot Panel (+3 more)

### Community 26 - "Holodesk v2 full architecture.md"
Cohesion: 0.22
Nodes (8): 10. Improvement Tracking — How HoloDesk Gets Better, 13. Folder Structure, 16. Tech Stack Reference, 2. Why This Is Different, Ambient Multi-Agent Desktop Co-pilot, HoloDesk v2 — Full Production Architecture, TABLE OF CONTENTS, The One-Line Pitch

### Community 27 - "Risk"
Cohesion: 0.05
Nodes (52): _answers_pending_confirmation(), classify_shell(), Decision, is_no(), is_plain_no(), _is_read_only(), is_yes(), _norm_reply() (+44 more)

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

### Community 45 - "test_jobs.py"
Cohesion: 0.08
Nodes (16): is_live(), read_reply(), pay(), hard_no(), field(), make_agent(), mine(), test_a_hunt_filters_ranks_and_shows_cards_once() (+8 more)

### Community 49 - "reminders.py"
Cohesion: 0.16
Nodes (10): build(), due(), load(), remind_me(), reminders(), remove(), _save(), rig() (+2 more)

### Community 53 - "FakePage"
Cohesion: 0.17
Nodes (3): FakePage, test_open_result_falls_back_to_generic_results_on_other_sites(), test_play_pause_falls_back_when_the_key_does_nothing_and_off_youtube()

### Community 54 - "daemon.py"
Cohesion: 0.12
Nodes (6): _acquire_lock(), main(), NoToken, _setup_logging(), main(), test_the_bot_token_never_reaches_the_log()

### Community 55 - "FakeBrowser"
Cohesion: 0.16
Nodes (6): connected_controller(), FakeBrowser, test_controller_keeps_its_tab_unless_chrome_is_sure_the_user_moved(), test_controller_notices_a_killed_chrome_that_still_looks_connected(), test_controller_rebuilds_a_dead_connection_instead_of_failing(), test_controller_reports_an_error_when_chrome_cannot_come_back()

### Community 57 - "os"
Cohesion: 0.09
Nodes (14): build_engine(), _lazy(), _make_screen_agent(), _make_task_agent(), _env(), _env_bool(), _env_ids(), _env_int() (+6 more)

### Community 58 - "test_integration.py"
Cohesion: 0.12
Nodes (13): BrainConfig, OpenAICompatibleBackend, resolve_models(), _completion(), FakeHTTP, Resp, test_backend_parses_tool_calls_including_double_encoded_arguments(), test_backend_raises_on_client_error() (+5 more)

### Community 59 - "serve"
Cohesion: 0.25
Nodes (6): serve(), do_GET(), do_POST(), _ok(), _send(), test_the_cards_page_only_obeys_its_own_buttons()

### Community 61 - "ui.py"
Cohesion: 0.05
Nodes (66): _click_ref_risk(), _click_risk(), _known(), _ref_summary(), _type_ref_risk(), _where(), build(), _channel() (+58 more)

### Community 62 - "HoloDesk (brain v3)"
Cohesion: 0.50
Nodes (3): HoloDesk (brain v3), Rules, Save tokens

### Community 64 - "Handoff round 3: interact with any page element, not per-site selectors"
Cohesion: 0.20
Nodes (9): 1. Goal (the user's words, condensed), 1b. Long-term architecture (design for it now, build it in later rounds), 4. What I (Claude Opus, local) fixed this round. Review briefly, 5. Done means, 6. Your notes for the next round, Handoff round 3: interact with any page element, not per-site selectors, Most likely to need a fix after the live test, Round 4 hooks (+1 more)

### Community 65 - "browser.py"
Cohesion: 0.17
Nodes (15): _first_run_note(), _gmail(), job(), _gmail_draft(), job(), job(), _host(), _is_liked() (+7 more)

### Community 66 - "_run"
Cohesion: 0.14
Nodes (20): browser_open_result(), job(), browser_play_pause(), job(), browser_read_page(), job(), gmail_draft_reply(), gmail_open_latest() (+12 more)

### Community 68 - "build"
Cohesion: 0.18
Nodes (15): browser_back(), browser_close_tab(), browser_new_tab(), build(), open_in_automation(), 1. What happened in the live voice test (2026-11-13, Windows, real mic), 2. Your task (in priority order), 3. Fixes I (Claude Opus, local) made. Please review them and suggest improvements (+7 more)

### Community 69 - "gmail.py"
Cohesion: 0.21
Nodes (16): job(), click(), is_visible(), _locator(), read_text(), type_into(), click_send(), compose() (+8 more)

### Community 72 - "playwright_controller.py"
Cohesion: 0.19
Nodes (16): click_best(), close_tab(), fill_field(), _find_chrome_executable(), _launch_automation_chrome(), list_tabs(), new_tab(), open_url() (+8 more)

### Community 73 - "ToolError"
Cohesion: 0.16
Nodes (21): _find_tool(), build(), delete_path(), find_files(), list_directory(), move_path(), _move_risk(), open_path() (+13 more)

### Community 74 - "helpers.py"
Cohesion: 0.12
Nodes (16): FakeBackend, FallbackBackend, LLMBackend, LLMResponse, make_backend(), _parse_tool_calls(), ToolCall, test_fallback_answers_when_primary_fails() (+8 more)

### Community 75 - "with_page"
Cohesion: 0.20
Nodes (7): browser_call(), open_in_automation_browser(), job(), release(), with_page(), job(), _worker_loop()

### Community 77 - "login_autofill"
Cohesion: 0.47
Nodes (5): _first_visible(), login_autofill(), password_filled(), pick_saved(), submit()

### Community 78 - "sys"
Cohesion: 0.28
Nodes (3): generate_briefing(), _insert_demo_data(), on_startup()

### Community 79 - "LLMError"
Cohesion: 0.31
Nodes (8): LLMError, groq_down(), test_llm_down_is_honest_and_not_ok(), boom(), test_no_check_for_chat_for_read_only_tasks_or_when_the_checker_fails(), down(), test_orchestrator_uses_brain_and_falls_back_when_llm_is_down(), down()

### Community 80 - "test_ui_loop.py"
Cohesion: 0.21
Nodes (14): harness(), test_form_task_checks_the_page_and_the_honest_refusal(), test_like_task_passes_only_when_the_page_shows_it_and_one_question_was_asked(), act(), loop(), test_a_like_that_did_not_take_cannot_be_reported_as_done(), test_an_email_with_look_click_type_alone(), test_ask_a_chatbot_with_generic_tools_only() (+6 more)

### Community 82 - "parse_agenda"
Cohesion: 0.33
Nodes (4): parse_agenda(), parse_mail(), job(), test_parsers()

### Community 83 - "test_phone.py"
Cohesion: 0.07
Nodes (15): CallSchedule, _env(), TwilioPhone, FakeSTT, FakeTwilio, phone_for(), Resp, test_a_call_briefs_takes_an_instruction_and_ends_on_goodbye() (+7 more)

### Community 87 - "TelegramSender"
Cohesion: 0.16
Nodes (4): _done(), TelegramBridge, TelegramSender, Run

### Community 88 - "JobApply"
Cohesion: 0.10
Nodes (14): ApplyError, filled_form(), form_frame(), JobApply, fill_in(), open_form(), job(), look() (+6 more)

### Community 89 - "Store"
Cohesion: 0.22
Nodes (4): page(), job_key(), Store, test_an_applied_job_stays_applied_and_comes_back_after_a_week()

### Community 90 - "Meter"
Cohesion: 0.09
Nodes (10): Meter, limit(), OverBudget, price(), chromium(), _no_installed_apps(), own_meter(), tab() (+2 more)

### Community 91 - "gmail_page"
Cohesion: 0.38
Nodes (6): gmail_page(), sendable_page(), test_draft_reply_needs_gmail_and_an_open_email(), test_draft_reply_opens_reply_writes_and_does_not_send(), on_click(), test_send_reports_sent_only_when_gmail_confirms()

### Community 94 - "test_routine.py"
Cohesion: 0.11
Nodes (12): is_wake(), git(), hand(), planner(), test_both_wake_phrases_work_the_way_they_are_heard(), test_daily_work_is_queued_once_a_day_and_steps_aside_for_you(), test_night_work_lands_on_its_own_branch_only_when_the_test_passes(), test_nobody_is_asked_at_night() (+4 more)

### Community 99 - "HoloDesk guide"
Cohesion: 0.14
Nodes (13): AI cost limits, Gestures (desktop app, needs the camera), HoloDesk guide, HoloDesk or ElevateU's Auto Apply?, Job cards, Start and stop, Telegram, Things to say or type (+5 more)

### Community 100 - "test_tasks.py"
Cohesion: 0.10
Nodes (8): Blocked, Stopped, Yielded, rig(), test_a_killed_process_carries_on_after_its_last_finished_step(), test_a_long_run_says_so_now_and_then_and_repeated_crashes_park_it(), long(), test_what_cannot_be_undone_runs_once_and_an_unclear_one_is_never_repeated()

### Community 101 - "JobAgent"
Cohesion: 0.12
Nodes (7): JobAgent, slim(), applied(), click_named(), facts_of(), load(), mark_applied()

### Community 102 - "Night"
Cohesion: 0.22
Nodes (4): Night, QuietClaude, QuietCodex, sh()

### Community 104 - "Transient"
Cohesion: 0.40
Nodes (5): ask(), Transient, test_a_passing_fault_is_retried_three_times_then_parked_with_the_reason(), flaky(), go()

### Community 105 - "Quiet"
Cohesion: 0.17
Nodes (4): Quiet, used_percent(), walk(), test_night_stops_before_the_limit_and_never_commits_a_key()

### Community 106 - "test_instant.py"
Cohesion: 0.24
Nodes (7): match(), instant_engine(), test_a_failed_instant_command_goes_to_the_model(), test_instant_runs_without_the_model_and_is_logged(), test_kill_switch_covers_instant_commands(), test_match(), test_start_menu_apps_are_cached_and_codex_finds_its_app()

### Community 109 - "test_job_apply.py"
Cohesion: 0.15
Nodes (11): attached(), fill(), fill_one(), _fit_for_telegram(), preview(), test_a_changed_form_is_shown_again_not_sent(), test_an_unclear_submit_is_never_pressed_again_until_you_say_so(), test_lever_forms_are_read_as_questions_not_as_single_boxes() (+3 more)

### Community 110 - "speak"
Cohesion: 0.40
Nodes (4): analyze_screen(), _run(), speak(), record_tts_finished()

### Community 111 - "gmail_compose"
Cohesion: 0.15
Nodes (13): browser_click_ref(), browser_type_ref(), gmail_compose(), wait_for_page(), job(), Deleted, Design: one loop that sees, acts and checks (round 4), Risks (+5 more)

### Community 115 - "HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)"
Cohesion: 0.15
Nodes (12): gmail_attach(), job(), gmail_discard_draft(), job(), compose_open(), 1. The user, the goal, the machine, 3. Evals and measurements (all real), 5. The email saga in detail (the reason for round 4) (+4 more)

## Knowledge Gaps
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TaskAgent` connect `TaskAgent` to `browser.py`, `main.py`, `OpenAIClient`, `GroqClient`, `os`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 63 inferred relationships involving `ToolContext` (e.g. with `_find_tool()` and `ReplyEngine`) actually correct?**
  _`ToolContext` has 63 INFERRED edges - model-reasoned connections that need verification._
- **Should `desktop.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09758454106280193 - nodes in this community are weakly interconnected._
- **Why does `ToolContext` connect `ToolContext` to `desktop.py`, `test_browser_tools.py`, `ReplyEngine`, `computer.py`, `time`, `live_tasks.py`, `Risk`, `reminders.py`, `daemon.py`, `test_integration.py`, `ui.py`, `browser.py`, `_run`, `build`, `ToolError`, `test_ui_loop.py`, `test_phone.py`, `TelegramSender`, `gmail_compose`, `HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `ToolError` (e.g. with `ReplyEngine` and `_move_risk()`) actually correct?**
  _`ToolError` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `say` be split into smaller, more focused modules?**
  _Cohesion score 0.10538218000904569 - nodes in this community are weakly interconnected._
- **Why does `make_engine()` connect `say` to `MemoryStore`, `test_browser_tools.py`, `test_remote.py`, `ReplyEngine`, `re`, `job_apply.py`, `ToolContext`, `Risk`, `test_jobs.py`, `test_integration.py`, `ui.py`, `ToolError`, `helpers.py`, `LLMError`, `test_ui_loop.py`, `test_phone.py`, `test_routine.py`, `record`, `test_instant.py`, `test_job_apply.py`, `ToolRegistry`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._