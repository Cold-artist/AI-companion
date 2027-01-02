# HANDOFF

**Last updated:** After TD-039 — switch wake phrase to “Hey Beats” and reject weak/late wake matches
**Next agent starts here:** The user-selected wake phrase is **“Hey Beats”**. Matching now accepts only the configured phrase or explicit aliases near the start of the transcript, and rejects low-confidence Whisper segments. One-breath commands remain supported. **161/161 tests pass.** After restart, the live log recognized “Hey, beats” at `avg_logprob=-0.76`, `no_speech_prob=0.01` and entered capture; the capture returned no command, so one-breath acceptance is still pending.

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
| 13 | Optimisation & Stability | 🔄 Reliability follow-up |

## Current Task and Verification

- **Active phase:** Phase 13 — reliability follow-up.
- **Last completed task:** TD-039 — changed the default wake phrase to “Hey Beats”, removed broad Shubh-specific fuzzy matching, limited phrase matching to the start of the rolling transcript, and added a confidence gate.
- **Current working state:** The tracked default and local user config both use “hey beats”; one-breath command text is stripped after the wake phrase. All 161 unit tests pass. The updated app is running with a visible 110×130 overlay; the live log recorded one high-confidence wake candidate and started capture, but no command was transcribed.
- **Files modified for this task:** `src/companion/modules/voice_engine.py`, `config/default_config.json`, `tests/test_foundation.py`, `HANDOFF.md`, `TECHNICAL_DECISIONS.md`, `USER_PROMPTS.md`; the ignored local `data/config.json` wake setting was migrated.
- **Testing:** 161/161 unit tests pass; Python compilation and `git diff --check` pass. Live recognition/capture remains unverified. Full-suite output includes pre-existing config-fixture, HTTP cleanup, and Qt object cleanup warnings.
- **Incomplete work:** Confirm that the user intentionally spoke “Hey Beats,” then test a command immediately after it in one breath and inspect the resulting transcript. Spotify playback, real Windows save-dialog behavior, and sustained desktop visual acceptance remain unverified.

---

## What Works Right Now

- **Voice and ambiguous playback guard (TD-032)** — wake matches log the exact recognized phrase and Whisper segment scores; command STT removes the observed fused `"YouTube open Spotify"` wake misrecognition only when it precedes a recognized request. `"play the song"` and similarly unspecified song/track requests ask for a title instead of searching for `"the"` and auto-opening an unrelated video. One-shot follow-up permissions and the safe Spotify search fallback from TD-031 remain.
- **Wake-only echo guard (TD-034)** — if a wake-initiated capture transcribes only `"YouTube"` / `"you tube"` (observed when Whisper re-heard `"Hey Shub"`), it is discarded and logged instead of being routed as a bare-site command. Push-to-talk and longer YouTube requests are unaffected.
- **App close and media controls (TD-030/033)** — explicit close commands post `WM_CLOSE` to matching visible, unowned app windows; Windows can show its normal save prompt, and the companion no longer terminates matching processes. This behavior is unit-tested with mocked Win32 windows but not yet live-tested with an app containing unsaved work. Media play/pause/next/previous use system media keys. Spotify opens a resolved track URI when lookup succeeds; otherwise it opens search without claiming playback.
- **Runtime polish pass (TD-029)** — app awareness now refreshes when a window title/tab/document changes even if the process stays the same; repeated memory database start/stop calls are safe; Piper TTS uses the current `piper_tts` package API and loads successfully. Live verification passed for Ollama chat, screen capture, local moondream vision, automation routing, app startup, memory, Piper, and Whisper. 133/133 tests pass.
- **Friendly replies, any app/folder, open+play, strict wake (TD-028)** — browser opens reply "Opened YouTube." instead of the URL. Spoken tails like "app in my laptop" are stripped; direct paths, user folders, folder names and file names all open from "open X"; replies use names, not paths. "open spotify and play <song>" opens Spotify with the song searched; "play <song>" plays the first YouTube video. Wake is strict "hey shubh" again (sup/ssup/shup removed). 131/131 tests pass.
- **Screen, apps, wake and follow-up fixes (TD-027)** — "what am I doing / what did I open / what is going on / can you see my screen" routes to local vision and names the active app + window title. Repeated commands ("open up the Notepad open the Notepad") collapse to one; "open file manager" no longer opens a random file; WhatsApp/Spotify prefer the desktop app then the web; "play music" opens YouTube Music, "play X on spotify" opens Spotify search, "play X" opens YouTube search. More apps added plus Start Menu lookup. Wake-window noise is ignored unless it looks like a command. Follow-up behavior was later narrowed in TD-031 to one follow-up after an explicit voice request. AI gives fuller answers without "want to know more?" teasers. 126/126 tests pass.

Current user-directed desktop character is **Beats**, the octopus design created with another agent. This intentionally supersedes the old 3D human renderer for the visible overlay; the PRD's original 3D-character requirement remains unchanged. The visible character is a compact QPainter/SVG widget:

- **Beats character** — transparent overlay, always-on-top, draggable, resizable corner grip, 110×130 default, gently floats and sways its tentacles, stays 8 px above the taskbar (except while being dragged), and drifts horizontally while idle.
- **Activity feedback (TD-038)** — high-contrast aura colors and a compact status badge distinguish listening, thinking, searching, and screen analysis; separate short tones mark listening start and stop. Voice progress feedback does not auto-open chat.
- **System tray** — hide/show, open chat, exit.
- **Right-click context menu** — character states, expressions, always-on-top, Start with Windows, **Analyse screen**, **Screen awareness toggle**, **Pause screen awareness**, **Search the internet**, **Open application**, **Search files**, hide, exit.
- **AI chat panel** — text conversation via `qwen2.5:3b` through Ollama.
- **Voice** — “hey beats” wake phrase, push-to-talk mic, TTS toggle (piper-tts); wake matching is confidence-gated and prefix-only.
- **Memory** — SQLite at `data/memory.db`. Conversations saved; pinned facts injected into prompts.
- **App awareness** — foreground window polling every 2 s; 13 categories; context injection; character reactions.
- **Screen awareness (Phase 9)** — on-demand capture with `mss`, local vision via Ollama `moondream:latest`, privacy toggles, excluded apps, optional periodic analysis (off by default).
- **Legacy human character (TD-020)** — historical 3D model and animation implementation; superseded in the visible overlay by the user-directed Beats octopus. Its old 260×300 sizing and desktop-walking description no longer describe the current character.
- **Companion behaviour fixes (TD-021)** — chat window no longer auto-opens on wake/transcript/reply (only from tray or right-click menu). Behaviour/reminder notices are silent bubbles; no random speech. The only unprompted line is the one-time startup greeting "Hello, what can I do for you today?". Voice wake loop now drains queued audio and waits for a short post-speech cooldown, so it does not re-read its own trigger or TTS echo (fixes repeated words/commands). Listening shows a pulsing aura around the character and plays a short two-tone chime. Automation handles more commands: open folders, open files by name, YouTube/Google searches and "play X on youtube", volume/media keys, screenshot, show desktop, lock, copy/paste/undo/save, tab/window shortcuts, time/date, plus filler stripping ("can you ... for me please"). 117/117 tests pass.
- **Wake word restores hidden companion (TD-022)** — if the companion is hidden to the tray (right-click > Hide companion, tray > Hide companion, or close) or minimized, saying the configured wake phrase shows and raises it again. Voice keeps running while hidden. "Exit companion" fully quits the app, so voice is off until the app is started again. Fixed missing `listening_ended` bridge signal that crashed `ChatPanel` construction on launch; app relaunched and running.
- **Voice gate fix (TD-026)** — wake loop no longer drops quiet/medium speech; only RMS < 0.004 is skipped. Live log confirms transcripts are produced; every wake transcript, mic level (30 s) and no-audio warning are logged. Strict wake matcher kept, plus "Hey, Sup!"/"Payshub" variants. Real-mic wake check pending.
- **GPU voice fix (TD-025)** — added optional NVIDIA cuBLAS/cuDNN pip packages and a startup helper that adds their DLL folders to PATH. Whisper `base.en` now runs on CUDA/float16 for both wake and commands (~0.05 s per 2 s wake window). Wake window 2.0 s, stride 0.35 s, strict "hey + shubh" matcher kept. Synthetic check: base.en recognised all tested "Hey Shubh" phrases; silence and noise did not wake. Live log: base.en CUDA loaded, no false wake in 30 s. Real-mic check pending.
- **Voice reliability fixes (TD-024)** — removed the wake prompt that made Whisper hallucinate "Hey Shubh." on noise (this caused endless random listening and speaking). Wake matching is now strict: clear hey word + shubh-like name, no fuzzy fallback. The wake window is reused for one-breath commands; silence is never transcribed; cooldown after speech is longer. Automation opens installed apps by Start Menu/registry lookup, opens folders by simple name, and accepts bare site names like "youtube". 119/119 tests pass; fake-mic capture and routing checks pass. Real-mic test pending.
- **Voice reliability fixes (TD-023)** — wake detection and command capture now share one open mic stream (the old second stream produced empty transcripts). Wake phrase now needs "hey" before the name, like Alexa. Command STT uses `base.en` with a command prompt, VAD and repeat cleanup; automation strips "Hey," / "Let's" and accepts YouTube aliases. Typed chat messages no longer show the listening state or aura. 117/117 tests pass; simulated wake→capture test passed; one app instance is running.
- **Stability fixes (Phase 13)** — Piper TTS loads and speaks again with piper-tts 1.9.3 (`download_voice` + `PiperVoice.load` + `synthesize()`); character framing improved (scale 0.95, camera z=10.5); GPU antialiasing set to Medium; `ai.keep_alive` config (default 5m) passed to Ollama; TTS voice downloaded to `data/piper_models/`. Verified by running the app and checking a desktop screenshot: character visible and larger, log clean with Piper loaded.
- **Behaviour engine (Phase 12)** — greets on start, moods (neutral/happy/curious/concerned), never sleeps or sits, reacts to app activity (happy for media/games, curious for work apps, quiet for calls), celebrates completed tasks, and sends break reminders after 60 min of active work. All features are configurable under `behaviour.*`.
- **Computer automation (Phase 11)** — launches apps by name, handles explicit close commands, searches local files, opens/creates folders, opens projects, opens URLs, fills web forms (submit needs confirmation), types text and clicks mouse after confirmation, safe calculator, simple reminders. Confirmation flow works with `yes`/`no` replies in chat. Menu items "Open application" and "Search files".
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

Continue Phase 13 reliability work:
1. Have the user test “Hey Beats” and a wake-plus-command utterance in one breath; inspect the wake transcript and Whisper confidence before considering further tuning.
2. Get desktop acceptance that the Beats octopus and its aura/status badge are visible at the requested compact size and remain near the bottom during listening and speaking.
3. Verify the user's real microphone produces exactly one distinct start and stop cue per capture, and that thinking/searching feedback is visible during a delayed request.
4. Verify a named Spotify track actually starts; when lookup fails, the current fallback only opens search and requires the user to choose a result.
5. Verify the graceful app-close request on a harmless real window and confirm an unsaved document's save prompt is preserved.

Do not report visual acceptance, real-microphone activation, Spotify playback, or safe unsaved-work handling as verified until each is tested. The GUI smoke window closes as intended, but the process does not exit because tray mode disables quit-on-last-window.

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
│   ├── character_view.py                    QPainter/SVG Beats renderer + animation/drag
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
├── tests/test_foundation.py                 161 tests (Phases 1-13 + TD-035/036/037/038/039, all pass)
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
2. Continue the active Phase 13 reliability follow-up; get user approval before starting unrelated work.
3. Check new dependency wheels for Python 3.14 before installing.
4. Run `& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v` before and after every change. All 157 must still pass.
5. Never commit `data/`, `logs/`, `*.db`, `*.sqlite`, API keys, or screenshots.
6. Update `HANDOFF.md`, `TECHNICAL_DECISIONS.md`, and `USER_PROMPTS.md` before finishing any task.
7. Commit with explicit paths — never `git add .`.
8. Push to `origin/main` after every completed task.

---

## Known Issues / Limitations

| Issue | Severity | Notes |
|---|---|---|
| Visible Beats character is not 3D | Known PRD deviation | User explicitly chose the new octopus design; do not revert it without approval. |
| Piper TTS voice model downloads on first TTS use | Info | ~65 MB to `data/piper_models/`. |
| Whisper `tiny` model downloads on first STT use | Info | ~75 MB to HuggingFace cache. |
| GUI smoke mode does not exit after closing its test window | Info | `setQuitOnLastWindowClosed(False)` is required for tray operation; smoke logs startup/close but the process needs explicit termination. |
| No memory management UI | Low | Phase 12 or chat panel addition. |
| moondream sometimes returns empty text | Info | Module retries once with simpler prompt. |
| DDG HTML parsing can break on markup changes | Info | Config allows another search URL. |
| Automation GUI menu/dialogs not visually checked | Low | Unit tests + live checks only. |
| Behaviour engine GUI animation wiring not visually checked | Low | State/expression changes use a thread-safe signal bridge. |
| Long-running soak test not measured | Info | Unit stability runs only (300 behaviour ticks, 150 memory rows). |
| Mouse gaze is a simple body-yaw/pitch, not eye tracking | Low | Added in TD-019; uses `lookYaw`/`lookPitch`. |
| Real microphone wake behavior has not been acceptance-tested | High | TD-032 logs the exact matched transcript and Whisper segment scores; capture still needs user testing. |
| Spotify may open search instead of playing | High | Direct track lookup is best-effort; fallback requires the user to select a result. |
| Graceful app-close UI behavior is not live-tested | Medium | Unit tests verify targeted `WM_CLOSE` requests and no process termination; check real save prompts before release. |
