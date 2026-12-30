# HANDOFF

## Project Status

- Phase 1 — Project Foundation: **complete**.
- Phase 2 — Character Integration: **complete**.
- Phase 3 — Character Animations: **complete**.
- Phase 4 — Desktop Integration: **complete**.
- Phase 5 — Local AI: **complete**. Ollama installed, `qwen2.5:3b` pulled and confirmed working. AI brain live-tested end-to-end.
- Phase 6 — Voice System: **complete**. Wake-word (openwakeword), STT (faster-whisper tiny), TTS (piper-tts ryan-medium) all installed and wired. Awaiting user approval before Phase 7.

## Last Completed Task

**Ollama install + model selection + Phase 6 Voice System.**

### Ollama & Model
- Ollama installed to `C:\Users\shubh\AppData\Local\Programs\Ollama\ollama.exe`.
- Model pulled: `qwen2.5:3b` (1.9 GB, runs fully on RTX 3050 GPU, ~2 GB VRAM).
- Chosen as the permanent default because it fits entirely in GPU VRAM, responds in <2 s on the hardware, and never hits context limits for everyday assistant tasks.
- End-to-end test confirmed: `AiBrain` → `qwen2.5:3b` → response in one shot.

### Voice System (`src/companion/modules/voice_engine.py`)
- **Wake-word:** openwakeword with built-in `hey_jarvis` model (no training, no download).
  Runs in a background thread on the mic stream; triggers `start_listening()` automatically.
- **STT:** faster-whisper `tiny` model, CUDA/int8 (RTX 3050 — ~200 MB VRAM).
  Falls back to CPU/int8 if CUDA unavailable. VAD filter removes silence automatically.
- **TTS:** piper-tts `en_US-ryan-medium` voice. Renders to in-memory PCM via `io.BytesIO`, plays via `sounddevice` — no temp file needed. Model auto-downloaded to `data/piper_models/` on first use.
- All three subsystems run in daemon threads; none block the Qt event loop.
- Each subsystem fails independently — a TTS load failure does not break STT.

### Chat Panel updates (`src/companion/chat_panel.py`)
- Accepts an optional `VoiceEngine` parameter.
- 🎤 mic button (push-to-talk): calls `voice.start_listening()`.
- 🔊 TTS toggle: enables/disables speaking AI responses aloud.
- Voice callbacks wired via `_ResponseBridge` signals (thread-safe).
- Character animation: `idle → listening → talking → idle` driven by voice events.

### App wiring (`src/companion/app.py`)
- `VoiceEngine` started alongside `AiBrain`.
- Wake-word detection starts 5 s after app launch (gives models time to load).
- `voice.stop()` called on app quit.

## Validation

```
Ran 28 tests in 3.368s — OK
```

New Phase 6 tests (all pass):
- `test_imports_cleanly`, `test_initial_state`, `test_speak_empty_string_is_noop`
- `test_speak_queues_text`, `test_stop_sends_sentinel`
- `test_faster_whisper_importable`, `test_sounddevice_importable`
- `test_piper_importable`, `test_openwakeword_importable`

Live end-to-end test: `AiBrain` with real `qwen2.5:3b` replied correctly in <2 s.

## Current Implementation

| File | Purpose |
|---|---|
| `src/companion/modules/ai_brain.py` | Ollama client, model selection, conversation engine |
| `src/companion/modules/voice_engine.py` | Wake-word, STT, TTS |
| `src/companion/chat_panel.py` | Chat UI with mic button and TTS toggle |
| `src/companion/app.py` | Overlay, tray, Phase 4+5+6 wiring |
| `src/companion/character_view.py` | Qt Quick 3D drag widget |
| `src/companion/ui/character_scene.qml` | 3D scene + all Phase 3 animations |
| `config/default_config.json` | Added `ai.*` section with model/inference config |
| `requirements.txt` | Updated with Phase 6 packages |
| `tests/test_foundation.py` | 28 tests (all phases) |

## Runtime Notes

- Ollama must be running for AI chat to work. It auto-starts with Windows if set up as a service, or starts when the companion launches (the companion calls the API; Ollama serves it).
- Piper TTS voice model (`en_US-ryan-medium`) downloads on first TTS use to `data/piper_models/` (~65 MB). The directory is gitignored.
- Whisper `tiny` model downloads on first STT use to the HuggingFace cache (~75 MB).
- Wake word is `hey jarvis` (say it clearly near the mic).

## Known Limitations

- Phase 3 model is low-poly procedural. Sitting/sleeping are stylised.
- Balsam component has a known visual-scale/geometry defect (TD-008).
- Wake-word `hey_jarvis` is a placeholder built-in. A custom "hey buddy" or "hey shubh" model requires training data (future phase / post-Phase 13).
- TTS voice is English only; language switching is a future feature.

## Next Task — Phase 7: Memory System

Phase 6 complete. Awaiting user approval before Phase 7.

**Phase 7 objectives (PRD §16, Phase 7):**
- Integrate SQLite for persistent memory.
- Store conversation history across sessions.
- Implement personal/project/task memory categories.
- Implement memory retrieval for context injection.
- Implement memory management UI (view, edit, delete, clear).

## Dependencies and Environment

- Python `.venv`: Python 3.14.0, PySide6 6.12.1 (Essentials+Addons), `requests==2.34.2`, `faster-whisper==1.2.1`, `sounddevice==0.5.6`, `piper-tts==1.9.3`, `openwakeword==0.6.0` (and their transitive deps).
- Ollama: `C:\Users\shubh\AppData\Local\Programs\Ollama\ollama.exe` — running.
- Model: `qwen2.5:3b` (1.9 GB, pulled and confirmed working).
- Blender 5.3.1: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
- Remote: `https://github.com/Cold-artist/AI-companion.git`, branch `main`.

## Project Rules

- `PRD.md` is the product source of truth.
- `AGENT_INSTRUCTIONS.md` requires one phase/task at a time, honest testing, and handoff updates. Wait for approval after a major phase.
- `USER_PROMPTS.md` is the chronological user instruction record.
- `TECHNICAL_DECISIONS.md` records all architectural decisions.
