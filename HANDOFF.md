# HANDOFF

**Last updated:** After Phase 9 completion — Screen Awareness
**Next agent starts here:** Phase 10 — Online Intelligence (wait for user approval first per PRD/AGENT_INSTRUCTIONS §5)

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
| 10 | Online Intelligence | 🔲 Next |
| 11 | Computer Automation | 🔲 Pending |
| 12 | Behaviour Engine | 🔲 Pending |
| 13 | Optimisation & Stability | 🔲 Pending |

---

## What Works Right Now

Running `& '.\\.venv\\Scripts\\python.exe' main.py` launches a fully working app:

- **3D character** on the desktop — transparent overlay, always-on-top, draggable, resizable corner grip.
- **System tray** — hide/show, open chat, exit.
- **Right-click context menu** — character states, expressions, always-on-top, Start with Windows, **Analyse screen**, **Screen awareness toggle**, **Pause screen awareness**, hide, exit.
- **AI chat panel** — text conversation via `qwen2.5:3b` through Ollama. Opens from tray or right-click "Open chat".
- **Voice** — "hey shubh" wake word (Whisper rolling window, fuzzy match). Push-to-talk mic button. TTS toggle (piper-tts).
- **Memory** — SQLite at `data/memory.db`. Saves conversations. Pinned facts injected into prompts.
- **App awareness** — polls foreground window every 2 s; 13 categories; injects app context; character state reactions.
- **Screen awareness (Phase 9)** — captures screen on demand with `mss` (fallback `PIL.ImageGrab`), sends base64 JPEG to local Ollama vision model `moondream:latest` (1.7 GB, fits beside qwen2.5:3b on 6 GB VRAM). Trigger from context menu "Analyse screen", chat 📸 button, or phrases like "what's on my screen?". Screenshots stay in memory only. Privacy: off by default for periodic analysis, pause toggle, private-app exclusions (`privacy.excluded_apps` blocks capture for matching foreground process). Status shown in chat header (`screen: on/off/paused`). Periodic analysis configurable via `screen_awareness.periodic_analysis` (default `false`) and `screen_awareness.interval_sec` (default 60).

---

## Phase 9 — Implementation Summary

**Files created:**
- `src/companion/modules/screen_awareness.py`
  - `capture_screen(monitor=1, quality=70, max_width=1280)` → base64 JPEG (mss → PIL.ImageGrab fallback, downscale, in-memory only).
  - `select_vision_model(available, preferred)` → prefers `moondream`, then `llava` variants.
  - `ScreenAwareness(config, app_awareness)` — enable/pause/excluded-app controls; `analyse(question, callback, force)` runs in a daemon thread against Ollama `/api/generate` with `images` field; retries once with a simpler prompt if the model returns empty; optional periodic loop (default OFF); callbacks `on_analysis` and `on_periodic_analysis`.

**Files modified:**
- `config/default_config.json` — added `screen_awareness.*` block (`vision_model`, `periodic_analysis`, `interval_sec`, `jpeg_quality`).
- `requirements.txt` — added `mss>=10.0,<11.0`, `pillow>=10.0,<14.0`.
- `src/companion/chat_panel.py` — `screen` parameter; 📸 button; status label; phrase routing for screen questions; `analyse_screen()`; `show_screen_result()`; `_on_screen_result`.
- `src/companion/app.py` — creates/starts/stops `ScreenAwareness`; passes it to `ChatPanel`; wires `on_periodic_analysis`; adds context-menu items "Analyse screen", "Screen awareness" (toggle), "Pause screen awareness".
- `tests/test_foundation.py` — added `TestPhase9ScreenAwareness` (9 tests, includes real capture JPEG check; skips if no desktop).

**Dependencies added:**
- `mss==10.2.0` (MIT) — fast screen capture.
- `pillow==13.0.0` (MIT-CMU) — JPEG encoding/resize.
- Vision model pulled: `moondream:latest` (1.7 GB) via Ollama.

**Testing:**
- `unittest discover -s tests`: 60/60 pass.
- Live end-to-end check: captured real screen, `moondream:latest` returned a description of a code editor window. Note: moondream occasionally returns an empty response for some phrasings; the module retries once with a simple prompt and that succeeded.

**Known limitations (Phase 9):**
- `llava:7b` was not pulled; `moondream` chosen for 6 GB VRAM safety.
- Periodic analysis default OFF per PRD §7.5.
- Screen analysis result is shown in chat; it is not persisted into memory DB yet.

---

## Exact Next Task — Phase 10: Online Intelligence

### PRD objectives (§16 Phase 10)
1. Detect internet availability.
2. Integrate web search.
3. Integrate browser automation.
4. Collect information.
5. Summarise search results.
6. Provide source references.

### Notes for next agent
- Preferred stack: Playwright (free, open-source) + a free search source (e.g. DuckDuckGo HTML). Check Playwright wheel for Python 3.14 before installing.
- Must degrade honestly when offline (PRD §6).
- Privacy: never send screenshots externally; explicit confirmations for external actions.
- Ask for user approval before starting Phase 10 (phase gate rule).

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
│   ├── app.py                               Main window, tray, Phase 4-9 wiring
│   ├── character_view.py                    Qt Quick 3D widget + drag
│   ├── chat_panel.py                        Chat UI (mic, TTS, screen analysis)
│   ├── config.py                            Config load/save/merge
│   ├── errors.py                            Exception hook
│   ├── logging_setup.py                     Rotating file + console logging
│   ├── ui/…                                 QML scene + Balsam assets
│   └── modules/
│       ├── ai_brain.py                      Ollama client, model selection, context
│       ├── app_awareness.py                 Foreground app detection (Phase 8)
│       ├── memory_engine.py                 SQLite memory store (Phase 7)
│       ├── screen_awareness.py              Screen capture + vision (Phase 9)
│       └── voice_engine.py                  Wake word + STT + TTS (Phase 6)
├── tests/test_foundation.py                 60 tests (Phases 1-9, all pass)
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
| requests | 2.34.2 | HTTP (pre-existing) |

---

## Rules for the Next Agent

1. Read `PRD.md`, `AGENT_INSTRUCTIONS.md`, `TECHNICAL_DECISIONS.md`, and `USER_PROMPTS.md` before writing any code.
2. Wait for user approval, then start Phase 10 — Online Intelligence. Do not skip phases.
3. Check new dependency wheels for Python 3.14 before installing.
4. Run `& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v` before and after every change. All 60 must still pass.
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
| moondream sometimes returns empty text | Info | Module retries once with a simpler prompt. |
