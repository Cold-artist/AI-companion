# HANDOFF

## Project Status

- Phase 1 — Project Foundation: **complete**.
- Phase 2 — Character Integration: **complete**.
- Phase 3 — Character Animations: **complete**.
- Phase 4 — Desktop Integration: **complete**.
- Phase 5 — Local AI: **complete**. AI brain + chat panel implemented and tested. Awaiting user approval before Phase 6.

## Last Completed Task

Implemented Phase 5 — Local AI:

1. **`src/companion/modules/ai_brain.py`** — `AiBrain` class:
   - Detects Ollama on `http://127.0.0.1:11434` at startup (background thread).
   - Auto-selects the best available local model from a priority list.
   - Maintains multi-turn conversation context (capped at 20 messages).
   - Runs inference in a daemon background thread — Qt UI never blocks.
   - Degrades gracefully when Ollama is offline: returns a clear error message.

2. **`src/companion/chat_panel.py`** — `ChatPanel` widget:
   - Standalone `QWidget` chat window (separate from the transparent overlay).
   - Colour-coded message bubbles (blue = user, dark = assistant, red = error).
   - `_ResponseBridge` QObject+Signal ensures thread-safe UI updates.
   - Shows model status, thinking indicator, and clear conversation button.
   - Emits `animation_state_changed` signal to drive character state.
   - Closes to hide (session history preserved until app exits).

3. **`src/companion/app.py`** — wired:
   - `AiBrain` started on app launch; `ChatPanel` created and connected.
   - Right-click context menu and tray now have "Open chat" at the top.
   - Character switches to `listening` when user sends a message, `talking` when response arrives.

## Validation

```
Ran 19 tests in 5.939s — OK
```

New Phase 5 tests (all pass):
- `test_imports_cleanly`
- `test_initial_status_is_idle`
- `test_clear_context`
- `test_select_model_picks_preferred`
- `test_select_model_falls_back_to_first`
- `test_select_model_empty_returns_none`
- `test_offline_callback_when_not_running`
- `test_context_trimming`

## Current Implementation

| File | Purpose |
|---|---|
| `src/companion/modules/ai_brain.py` | Ollama client, model selection, conversation engine |
| `src/companion/chat_panel.py` | Chat UI widget |
| `src/companion/app.py` | Overlay, tray, Phase 4+5 wiring |
| `src/companion/character_view.py` | Qt Quick 3D drag widget |
| `src/companion/ui/character_scene.qml` | 3D scene + all Phase 3 animations |
| `tests/test_foundation.py` | 19 tests (Phase 1 + 4 + 5) |

## Ollama Setup Required

Ollama is **not installed** on this machine. AI chat features will show an offline message until the user:

1. Downloads and installs Ollama from https://ollama.com (free, Windows installer).
2. Pulls a model: `ollama pull qwen2.5:3b` (recommended — ~2 GB, fast on the RTX 3050).
   Other options: `ollama pull qwen3:4b`, `ollama pull llama3.2:3b`, `ollama pull gemma3:4b`.
3. The app auto-detects the model on next launch (or immediately if already running).

All other features (overlay, character, animations, tray) work without Ollama.

## Known Limitations

- Phase 3 model is a low-poly procedural reconstruction. Sitting/sleeping are stylised.
- Balsam component has a known visual-scale/geometry defect (TD-008).
- Ollama not yet installed — AI chat offline until installed (expected; documented).

## Next Task — Phase 6: Voice System

Phase 5 complete. Awaiting user approval before starting Phase 6.

**Phase 6 objectives (PRD §16, Phase 6):**
- Wake-word detection (local, offline).
- Speech recognition (Whisper).
- Text-to-speech (Piper or suitable alternative).
- Synchronise talking animations with TTS output.
- Voice interruption.

**Key pre-work for Phase 6:** Verify Python 3.14 wheel availability for `faster-whisper` and Piper before installing. If wheels are unavailable for 3.14, propose installing Python 3.11/3.12.

## Dependencies and Environment

- Python `.venv`: Python 3.14.0, `PySide6-Essentials==6.12.1`, `PySide6-Addons==6.12.1`, `shiboken6==6.12.1`, `requests==2.34.2` (pre-existing).
- No new packages added in Phase 5 (stdlib `urllib` used for Ollama HTTP calls).
- Blender 5.3.1: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
- Remote: `https://github.com/Cold-artist/AI-companion.git`, branch `main`.

## Project Rules

- `PRD.md` is the product source of truth.
- `AGENT_INSTRUCTIONS.md` requires one phase/task at a time, honest testing, and handoff updates. Wait for approval after a major phase.
- `USER_PROMPTS.md` is the chronological user instruction record.
- `TECHNICAL_DECISIONS.md` records all architectural decisions.
