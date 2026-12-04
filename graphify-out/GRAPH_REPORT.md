# Graph Report - holodesk  (2026-11-15)

## Corpus Check
- 89 files · ~86,466 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: .example 1, (none) 1, .jsonl 1)

## Summary
- 1499 nodes · 3698 edges · 89 communities (53 shown, 36 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 419 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c2d95f8b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ToolContext
- call
- TaskAgent
- test_speech.py
- .ensure_page
- MemoryStore
- browser_new_tab
- MemoryAgent
- 🧠 HoloDesk
- test_remote.py
- ReplyEngine
- OrchestratorAgent
- policy.py
- Database
- main.py
- OpenAIClient
- HoloDesk Project State
- GestureDetector
- computer.py
- time
- GroqClient
- threading
- live_tasks.py
- memory_agent.py
- startup.py
- 12. Production Checklist — Every Step
- Holodesk v2 full architecture.md
- daemon.py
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
- FakePage
- os
- connected_controller
- ui.py
- engine.py
- test_integration.py
- gmail_page
- _pw
- Risk
- HoloDesk (brain v3)
- gmail_compose
- browser.py
- FakeKeyboard
- test_browser_tools.py
- build
- gmail.py
- playwright_controller.py
- FakeElement
- Any
- FakeKeyboard
- tab
- job
- login_autofill
- .open_web_in_browser
- open_in_automation_browser
- FakeDisplay
- config.py
- _LazyPlaywright
- live_tasks.md

## God Nodes (most connected - your core abstractions)
1. `ToolError` - 90 edges
2. `ToolContext` - 89 edges
3. `call()` - 70 edges
4. `say()` - 67 edges
5. `make_engine()` - 63 edges
6. `Risk` - 56 edges
7. `TaskAgent` - 54 edges
8. `Reply` - 53 edges
9. `ReplyEngine` - 45 edges
10. `Tool` - 39 edges

## Surprising Connections (you probably didn't know these)
- `Step 7: Screen Vision (NEW)` --references--> `analyze_screen()`  [INFERRED]
  PROJECT_STATE.md → app/main.py
- `4. What I (Claude Opus, local) fixed this round. Review briefly` --references--> `_join_spelled()`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `1. Goal (the user's words, condensed)` --references--> `Reply`  [INFERRED]
  docs/HANDOFF_ROUND3.md → brain/engine.py
- `Review of fixes A, B, C` --references--> `browser_play_pause()`  [INFERRED]
  docs/HANDOFF_ROUND2.md → brain/tools/browser.py
- `Risks` --references--> `computer_task()`  [INFERRED]
  docs/DESIGN_AGENT_LOOP.md → brain/tools/computer.py

## Import Cycles
- 2-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/__init__.py`
- 2-file cycle: `brain/tools/__init__.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 3-file cycle: `brain/tools/__init__.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`
- 4-file cycle: `brain/tools/__init__.py -> brain/tools/ui.py -> brain/tools/desktop.py -> brain/tools/browser.py -> brain/tools/__init__.py`

## Communities (89 total, 36 thin omitted)

### Community 0 - "ToolContext"
Cohesion: 0.05
Nodes (85): _find_tool(), open_in_automation(), build(), clipboard(), close_app(), _find_window(), _focus(), focus_window() (+77 more)

### Community 1 - "call"
Cohesion: 0.05
Nodes (85): detect_language(), Reply, ToolCall, Tool, ToolRegistry, call(), make_engine(), say() (+77 more)

### Community 3 - "test_speech.py"
Cohesion: 0.06
Nodes (26): TwilioPhone, CloudSTT, _drop_prompt_echo(), _env(), _looks_like_silence(), _prompt(), transcribe_command(), clean_for_speech() (+18 more)

### Community 4 - ".ensure_page"
Cohesion: 0.19
Nodes (4): _automation_on(), _debug_port(), is_enabled(), PlaywrightController

### Community 5 - "MemoryStore"
Cohesion: 0.11
Nodes (15): MemoryStore, _norm(), _overlap(), redact(), redact_obj(), tokenize(), test_audit_keeps_structure_and_redacts_values(), test_facts_dedupe_and_update() (+7 more)

### Community 6 - "browser_new_tab"
Cohesion: 0.21
Nodes (12): browser_back(), browser_close_tab(), browser_new_tab(), 1. What happened in the live voice test (2026-11-13, Windows, real mic), 2. Your task (in priority order), 4. Done means, 5. Your notes for the next round, Handoff round 2: browser reliability (after the first live voice test) (+4 more)

### Community 8 - "🧠 HoloDesk"
Cohesion: 0.08
Nodes (23): Adding a tool, Architecture, First run, HoloDesk Brain v3, Nepali, Phone setup (5 minutes), Running 24/7, What changed (+15 more)

### Community 9 - "test_remote.py"
Cohesion: 0.07
Nodes (23): _done(), TelegramBridge, TelegramSender, Monitors, drain(), FakeResponse, FakeSTT, FakeTelegram (+15 more)

### Community 10 - "ReplyEngine"
Cohesion: 0.07
Nodes (12): _join_spelled(), _json(), ReplyEngine, _t(), _Task, 1. Is the approach right?, 2. Earlier fixes by Claude Opus (from commit messages and diffs only), 3. Top 3 risks (+4 more)

### Community 12 - "policy.py"
Cohesion: 0.05
Nodes (29): analyze_screen(), _run(), _answers_pending_confirmation(), speak(), VoiceAssistantThread, classify_shell(), Decision, _first_word() (+21 more)

### Community 14 - "main.py"
Cohesion: 0.08
Nodes (5): ask_ai(), setup_transparent_window(), stop_ai_speech(), CameraThread, record_tts_finished()

### Community 16 - "HoloDesk Project State"
Cohesion: 0.12
Nodes (16): API Keys Required, Architecture Decisions Made (Permanent Cuts), Current Status: Step 7 COMPLETE, Dependencies (requirement.txt), File Structure (Current), For New Chat Session, Gestures, Gestures + Voice Commands (Full List) (+8 more)

### Community 18 - "computer.py"
Cohesion: 0.06
Nodes (21): build(), computer_task(), _keys(), _png(), _result(), run_action(), _Screen, 10. Rounds 4 and 5 (cloud, 2026-11-14 and 15) (+13 more)

### Community 19 - "time"
Cohesion: 0.19
Nodes (7): _is_stop(), _parse_facts(), _parse_tool_calls(), main(), run_case(), stub_registry(), test_stop_words()

### Community 20 - "GroqClient"
Cohesion: 0.15
Nodes (3): ChatAgent, ChatResult, GroqClient

### Community 22 - "live_tasks.py"
Cohesion: 0.10
Nodes (26): check_attached(), check_downloads(), check_form(), check_liked(), check_note(), check_result_opened(), check_sent(), check_stopped() (+18 more)

### Community 24 - "startup.py"
Cohesion: 0.32
Nodes (3): generate_briefing(), _insert_demo_data(), on_startup()

### Community 25 - "12. Production Checklist — Every Step"
Cohesion: 0.18
Nodes (11): 12. Production Checklist — Every Step, Phase 0: Foundation, Phase 1: Data Layer, Phase 2: Face ID, Phase 3: Screen Vision, Phase 4: Calendar, Phase 5: Morning Briefing, Phase 6: Chatbot Panel (+3 more)

### Community 26 - "Holodesk v2 full architecture.md"
Cohesion: 0.22
Nodes (8): 10. Improvement Tracking — How HoloDesk Gets Better, 13. Folder Structure, 16. Tech Stack Reference, 2. Why This Is Different, Ambient Multi-Agent Desktop Co-pilot, HoloDesk v2 — Full Production Architecture, TABLE OF CONTENTS, The One-Line Pitch

### Community 28 - "5. Agent System — Every Agent Explained"
Cohesion: 0.25
Nodes (8): 5.1 OrchestratorAgent — The Brain, 5.2 ScreenAgent — Eyes on Your Desktop, 5.3 MemoryAgent — The Learning System, 5.4 CalendarAgent — Schedule Awareness, 5.5 VoiceAgent — Speech In and Out, 5.6 TaskAgent — Does Things For You, 5.7 ChatAgent — Conversation Handler, 5. Agent System — Every Agent Explained

### Community 29 - "4. Threading Model — The Foundation"
Cohesion: 0.29
Nodes (7): 4.1 Why Threading Matters Here, 4.2 Thread Architecture, 4.3 Queue Architecture, 4.4 Camera Thread — Production Implementation, 4.5 Gesture Detector — The Debounce Fix, 4.6 Main Render Loop — Never Blocks, 4. Threading Model — The Foundation

### Community 31 - "_outcome"
Cohesion: 0.23
Nodes (10): job(), job(), _is_liked(), _outcome(), _plain(), _resolve(), _settle(), describe() (+2 more)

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

### Community 53 - "FakePage"
Cohesion: 0.17
Nodes (3): FakePage, test_open_result_falls_back_to_generic_results_on_other_sites(), test_play_pause_falls_back_when_the_key_does_nothing_and_off_youtube()

### Community 54 - "os"
Cohesion: 0.14
Nodes (6): CallSchedule, _env(), _acquire_lock(), main(), _setup_logging(), test_the_schedule_rings_once_per_listed_minute()

### Community 55 - "connected_controller"
Cohesion: 0.16
Nodes (6): connected_controller(), FakeBrowser, test_controller_keeps_its_tab_unless_chrome_is_sure_the_user_moved(), test_controller_notices_a_killed_chrome_that_still_looks_connected(), test_controller_rebuilds_a_dead_connection_instead_of_failing(), test_controller_reports_an_error_when_chrome_cannot_come_back()

### Community 56 - "ui.py"
Cohesion: 0.07
Nodes (51): _channel(), click(), _descendants(), _is_holodesk_chrome(), _is_password(), _label(), look(), _name_at() (+43 more)

### Community 57 - "engine.py"
Cohesion: 0.21
Nodes (6): build_engine(), _lazy(), _make_screen_agent(), _make_task_agent(), load_config(), main()

### Community 58 - "test_integration.py"
Cohesion: 0.07
Nodes (26): BrainConfig, FakeBackend, FallbackBackend, LLMBackend, LLMError, LLMResponse, make_backend(), OpenAICompatibleBackend (+18 more)

### Community 59 - "gmail_page"
Cohesion: 0.38
Nodes (6): gmail_page(), sendable_page(), test_draft_reply_needs_gmail_and_an_open_email(), test_draft_reply_opens_reply_writes_and_does_not_send(), on_click(), test_send_reports_sent_only_when_gmail_confirms()

### Community 60 - "_pw"
Cohesion: 0.13
Nodes (11): _first_run_note(), _look(), _pw(), _remember(), render(), take(), target_group(), wait_for_page() (+3 more)

### Community 61 - "Risk"
Cohesion: 0.26
Nodes (13): Risk, _click_ref_risk(), _click_risk(), build(), _click_risk(), _is_window_ref(), _summary(), _type_risk() (+5 more)

### Community 62 - "HoloDesk (brain v3)"
Cohesion: 0.50
Nodes (3): HoloDesk (brain v3), Rules, Save tokens

### Community 64 - "gmail_compose"
Cohesion: 0.12
Nodes (19): browser_click_ref(), browser_type_ref(), gmail_compose(), Deleted, Design: one loop that sees, acts and checks (round 4), Risks, Verdict on the current architecture, 1. Goal (the user's words, condensed) (+11 more)

### Community 65 - "browser.py"
Cohesion: 0.18
Nodes (12): job(), _gmail(), job(), job(), _host(), _known(), _on_gmail(), _open_tab() (+4 more)

### Community 66 - "FakeKeyboard"
Cohesion: 0.33
Nodes (5): 1. Where things stand (verified 2026-11-12/13 on the user's Windows laptop), 2. Known problems (not your task unless listed in section 3), 4. Done means, 5. How the user will test on Windows, Handoff: stitch Playwright browser tools into brain v3

### Community 67 - "test_browser_tools.py"
Cohesion: 0.12
Nodes (14): test_a_failed_open_is_an_error_and_never_a_second_chrome(), test_back_counts_as_done_when_the_page_changed_despite_a_timeout(), test_back_goes_back_and_says_when_it_cannot(), test_brain_starts_without_playwright_and_reports_it(), test_everything_is_off_until_enabled(), test_normal_browser_is_used_only_when_automation_is_off(), test_open_result_clicks_the_nth_video_and_reports_it(), test_open_result_says_when_there_are_too_few_or_none() (+6 more)

### Community 68 - "build"
Cohesion: 0.14
Nodes (22): browser_open_result(), job(), browser_play_pause(), browser_read_page(), job(), build(), gmail_attach(), gmail_discard_draft() (+14 more)

### Community 69 - "gmail.py"
Cohesion: 0.29
Nodes (7): job(), _same(), type_into(), _fill(), fill_message(), fill_recipient(), fill_subject()

### Community 70 - "playwright_controller.py"
Cohesion: 0.25
Nodes (7): _debug_port_open(), _find_chrome_executable(), _launch_automation_chrome(), _profile_dir(), _tab_visibility(), _visible_page(), test_chrome_is_launched_with_notification_prompts_off()

### Community 72 - "Any"
Cohesion: 0.18
Nodes (11): close_tab(), list_tabs(), new_tab(), job(), open_url(), page_text(), press(), screenshot() (+3 more)

### Community 75 - "job"
Cohesion: 0.33
Nodes (10): job(), job(), click(), is_visible(), _locator(), press_key(), read_text(), click_send() (+2 more)

### Community 77 - "login_autofill"
Cohesion: 0.31
Nodes (8): click_best(), fill_field(), _first_visible(), login_autofill(), password_filled(), pick_saved(), submit(), snapshot()

### Community 80 - "open_in_automation_browser"
Cohesion: 0.29
Nodes (5): browser_call(), open_in_automation_browser(), with_page(), job(), _worker_loop()

### Community 83 - "config.py"
Cohesion: 0.53
Nodes (4): _env(), _env_bool(), _env_ids(), _env_int()

## Knowledge Gaps
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ToolError` connect `ToolContext` to `gmail_compose`, `browser.py`, `call`, `test_browser_tools.py`, `build`, `ReplyEngine`, `computer.py`, `time`, `ui.py`, `gmail_page`, `_pw`, `Risk`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `ToolError` (e.g. with `ReplyEngine` and `_move_risk()`) actually correct?**
  _`ToolError` has 16 INFERRED edges - model-reasoned connections that need verification._
- **Should `ToolContext` be split into smaller, more focused modules?**
  _Cohesion score 0.05263157894736842 - nodes in this community are weakly interconnected._
- **Why does `ToolContext` connect `ToolContext` to `gmail_compose`, `browser.py`, `call`, `test_browser_tools.py`, `build`, `browser_new_tab`, `ReplyEngine`, `computer.py`, `time`, `live_tasks.py`, `ui.py`, `test_integration.py`, `_pw`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 58 inferred relationships involving `ToolContext` (e.g. with `_find_tool()` and `ReplyEngine`) actually correct?**
  _`ToolContext` has 58 INFERRED edges - model-reasoned connections that need verification._
- **Should `call` be split into smaller, more focused modules?**
  _Cohesion score 0.052976658798846055 - nodes in this community are weakly interconnected._
- **Why does `MemoryAgent` connect `MemoryAgent` to `main.py`, `memory_agent.py`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._