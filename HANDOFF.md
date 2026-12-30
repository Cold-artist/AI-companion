# HANDOFF

## Project Status

- Phase 1 — Project Foundation: **complete**.
- Phase 2 — Character Integration: **complete**.
- Phase 3 — Character Animations: **complete**.
- Phase 4 — Desktop Integration: **complete**.
- Phase 5 — Local AI: **complete**.
- Phase 6 — Voice System: **complete**. Wake phrase: "hey shubh" (Whisper-based).
- Phase 7 — Memory System: **complete**. SQLite persistent memory + context injection.
- Phase 8 — Application Awareness: **complete**. Foreground app detection, 13 categories, AI context injection, character state reactions. Awaiting user approval before Phase 9.

## Last Completed Task

**Phase 8 — Application Awareness** (`src/companion/modules/app_awareness.py`)

- Polls the foreground window every 2 seconds (configurable via `app_awareness.poll_interval_sec`).
- Uses `win32gui.GetForegroundWindow()` → `psutil.Process(pid).name()` to identify the active process.
- Classifies it into one of 13 categories: `code_editor | browser | document | spreadsheet | pdf | terminal | file_manager | media | game | communication | settings | idle | other`.
- Covers 50+ common process names (VS Code, Chrome, Edge, Firefox, Brave, Excel, Word, Windows Terminal, Discord, Slack, Teams, VLC, Spotify, Steam, Explorer, etc.).
- Fires `on_app_changed(info)` callback when the foreground process changes.
- `get_context()` returns a 1–2 sentence string injected into every AI prompt.
- Character reacts: sitting for media/game; idle for coding/documents.
- `AiBrain.set_app_context()` stores the hint; it's appended to the system prompt on the next inference call.

## Validation

```
Ran 51 tests in 2.751s — OK
```

New Phase 8 tests (all pass):
- `test_imports_cleanly`, `test_classify_known_processes`, `test_classify_unknown_returns_other`
- `test_classify_empty_returns_idle`, `test_get_context_returns_string`
- `test_get_info_has_required_keys`, `test_on_app_changed_fires`
- `test_set_app_context_updates_brain`

## Current Implementation

| File | Purpose |
|---|---|
| `src/companion/modules/app_awareness.py` | Foreground app detection + categorisation |
| `src/companion/modules/memory_engine.py` | SQLite memory store |
| `src/companion/modules/ai_brain.py` | Ollama inference + memory + app context |
| `src/companion/modules/voice_engine.py` | "hey shubh" wake word, STT, TTS |
| `src/companion/chat_panel.py` | Chat UI |
| `src/companion/app.py` | Overlay, tray, Phase 4–8 wiring |
| `config/default_config.json` | ai.* + voice.* sections |
| `requirements.txt` | All Phase 1–8 packages |
| `tests/test_foundation.py` | 51 tests |

## Next Task — Phase 9: Screen Awareness

Phase 8 complete. Awaiting user approval before Phase 9.

**Phase 9 objectives (PRD §16, Phase 9):**
- Capture the screen on demand (manual trigger from context menu).
- Integrate a local vision model to understand screen content.
- Implement periodic analysis (configurable frequency, default: off).
- Add privacy controls: pause monitoring, exclude private apps.

**Key pre-work for Phase 9:** Check whether a local vision model (e.g. `llava` via Ollama) fits in the available VRAM alongside `qwen2.5:3b`. If not, unload/reload strategy needed.

## Dependencies

- Python `.venv`: PySide6 6.12.1, faster-whisper 1.2.1, sounddevice 0.5.6, piper-tts 1.9.3, openwakeword 0.6.0, requests 2.34.2, **psutil 7.2.2**, **pywin32 312**.
- Ollama running: `qwen2.5:3b` confirmed working.
- Remote: `https://github.com/Cold-artist/AI-companion.git`, branch `main`.
