# Graph Report - holodesk-main  (2026-12-19)

## Corpus Check
- 123 files · ~127,152 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .example 1, .jsonl 1)

## Summary
- 2283 nodes · 5835 edges · 128 communities (82 shown, 46 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 542 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6436ee76`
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
- computer.py
- _Task
- OrchestratorAgent
- VoiceAssistantThread
- Database
- main.py
- Bridge
- HoloDesk Project State
- GestureDetector
- computer.py
- os
- GroqClient
- re
- live_tasks.py
- job_apply.py
- knowledge.py
- 12. Production Checklist — Every Step
- Holodesk v2 full architecture.md
- ToolContext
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
- test_remote.py
- Meter
- Policy
- FakePage
- test_bridge.py
- bench_remote.py
- test_integration.py
- task_agent.py
- ReplyEngine
- LLMError
- HoloDesk (brain v3)
- Handoff round 3: interact with any page element, not per-site selectors
- ScreenAgent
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
- meter
- muse.py
- ApplyError
- test_ui_loop.py
- test_phone.py
- parse_agenda
- daemon.py
- gmail_page
- _LazyPlaywright
- live_tasks.md
- TelegramSender
- JobApply
- Store
- shut
- test_code_bridge.py
- paid
- vision_thread.py
- test_routine.py
- test_a_leftover_search_tab_is_closed_and_a_frozen_tab_of_yours_is_only_named
- test_screen.py
- FakeBrowser
- Planner
- HoloDesk guide
- test_tasks.py
- JobAgent
- Night
- run_evals.py
- job
- HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)
- test_instant.py
- build_engine
- Run
- test_job_apply.py
- speak
- Tool
- 4. Every problem found live, its root cause, the fix (non-email)
- is_yes
- FakeDisplay
- FakeKeyboard
- Third-party notices
- repos
- tab

## God Nodes (most connected - your core abstractions)
1. `ToolContext` - 99 edges
2. `ToolError` - 97 edges
3. `say()` - 88 edges
4. `make_engine()` - 87 edges
5. `call()` - 80 edges
6. `Risk` - 67 edges
7. `Reply` - 58 edges
8. `TaskAgent` - 55 edges
9. `ReplyEngine` - 55 edges
10. `Tool` - 48 edges

## Surprising Connections (you probably didn't know these)
- `1. Goal (the user's words, condensed)` --references--> `Reply`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `Risks` --references--> `computer_task()`  [INFERRED]
  docs/DESIGN_AGENT_LOOP.md → brain/tools/computer.py
- `3. Your task: think first, then build ONE general loop` --references--> `computer_task()`  [INFERRED]
  docs/HANDOFF_ROUND4.md → brain/tools/computer.py
- `1. What happened in the live voice test (2026-11-13, Windows, real mic)` --references--> `look_at_screen()`  [INFERRED]
  docs/HANDOFF_ROUND2.md → brain/tools/desktop.py
- `Not verified yet` --references--> `speak()`  [INFERRED]
  docs/BRAIN.md → app/main.py

## Import Cycles
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 4-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`

## Communities (128 total, 46 thin omitted)

### Community 0 - "desktop.py"
Cohesion: 0.08
Nodes (40): build(), clipboard(), close_app(), _find_window(), _focus(), focus_window(), _foreground_title(), _from_task_agent() (+32 more)

### Community 1 - "say"
Cohesion: 0.12
Nodes (48): Reply, Tool, make_engine(), record(), handler(), say(), test_send_shows_the_draft_and_waits_for_yes(), checked_engine() (+40 more)

### Community 3 - "test_speech.py"
Cohesion: 0.08
Nodes (24): CloudSTT, _drop_prompt_echo(), _env(), _looks_like_silence(), _prompt(), transcribe_command(), clean_for_speech(), _env() (+16 more)

### Community 4 - ".ensure_page"
Cohesion: 0.15
Nodes (4): _frozen_tabs(), PlaywrightController, _tab_visibility(), _visible_page()

### Community 5 - "MemoryStore"
Cohesion: 0.11
Nodes (16): MemoryStore, _norm(), _overlap(), redact(), redact_obj(), tokenize(), note(), test_audit_keeps_structure_and_redacts_values() (+8 more)

### Community 6 - "Risk"
Cohesion: 0.19
Nodes (11): classify_shell(), Decision, _is_read_only(), Risk, test_git_branch_deletes_are_not_read_only(), test_anything_that_could_change_something_still_asks(), test_catastrophic_commands_are_blocked(), test_changing_commands_need_confirmation() (+3 more)

### Community 8 - "🧠 HoloDesk"
Cohesion: 0.08
Nodes (22): Adding a tool, Architecture, First run, HoloDesk Brain v3, Phone setup (5 minutes), Running 24/7, What changed, Acknowledgments (+14 more)

### Community 9 - "computer.py"
Cohesion: 0.18
Nodes (5): build(), _keys(), _png(), _result(), run_action()

### Community 14 - "main.py"
Cohesion: 0.10
Nodes (3): ask_ai(), setup_transparent_window(), stop_ai_speech()

### Community 15 - "Bridge"
Cohesion: 0.13
Nodes (9): ask(), Bridge, write(), by_hand(), decision(), inbox(), leave(), test_an_answer_is_read_from_messy_text_and_junk_is_ignored() (+1 more)

### Community 16 - "HoloDesk Project State"
Cohesion: 0.13
Nodes (14): API Keys Required, Architecture Decisions Made (Permanent Cuts), Current Status: Step 7 COMPLETE, Dependencies (requirement.txt), File Structure (Current), For New Chat Session, Gestures, Gestures + Voice Commands (Full List) (+6 more)

### Community 18 - "computer.py"
Cohesion: 0.16
Nodes (9): computer_task(), _Block, _Client, _Mouse, test_failed_action_skips_the_rest_of_the_batch(), test_pauses_before_irreversible_steps(), test_screenshot_click_then_report(), _use() (+1 more)

### Community 19 - "os"
Cohesion: 0.08
Nodes (6): generate_briefing(), _insert_demo_data(), on_startup(), _save(), pay(), read_sensors()

### Community 20 - "GroqClient"
Cohesion: 0.16
Nodes (3): ChatAgent, ChatResult, GroqClient

### Community 21 - "re"
Cohesion: 0.06
Nodes (35): _parse_facts(), is_live(), best_proof(), build(), check_letter(), content(), entries(), _hits() (+27 more)

### Community 22 - "live_tasks.py"
Cohesion: 0.12
Nodes (25): check_attached(), check_downloads(), check_form(), check_liked(), check_note(), check_result_opened(), check_sent(), check_stopped() (+17 more)

### Community 23 - "job_apply.py"
Cohesion: 0.08
Nodes (24): Answers, ask_text(), choose(), fact_fits(), fit(), kind(), norm(), plain() (+16 more)

### Community 24 - "knowledge.py"
Cohesion: 0.26
Nodes (11): _bs(), build(), forget_memory(), get_datetime(), _need_memory(), notify_phone(), recall_memory(), recent_actions() (+3 more)

### Community 25 - "12. Production Checklist — Every Step"
Cohesion: 0.18
Nodes (11): 12. Production Checklist — Every Step, Phase 0: Foundation, Phase 1: Data Layer, Phase 2: Face ID, Phase 3: Screen Vision, Phase 4: Calendar, Phase 5: Morning Briefing, Phase 6: Chatbot Panel (+3 more)

### Community 26 - "Holodesk v2 full architecture.md"
Cohesion: 0.22
Nodes (8): 10. Improvement Tracking — How HoloDesk Gets Better, 13. Folder Structure, 16. Tech Stack Reference, 2. Why This Is Different, Ambient Multi-Agent Desktop Co-pilot, HoloDesk v2 — Full Production Architecture, TABLE OF CONTENTS, The One-Line Pitch

### Community 27 - "ToolContext"
Cohesion: 0.09
Nodes (33): _find_tool(), build_default_registry(), ToolContext, build(), close_programs(), windows(), _foreground_title(), kill_process() (+25 more)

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
Cohesion: 0.06
Nodes (59): _click_ref_risk(), _click_risk(), build(), _channel(), click(), _click_risk(), _descendants(), _is_holodesk_chrome() (+51 more)

### Community 49 - "test_remote.py"
Cohesion: 0.06
Nodes (35): build(), due(), load(), remind_me(), reminders(), remove(), _save(), Alerts (+27 more)

### Community 53 - "Meter"
Cohesion: 0.07
Nodes (13): Meter, limit(), most_tokens(), price(), _tokens(), _usd(), chromium(), _no_installed_apps() (+5 more)

### Community 54 - "Policy"
Cohesion: 0.23
Nodes (5): PendingAction, Policy, test_audit_never_raises(), test_decisions(), test_pending_expires()

### Community 55 - "FakePage"
Cohesion: 0.16
Nodes (3): FakePage, test_open_result_falls_back_to_generic_results_on_other_sites(), test_play_pause_falls_back_when_the_key_does_nothing_and_off_youtube()

### Community 56 - "test_bridge.py"
Cohesion: 0.15
Nodes (10): arrived(), _dropped(), answer(), cards(), hunted(), mine(), test_a_saved_file_is_read_by_itself_and_only_for_this_hunt(), test_muse_shows_the_jobs_that_still_wait() (+2 more)

### Community 57 - "bench_remote.py"
Cohesion: 0.22
Nodes (5): claude_code_task(), main(), check_open(), close_calculator(), title_in_front()

### Community 58 - "test_integration.py"
Cohesion: 0.13
Nodes (13): BrainConfig, OpenAICompatibleBackend, resolve_models(), _completion(), FakeHTTP, Resp, test_backend_parses_tool_calls_including_double_encoded_arguments(), test_backend_raises_on_client_error() (+5 more)

### Community 60 - "ReplyEngine"
Cohesion: 0.11
Nodes (3): _json(), ReplyEngine, _signature()

### Community 61 - "LLMError"
Cohesion: 0.25
Nodes (9): LLMError, mind(), _Nobody, test_llm_down_is_honest_and_not_ok(), boom(), test_no_check_for_chat_for_read_only_tasks_or_when_the_checker_fails(), down(), test_orchestrator_uses_brain_and_falls_back_when_llm_is_down() (+1 more)

### Community 62 - "HoloDesk (brain v3)"
Cohesion: 0.50
Nodes (3): HoloDesk (brain v3), Rules, Save tokens

### Community 64 - "Handoff round 3: interact with any page element, not per-site selectors"
Cohesion: 0.11
Nodes (16): _join_spelled(), 1. Is the approach right?, 2. Earlier fixes by Claude Opus (from commit messages and diffs only), 3. Top 3 risks, Design: how HoloDesk sees and acts on any UI (round 3), 1. Goal (the user's words, condensed), 1b. Long-term architecture (design for it now, build it in later rounds), 4. What I (Claude Opus, local) fixed this round. Review briefly (+8 more)

### Community 66 - "test_browser_tools.py"
Cohesion: 0.12
Nodes (13): test_a_failed_open_is_an_error_and_never_a_second_chrome(), test_back_counts_as_done_when_the_page_changed_despite_a_timeout(), test_back_goes_back_and_says_when_it_cannot(), test_brain_starts_without_playwright_and_reports_it(), test_clicks_that_send_post_or_buy_need_confirmation(), test_normal_browser_is_used_only_when_automation_is_off(), test_open_result_clicks_the_nth_video_and_reports_it(), test_play_pause_toggles_and_reports_the_real_state() (+5 more)

### Community 68 - "browser.py"
Cohesion: 0.07
Nodes (59): _automation_on(), browser_back(), browser_click_ref(), browser_close_tab(), browser_new_tab(), browser_open_result(), job(), browser_play_pause() (+51 more)

### Community 69 - "gmail.py"
Cohesion: 0.21
Nodes (14): job(), job(), _gmail_draft(), click_send(), compose(), compose_box(), compose_open(), _fill() (+6 more)

### Community 70 - "test_outreach.py"
Cohesion: 0.12
Nodes (13): invite(), cards(), desk(), mine(), muse_says(), person(), pretend(), test_a_shared_school_is_read_from_their_own_education() (+5 more)

### Community 72 - "playwright_controller.py"
Cohesion: 0.15
Nodes (21): click_best(), close_tab(), fill_field(), _find_chrome_executable(), _first_visible(), _launch_automation_chrome(), list_tabs(), login_autofill() (+13 more)

### Community 73 - "ToolError"
Cohesion: 0.17
Nodes (21): build(), delete_path(), find_files(), list_directory(), move_path(), _move_risk(), open_path(), read_text_file() (+13 more)

### Community 74 - "helpers.py"
Cohesion: 0.09
Nodes (21): detect_language(), _is_stop(), FakeBackend, FallbackBackend, LLMBackend, LLMResponse, make_backend(), _parse_tool_calls() (+13 more)

### Community 75 - "with_page"
Cohesion: 0.15
Nodes (10): browser_call(), _debug_port(), _debug_port_open(), open_in_automation_browser(), job(), release(), with_page(), job() (+2 more)

### Community 76 - "CodeBridge"
Cohesion: 0.12
Nodes (8): plain_list(), shell_effects(), CodeBridge, CodexBridge, describe(), effects(), QuietClaude, test_nobody_is_asked_at_night()

### Community 78 - "muse.py"
Cohesion: 0.18
Nodes (8): OverBudget, _ask(), _facts(), pick_people(), reword(), _rows(), check_note(), test_notes_keep_to_the_facts_and_a_shared_school_needs_proof()

### Community 80 - "test_ui_loop.py"
Cohesion: 0.16
Nodes (24): call(), test_halt_mid_task_stops_the_loop_and_stale_steering_is_dropped(), first(), test_new_words_mid_task_override_the_plan(), first(), test_stop_said_mid_task_ends_it_between_steps(), first(), harness() (+16 more)

### Community 81 - "test_phone.py"
Cohesion: 0.06
Nodes (18): call_me(), 5. Your notes, CallSchedule, _env(), TwilioPhone, FakeSTT, FakeTwilio, phone_for() (+10 more)

### Community 82 - "parse_agenda"
Cohesion: 0.33
Nodes (4): parse_agenda(), parse_mail(), job(), test_parsers()

### Community 83 - "daemon.py"
Cohesion: 0.12
Nodes (6): _acquire_lock(), main(), NoToken, _setup_logging(), main(), test_the_bot_token_never_reaches_the_log()

### Community 84 - "gmail_page"
Cohesion: 0.47
Nodes (5): gmail_page(), sendable_page(), test_draft_reply_opens_reply_writes_and_does_not_send(), on_click(), test_send_reports_sent_only_when_gmail_confirms()

### Community 87 - "TelegramSender"
Cohesion: 0.16
Nodes (5): _done(), is_decision(), TelegramBridge, TelegramSender, test_while_muse_has_the_tab_the_chat_takes_its_decision_and_nothing_else()

### Community 88 - "JobApply"
Cohesion: 0.06
Nodes (27): messages(), applied(), ApplyError, attached(), choices(), click_named(), fill(), filled_form() (+19 more)

### Community 89 - "Store"
Cohesion: 0.11
Nodes (10): page(), serve(), do_GET(), do_POST(), _ok(), _send(), job_key(), Store (+2 more)

### Community 90 - "shut"
Cohesion: 0.50
Nodes (3): shut(), test_a_hunt_posts_its_jobs_in_the_chat_and_waits_for_your_yes(), test_your_yes_opens_telegram_web_and_asks_the_side_panel()

### Community 91 - "test_code_bridge.py"
Cohesion: 0.15
Nodes (12): judge(), plain_command(), question(), rig(), test_a_risky_command_waits_for_the_tap(), test_a_stranger_cannot_start_or_approve(), test_codex_resumes_its_own_session_not_claudes(), test_judge() (+4 more)

### Community 92 - "paid"
Cohesion: 0.12
Nodes (17): ask(), git(), Http, paid(), planner(), test_a_picture_only_after_a_cheaper_look_or_when_you_ask_for_it(), test_a_refused_call_is_free_and_an_unanswered_one_is_not(), test_a_task_a_day_and_the_approved_dollar_stop_before_the_call() (+9 more)

### Community 94 - "test_routine.py"
Cohesion: 0.21
Nodes (4): hand(), test_pointing_moves_pinching_clicks_once_and_other_hands_do_nothing(), test_three_fingers_change_tabs_and_volume(), HandControl

### Community 97 - "FakeBrowser"
Cohesion: 0.16
Nodes (6): connected_controller(), FakeBrowser, test_controller_keeps_its_tab_unless_chrome_is_sure_the_user_moved(), test_controller_notices_a_killed_chrome_that_still_looks_connected(), test_controller_rebuilds_a_dead_connection_instead_of_failing(), test_controller_reports_an_error_when_chrome_cannot_come_back()

### Community 98 - "Planner"
Cohesion: 0.19
Nodes (3): late(), Planner, test_a_slow_muse_loses_the_tab_after_five_minutes()

### Community 99 - "HoloDesk guide"
Cohesion: 0.12
Nodes (15): AI cost limits, Gestures (desktop app, needs the camera), HoloDesk guide, HoloDesk or ElevateU's Auto Apply?, How Muse decides, Job cards, Start and stop, Telegram (+7 more)

### Community 100 - "test_tasks.py"
Cohesion: 0.11
Nodes (13): ask(), Blocked, Stopped, Transient, Yielded, rig(), test_a_killed_process_carries_on_after_its_last_finished_step(), test_a_long_run_says_so_now_and_then_and_repeated_crashes_park_it() (+5 more)

### Community 101 - "JobAgent"
Cohesion: 0.13
Nodes (5): JobAgent, slim(), hard_no(), test_good_jobs_get_through(), test_hard_filters_say_why()

### Community 102 - "Night"
Cohesion: 0.10
Nodes (8): Night, Quiet, QuietCodex, sh(), used_percent(), walk(), shift(), test_night_stops_before_the_limit_and_never_commits_a_key()

### Community 103 - "run_evals.py"
Cohesion: 0.23
Nodes (8): _env(), _env_bool(), _env_ids(), _env_int(), load_config(), main(), run_case(), stub_registry()

### Community 104 - "job"
Cohesion: 0.31
Nodes (9): job(), click(), is_visible(), _locator(), read_text(), type_into(), is_draft_ready(), body() (+1 more)

### Community 105 - "HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)"
Cohesion: 0.17
Nodes (8): _Screen, 10. Rounds 4 and 5 (cloud, 2026-11-14 and 15), 1. The user, the goal, the machine, 3. Evals and measurements (all real), 7. Verified vs not verified, 8. Open problems, 9. Process lessons for whoever continues, HoloDesk brain v3: full history, problems, fixes, numbers (2026-11-11 to 2026-11-14)

### Community 106 - "test_instant.py"
Cohesion: 0.24
Nodes (7): match(), instant_engine(), test_a_failed_instant_command_goes_to_the_model(), test_instant_runs_without_the_model_and_is_logged(), test_kill_switch_covers_instant_commands(), test_match(), test_start_menu_apps_are_cached_and_codex_finds_its_app()

### Community 107 - "build_engine"
Cohesion: 0.22
Nodes (5): build_engine(), _lazy(), _make_screen_agent(), _make_task_agent(), main()

### Community 109 - "test_job_apply.py"
Cohesion: 0.26
Nodes (8): fill_one(), preview(), test_a_changed_form_is_shown_again_not_sent(), test_an_unclear_submit_is_never_pressed_again_until_you_say_so(), test_lever_forms_are_read_as_questions_not_as_single_boxes(), test_missing_answers_skip_stop_and_no_confirmation(), test_preview_then_one_approved_submit_then_tracker(), test_resume_and_letter_go_to_their_own_boxes_and_a_lost_resume_blocks_the_submit()

### Community 110 - "speak"
Cohesion: 0.29
Nodes (6): analyze_screen(), _run(), speak(), record_tts_finished(), Step 7: Screen Vision (NEW), What Was Built in Each Step

### Community 114 - "4. Every problem found live, its root cause, the fix (non-email)"
Cohesion: 0.25
Nodes (5): 1. Where things stand (verified 2026-11-12/13 on the user's Windows laptop), 2. Known problems (not your task unless listed in section 3), 4. Done means, 5. How the user will test on Windows, Handoff: stitch Playwright browser tools into brain v3

### Community 115 - "is_yes"
Cohesion: 0.16
Nodes (13): _answers_pending_confirmation(), is_no(), is_plain_no(), is_yes(), _norm_reply(), 1. What the user wants (their words, condensed), 2. What happened with email alone (a two-day saga, still not good), 3. Your task: think first, then build ONE general loop (+5 more)

## Knowledge Gaps
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TaskAgent` connect `TaskAgent` to `desktop.py`, `browser.py`, `build_engine`, `meter`, `main.py`, `GroqClient`, `task_agent.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 63 inferred relationships involving `ToolContext` (e.g. with `_find_tool()` and `ReplyEngine`) actually correct?**
  _`ToolContext` has 63 INFERRED edges - model-reasoned connections that need verification._
- **Should `desktop.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0847457627118644 - nodes in this community are weakly interconnected._
- **Why does `make_engine()` connect `say` to `desktop.py`, `MemoryStore`, `Risk`, `re`, `job_apply.py`, `ToolContext`, `test_remote.py`, `test_bridge.py`, `test_integration.py`, `ReplyEngine`, `LLMError`, `test_browser_tools.py`, `test_outreach.py`, `helpers.py`, `test_ui_loop.py`, `test_phone.py`, `TelegramSender`, `paid`, `test_screen.py`, `test_instant.py`, `test_job_apply.py`, `Tool`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `ToolError` (e.g. with `ReplyEngine` and `_move_risk()`) actually correct?**
  _`ToolError` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `say` be split into smaller, more focused modules?**
  _Cohesion score 0.11828737300435414 - nodes in this community are weakly interconnected._
- **Why does `ReplyEngine` connect `ReplyEngine` to `desktop.py`, `say`, `MemoryStore`, `Risk`, `_Task`, `ToolContext`, `Policy`, `test_integration.py`, `LLMError`, `helpers.py`, `muse.py`, `test_phone.py`, `paid`, `run_evals.py`, `build_engine`, `Tool`, `4. Every problem found live, its root cause, the fix (non-email)`, `is_yes`, `._ensure_models`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._