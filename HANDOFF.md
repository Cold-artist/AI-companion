# HANDOFF

## Project Status

- Phase 1 — Project Foundation: **complete**.
- Phase 2 — Character Integration: **complete**.
- Phase 3 — Character Animations: **complete**.
- Phase 4 — Desktop Integration: **complete**.
- Phase 5 — Local AI: **complete**. Ollama + qwen2.5:3b confirmed working.
- Phase 6 — Voice System: **complete**. Wake phrase changed to "hey shubh" (Whisper-based, no training needed). STT + TTS wired.
- Phase 7 — Memory System: **complete**. SQLite persistent memory, conversation history, pinned facts injected into AI prompts. Awaiting user approval before Phase 8.

## Last Completed Task

**Phase 7 — Memory System + "hey shubh" wake word.**

### "hey shubh" wake word (Phase 6 update)
- Dropped openwakeword (only had 6 pre-trained phrases, "hey shubh" not among them).
- Replaced with Whisper-based rolling-window detector: captures 2-second audio windows every 1 second, runs faster-whisper tiny, checks transcript for "hey shubh".
- Fuzzy matching via Levenshtein distance (tolerance 2) handles: "hey shub", "hey shuba", "hey sub".
- Phrase is config-driven: `voice.wake_phrase` in `config/default_config.json`.
- Same Whisper instance reused for both wake detection and full STT — no extra VRAM cost.

### Phase 7 — Memory System (`src/companion/modules/memory_engine.py`)
- **SQLite WAL-mode database** at `data/memory.db` (gitignored, never committed).
- **Two tables:**
  - `conversations` — per-session message log (role, content, timestamp, session_id)
  - `memory_items` — named facts with categories: `personal | project | task | preference | general`
- **Thread-safe:** single connection with `check_same_thread=False` + `threading.Lock`.
- **Context injection:** `get_context_for_prompt()` builds a formatted string of pinned facts + recent history, prepended to the AI system prompt every inference call.
- **Full CRUD:** `set_memory`, `get_memory`, `list_memory`, `delete_memory`, `clear_memory`, `pin_memory`.
- **Conversation management:** `add_message`, `get_conversation`, `clear_conversation`, `clear_all_conversations`, `get_all_sessions`.
- **AiBrain wired:** accepts `memory=` parameter; injects context and persists every exchange.
- **App wiring:** `MemoryEngine.start()` before `AiBrain.start()`; clean `stop()` via `app.aboutToQuit`.

## Validation

```
Ran 43 tests in 2.144s — OK  (no warnings)
```

New Phase 7 tests (all pass):
- `test_start_creates_db`, `test_add_and_get_message`, `test_clear_conversation`
- `test_set_and_get_memory`, `test_upsert_memory`, `test_delete_memory`
- `test_list_pinned_only`, `test_context_for_prompt_includes_pinned`
- `test_all_sessions`, `test_clear_all_memory`

## Current Implementation

| File | Purpose |
|---|---|
| `src/companion/modules/memory_engine.py` | SQLite memory store |
| `src/companion/modules/ai_brain.py` | Ollama inference + memory context injection |
| `src/companion/modules/voice_engine.py` | "hey shubh" wake word, STT, TTS |
| `src/companion/chat_panel.py` | Chat UI with mic button + TTS toggle |
| `src/companion/app.py` | Overlay, tray, Phase 4–7 wiring |
| `src/companion/ui/character_scene.qml` | 3D scene + all Phase 3 animations |
| `config/default_config.json` | ai.* + voice.* sections |
| `requirements.txt` | All Phase 1–6 packages |
| `tests/test_foundation.py` | 43 tests |

## Known Limitations

- Phase 3 model is low-poly procedural.
- Balsam component has a known visual-scale/geometry defect (TD-008).
- No memory management UI yet (view/edit/delete via UI is a Phase 7 completion item or Phase 12).
- Piper TTS voice model downloads on first TTS use (~65 MB to `data/piper_models/`).

## Next Task — Phase 8: Application Awareness

Phase 7 complete. Awaiting user approval before Phase 8.

**Phase 8 objectives (PRD §16, Phase 8):**
- Detect which application is currently active/focused on Windows.
- Identify common app categories (browser, code editor, PDF reader, etc.).
- React to application changes: set appropriate character behaviour/state.
- Inject app context into AI prompts so the companion gives contextual suggestions.

## Dependencies and Environment

- Python `.venv`: Python 3.14.0, PySide6 6.12.1, faster-whisper 1.2.1, sounddevice 0.5.6, piper-tts 1.9.3, openwakeword 0.6.0 (kept for future use), requests 2.34.2.
- Ollama running: `qwen2.5:3b` model confirmed working.
- Blender 5.3.1 installed.
- Remote: `https://github.com/Cold-artist/AI-companion.git`, branch `main`.
- Last commit: `c7618d9`.
