# HANDOFF

**Last updated:** After TD-030 — Spotify playback, app/folder close commands, conservative wake misspelling recovery (all 13 phases complete)
**Next agent starts here:** All 13 phases complete plus polish. No further PRD phase exists. Optional next: user acceptance review / further polish requests.

---

## Project Status

| Phase | Name | Status |
|---|---|---|
| 1 | Project Foundation | ✅ Complete |
| 2 | Character Integration | ✅ Complete |
| 3 | Character Animations | ✅ Complete |
| 4 | Desktop Integration | ✅ Complete |
| 5 | Local AI | ✅ Complete |
| 6 | Voice System | ✅ Complete |
| 7 | Memory System | ✅ Complete |
| 8 | Application Awareness | ✅ Complete |
| 9 | Screen Awareness | ✅ Complete |
| 10 | Online Intelligence | ✅ Complete |
| 11 | Computer Automation | ✅ Complete |
| 12 | Behaviour Engine | ✅ Complete |
| 13 | Optimisation & Stability | ✅ Complete |

---

## What Works Right Now

- **Spotify and close controls (TD-030)** — explicit app closes execute immediately, folder windows can close, media play/pause/next/previous work through system media keys, and Spotify uses direct track URIs when publicly resolvable with a desktop search fallback. Wake matching accepts close Whisper misspellings only beside an explicit hey-like call word. 134/134 tests pass.
- **Runtime polish pass (TD-029)** — app awareness now refreshes when a window title/tab/document changes even if the process stays the same; repeated memory database start/stop calls are safe; Piper TTS uses the current `piper_tts` package API and loads successfully. Live verification passed for Ollama chat, screen capture, local moondream vision, automation routing, app startup, memory, Piper, and Whisper. 133/133 tests pass.
- **Friendly replies, any app/folder, open+play, strict wake (TD-028)** — browser opens reply "Opened YouTube." instead of the URL. Spoken tails like "app in my laptop" are stripped; direct paths, user folders, folder names and file names all open from "open X"; replies use names, not paths. "open spotify and play <song>" opens Spotify with the song searched; "play <song>" plays the first YouTube video. Wake is strict "hey shubh" again (sup/ssup/shup removed). 131/131 tests pass.
- **Screen, apps, wake and follow-up fixes (TD-027)** — "what am I doing / what did I open / what is going on / can you see my screen" routes to local vision and names the active app + window title. Repeated commands ("open up the Notepad open the Notepad") collapse to one; "open file manager" no longer opens a random file; WhatsApp/Spotify prefer the desktop app then the web; "play music" opens YouTube Music, "play X on spotify" opens Spotify search, "play X" opens YouTube search. More apps added plus Start Menu lookup. Wake accepts "hey ssup"/"shoobh"; wake-window noise is ignored unless it looks like a command. After TTS ends the companion listens 5 s for a follow-up without the wake word. AI gives fuller answers without "want to know more?" teasers. 126/126 tests pass.

Running `& '.\\.venv\\Scripts\\python.exe' main.py` launches a fully working app:

- **3D character** on the desktop — transparent overlay, always-on-top, draggable, resizable corner grip, 260×300 default, walks around the desktop (left/right/up/down) with a walk cycle, turns toward the cursor.
- **System tray** — hide/show, open chat, exit.
- **Right-click context menu** — character states, expressions, always-on-top, Start with Windows, **Analyse screen**, **Screen awareness toggle**, **Pause screen awareness**, **Search the internet**, **Open application**, **Search files**, hide, exit.
- **AI chat panel** — text conversation via `qwen2.5:3b` through Ollama.
- **Voice** — "hey shubh" wake word, push-to-talk mic, TTS toggle (piper-tts).
- **Memory** — SQLite at `data/memory.db`. Conversations saved; pinned facts injected into prompts.
- **App awareness** — foreground window polling every 2 s; 13 categories; context injection; character reactions.
- **Screen awareness (Phase 9)** — on-demand capture with `mss`, local vision via Ollama `moondream:latest`, privacy toggles, excluded apps, optional periodic analysis (off by default).
- **Character v3 + fixes (TD-020)** — reference-matched character with both arms resting naturally (no waving hand, no stool), 94 Balsam meshes, scale 0.68, only idle/walking/listening/talking states (no sitting/sleeping/waking). Overlay window wanders across the desktop in 3D; mouse-gaze kept. Voice fixed: CPU Whisper fallback, 4 s wake windows with prompt gate, phonetic matching for "hey shubh" variants, one-breath commands, wake-prefix stripping, working VAD-free transcription. Automation opens sites ("open up my youtube"). Online search uses Bing (DuckDuckGo returned 403) and adds job-board links for job requests. 117/117 tests pass.
- **Companion behaviour fixes (TD-021)** — chat window no longer auto-opens on wake/transcript/reply (only from tray or right-click menu). Behaviour/reminder notices are silent bubbles; no random speech. The only unprompted line is the one-time startup greeting "Hello, what can I do for you today?". Voice wake loop now drains queued audio and waits for a short post-speech cooldown, so it does not re-read its own trigger or TTS echo (fixes repeated words/commands). Listening shows a pulsing aura around the character and plays a short two-tone chime. Automation handles more commands: open folders, open files by name, YouTube/Google searches and "play X on youtube", volume/media keys, screenshot, show desktop, lock, copy/paste/undo/save, tab/window shortcuts, time/date, plus filler stripping ("can you ... for me please"). 117/117 tests pass.
- **Wake word restores hidden companion (TD-022)** — if the companion is hidden to the tray (right-click > Hide companion, tray > Hide companion, or close) or minimized, saying "hey shubh" shows and raises it again. Voice keeps running while hidden. "Exit companion" fully quits the app, so voice is off until the app is started again. Fixed missing `listening_ended` bridge signal that crashed `ChatPanel` construction on launch; app relaunched and running.
- **Voice gate fix (TD-026)** — wake loop no longer drops quiet/medium speech; only RMS < 0.004 is skipped. Live log confirms transcripts are produced; every wake transcript, mic level (30 s) and no-audio warning are logged. Strict wake matcher kept, plus "Hey, Sup!"/"Payshub" variants. Real-mic wake check pending.
- **GPU voice fix (TD-025)** — added optional NVIDIA cuBLAS/cuDNN pip packages and a startup helper that adds their DLL folders to PATH. Whisper `base.en` now runs on CUDA/float16 for both wake and commands (~0.05 s per 2 s wake window). Wake window 2.0 s, stride 0.35 s, strict "hey + shubh" matcher kept. Synthetic check: base.en recognised all tested "Hey Shubh" phrases; silence and noise did not wake. Live log: base.en CUDA loaded, no false wake in 30 s. Real-mic check pending.
- **Voice reliability fixes (TD-024)** — removed the wake prompt that made Whisper hallucinate "Hey Shubh." on noise (this caused endless random listening and speaking). Wake matching is now strict: clear hey word + shubh-like name, no fuzzy fallback. The wake window is reused for one-breath commands; silence is never transcribed; cooldown after speech is longer. Automation opens installed apps by Start Menu/registry lookup, opens folders by simple name, and accepts bare site names like "youtube". 119/119 tests pass; fake-mic capture and routing checks pass. Real-mic test pending.
- **Voice reliability fixes (TD-023)** — wake detection and command capture now share one open mic stream (the old second stream produced empty transcripts). Wake phrase now needs "hey" before the name, like Alexa. Command STT uses `base.en` with a command prompt, VAD and repeat cleanup; automation strips "Hey," / "Let's" and accepts YouTube aliases. Typed chat messages no longer show the listening state or aura. 117/117 tests pass; simulated wake→capture test passed; one app instance is running.
- **Stability fixes (Phase 13)** — Piper TTS loads and speaks again with piper-tts 1.9.3 (`download_voice` + `PiperVoice.load` + `synthesize()`); character framing improved (scale 0.95, camera z=10.5); GPU antialiasing set to Medium; `ai.keep_alive` config (default 5m) passed to Ollama; TTS voice downloaded to `data/piper_models/`. Verified by running the app and checking a desktop screenshot: character visible and larger, log clean with Piper loaded.
- **Behaviour engine (Phase 12)** — greets on start, moods (neutral/happy/curious/concerned), never sleeps or sits, reacts to app activity (happy for media/games, curious for work apps, quiet for calls), celebrates completed tasks, and sends break reminders after 60 min of active work. All features are configurable under `behaviour.*`.
- **Computer automation (Phase 11)** — launches apps by name, closes apps after confirmation, searches local files, opens/creates folders, opens projects, opens URLs, fills web forms (submit needs confirmation), types text and clicks mouse after confirmation, safe calculator, simple reminders. Confirmation flow works with `yes`/`no` replies in chat. Menu items "Open application" and "Search files".
- **Online intelligence (Phase 10)** — detects internet availability; searches Bing HTML (no API key; DuckDuckGo HTML is a fallback because it returns 403), adds job-board search links for job requests; optionally drives Chrome through Playwright; fetches top result pages; summarises with the local chat model; always appends source references. Chat routes online requests (e.g. "search the internet for…", "latest news", "find current jobs") to research. Right-click menu has "Search the internet". Offline requests get an honest message; local features keep working. Only the user's query and public snippets go to the network — no memory or app data.

---

## Phase 10 — Implementation Summary

**Files created:**
- `src/companion/modules/online_research.py`
  - `check_internet(timeout)` — basic HTTPS HEAD check.
  - `search_web(query, max_results, search_url)` — DuckDuckGo HTML via requests, parsed with regex; returns `[{title, url, snippet}]`.
  - `fetch_page_text(url, max_chars)` — strips scripts/styles, returns cleaned text.
  - `browser_search(query, headless)` — Playwright with installed Chrome (`channel="chrome"`), headless fallback to bundled browser, then HTTP search fallback.
  - `summarise_with_sources(query, results)` — local Ollama chat summarisation; falls back to plain snippet list; always appends `Sources:`.
  - `OnlineResearcher(config)` — `is_online()` (20 s cache), `search()`, `browse()`, `research(query, callback, use_browser)` in a background thread.

**Files modified:**
- `config/default_config.json` — added `online.*` block (`enabled`, `max_results`, `timeout_sec`, `browser_automation`, `search_engine_url`).
- `requirements.txt` — added `playwright>=1.50,<2.0`.
- `src/companion/chat_panel.py` — `researcher` parameter; `online_ready` bridge signal; `_is_online_request()`; `search_online()`; `_on_online_result()`; TTS skips source URLs.
- `src/companion/app.py` — creates `OnlineResearcher`, passes to `ChatPanel`, adds "Search the internet" context-menu item (asks for a query with an input dialog, opens chat, runs research).
- `tests/test_foundation.py` — added `TestPhase10OnlineIntelligence` (12 tests).

**Dependencies added:**
- `playwright==1.66.1` (Apache 2.0) + `greenlet==3.5.6`. Uses installed system Chrome via `channel="chrome"`; no browser download performed.

**Testing:**
- `unittest discover -s tests`: 72/72 pass.
- Live check: DuckDuckGo search returned 3 results; local `qwen2.5:3b` summarised them with source URLs.
- Live check: Playwright launched installed Chrome headless and extracted 3 DuckDuckGo results.

**Known limitations (Phase 10):**
- Search depends on DuckDuckGo HTML markup; parsing may break if the page changes. Config `online.search_engine_url` allows a change.
- Follow-up questions work through normal chat context, but search results are not stored in the memory DB.
- The visible (non-headless) browser path opens a window for ~4 s during browser search; normal research uses HTTP search for speed.

---

## Exact Next Task

All 13 PRD phases are complete. No further phase is authorised without a new user request.

Optional polish items if the user asks:
- Mouse-gaze / look-towards-cursor behaviour (QML has no gaze property yet).
- Memory management UI in the chat panel (view/edit/delete memories).
- Longer soak test (hours) to confirm stability.
- Improve the 3D character likeness further (optional, model/Blender work).

---

## File Map

```
AI companion/
├── main.py                                  Entry point (--smoke-test, --no-gui)
├── PRD.md                                   Product spec
├── HANDOFF.md                               This file
├── TECHNICAL_DECISIONS.md                   Architecture decisions log
├── AGENT_INSTRUCTIONS.md                    Rules every agent must follow
├── USER_PROMPTS.md                          Chronological user instructions
├── requirements.txt                         All pip dependencies
├── config/default_config.json               Default config
├── assets/character/...                     3D model + reference
├── src/companion/
│   ├── app.py                               Main window, tray, Phase 4-13 wiring + polish
│   ├── character_view.py                    Qt Quick 3D widget + drag
│   ├── chat_panel.py                        Chat UI (mic, TTS, screen, online)
│   ├── memory_panel.py                      Memory viewer dialog
│   ├── config.py                            Config load/save/merge
│   ├── errors.py                            Exception hook
│   ├── logging_setup.py                     Rotating file + console logging
│   ├── ui/…                                 QML scene + Balsam assets
│   └── modules/
│       ├── ai_brain.py                      Ollama client, model selection, context
│       ├── app_awareness.py                 Foreground app detection (Phase 8)
│       ├── automation.py                    Computer automation (Phase 11)
│       ├── behaviour_engine.py              Mood, idle, greetings (Phase 12)
│       ├── memory_engine.py                 SQLite memory store (Phase 7)
│       ├── online_research.py               Web search + summarisation (Phase 10)
│       ├── screen_awareness.py              Screen capture + vision (Phase 9)
│       └── voice_engine.py                  Wake word + STT + TTS (Phase 6)
├── tests/test_foundation.py                 110 tests (Phases 1-13 + polish, all pass)
└── data/                                    GITIGNORED — runtime data
```

---

## Environment

| Item | Detail |
|---|---|
| Python | 3.14.0 — venv at `.venv\` |
| Run command | `& '.\.venv\Scripts\python.exe' main.py` |
| Tests | `& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v` |
| PySide6 | Essentials + Addons 6.12.1 |
| Ollama | `C:\Users\shubh\AppData\Local\Programs\Ollama\ollama.exe` |
| Text model | `qwen2.5:3b` (1.9 GB, ~2 GB VRAM) |
| Vision model | `moondream:latest` (1.7 GB) |
| GPU | NVIDIA RTX 3050 6 GB Laptop — 6144 MiB |
| RAM | 15.7 GB |
| Blender | 5.3.1 at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` |
| Git remote | `https://github.com/Cold-artist/AI-companion.git` branch `main` |

## Key Installed Packages

| Package | Version | Purpose |
|---|---|---|
| PySide6-Essentials / Addons | 6.12.1 | Qt GUI + Quick 3D |
| faster-whisper | 1.2.1 | STT + wake word |
| sounddevice | 0.5.6 | Mic + speaker I/O |
| piper-tts | 1.9.3 | Text-to-speech |
| openwakeword | 0.6.0 | Kept for future custom models |
| psutil | 7.2.2 | Process lookup |
| pywin32 | 312 | Foreground window detection |
| mss | 10.2.0 | Screen capture (Phase 9) |
| pillow | 13.0.0 | Image encoding (Phase 9) |
| playwright | 1.66.1 | Browser automation (Phase 10) |
| pyautogui | 0.9.54 | Typing + mouse (Phase 11) |
| greenlet | 3.5.6 | Playwright dependency |
| requests | 2.34.2 | HTTP (pre-existing) |

---

## Rules for the Next Agent

1. Read `PRD.md`, `AGENT_INSTRUCTIONS.md`, `TECHNICAL_DECISIONS.md`, and `USER_PROMPTS.md` before writing any code.
2. Wait for user approval, all phases are complete; wait for user requests. Do not skip phases.
3. Check new dependency wheels for Python 3.14 before installing.
4. Run `& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v` before and after every change. All 110 must still pass.
5. Never commit `data/`, `logs/`, `*.db`, `*.sqlite`, API keys, or screenshots.
6. Update `HANDOFF.md`, `TECHNICAL_DECISIONS.md`, and `USER_PROMPTS.md` before finishing any task.
7. Commit with explicit paths — never `git add .`.
8. Push to `origin/main` after every completed task.

---

## Known Issues / Limitations

| Issue | Severity | Notes |
|---|---|---|
| Balsam component has visual-scale/geometry defect | Low | Fix in Phase 13. |
| Phase 3 model is low-poly procedural | Low | Not an exact likeness. |
| Piper TTS voice model downloads on first TTS use | Info | ~65 MB to `data/piper_models/`. |
| Whisper `tiny` model downloads on first STT use | Info | ~75 MB to HuggingFace cache. |
| Full GUI smoke test stalls headlessly | Info | Qt Quick 3D needs real GPU display. `--no-gui` works. |
| No memory management UI | Low | Phase 12 or chat panel addition. |
| moondream sometimes returns empty text | Info | Module retries once with simpler prompt. |
| DDG HTML parsing can break on markup changes | Info | Config allows another search URL. |
| Automation GUI menu/dialogs not visually checked | Low | Unit tests + live checks only. |
| Behaviour engine GUI animation wiring not visually checked | Low | State/expression changes use a thread-safe signal bridge. |
| Long-running soak test not measured | Info | Unit stability runs only (300 behaviour ticks, 150 memory rows). |
| Mouse gaze is a simple body-yaw/pitch, not eye tracking | Low | Added in TD-019; uses `lookYaw`/`lookPitch`. |
