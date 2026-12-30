# HANDOFF

**Last updated:** After Phase 8 completion — commit `c59c135`
**Next agent starts here:** Phase 9 — Screen Awareness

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
| 9 | Screen Awareness | 🔲 Next |
| 10 | Online Intelligence | 🔲 Pending |
| 11 | Computer Automation | 🔲 Pending |
| 12 | Behaviour Engine | 🔲 Pending |
| 13 | Optimisation & Stability | 🔲 Pending |

---

## What Works Right Now

Running `& '.\.venv\Scripts\python.exe' main.py` launches a fully working app:

- **3D character** on the desktop — transparent overlay, always-on-top, draggable, resizable corner grip.
- **System tray** — hide/show, open chat, exit.
- **Right-click context menu** — character states (idle/walking/sitting/sleeping/waking/listening/talking), facial expressions, always-on-top toggle, Start with Windows toggle, hide, exit.
- **AI chat panel** — full text conversation via `qwen2.5:3b` through Ollama. Opens from tray or right-click "Open chat".
- **Voice** — "hey shubh" wake word (Whisper-based rolling window, fuzzy match). Push-to-talk mic button in chat panel. TTS toggle (piper-tts `en_US-ryan-medium`).
- **Memory** — SQLite at `data/memory.db`. Saves every conversation. Pinned facts injected into AI prompts. Persists across restarts.
- **App awareness** — polls foreground window every 2 s. Detects 13 categories (code editor, browser, terminal, media, game, etc.). Injects app context into AI prompts. Character auto-switches state for media/game.

---

## Exact Next Task — Phase 9: Screen Awareness

### PRD objectives (§16 Phase 9)
1. Screen capture on demand (manual trigger from context menu / chat command).
2. Integrate a local vision model to understand screen content.
3. Periodic analysis (configurable frequency; default OFF per PRD §7.5).
4. Privacy controls: pause monitoring, exclude private apps.

### Implementation plan for Phase 9

**Step 1 — Screenshot capture utility**
- `src/companion/modules/screen_awareness.py`
- Use `mss` (zero-budget, MIT) for fast screen capture — verify Python 3.14 wheel first.
- Fallback: `PIL.ImageGrab` from Pillow (already likely available via faster-whisper transitive deps — check first).
- Capture primary monitor or specific window; store in memory as `PIL.Image`, never to disk unless user explicitly saves.

**Step 2 — Local vision model**
- Use `llava` via Ollama (`ollama pull llava:7b` or `llava:13b`).
- **VRAM constraint:** RTX 3050 has 6 GB. `qwen2.5:3b` uses ~2 GB. `llava:7b` needs ~4 GB. **Total ~6 GB — just fits if no other GPU process is running.** Must unload `qwen2.5:3b` before loading llava, or use Ollama's keep_alive=0 to let it unload automatically.
- Alternative if VRAM is tight: use Ollama's `moondream` model (~1.8 GB) — less capable but always fits alongside qwen2.5:3b.
- Decision: attempt `llava:7b`; fall back to `moondream` if OOM.
- Send image as base64 in Ollama `/api/generate` with `images` field.

**Step 3 — Wire into chat and context menu**
- Add "Analyse screen" to the right-click context menu.
- Add "What's on my screen?" as a recognized phrase in AI routing.
- Result fed back to `AiBrain` as a user message.

**Step 4 — Privacy controls**
- `privacy.screen_awareness_enabled` already in `default_config.json` (currently `false`).
- Respect `privacy.excluded_apps` list — do not capture when foreground app is in that list.
- Show visible status in chat panel status bar.

### Recommended approach (confirmed working pattern)
```python
# In screen_awareness.py
import mss, base64
from PIL import Image
import io

def capture_screen() -> str:
    """Capture primary monitor, return base64-encoded JPEG string."""
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        raw = sct.grab(monitor)
        img = Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=70)
    return base64.b64encode(buf.getvalue()).decode()

# In ai_brain.py — add analyse_screen() method
def analyse_screen(self, base64_img: str, question: str, callback):
    # POST to /api/generate with model="llava:7b", prompt=question, images=[base64_img]
    ...
```

---

## File Map

```
AI companion/
├── main.py                                  Entry point (--smoke-test, --no-gui)
├── PRD.md                                   Product spec (source of truth)
├── HANDOFF.md                               This file
├── TECHNICAL_DECISIONS.md                   Architecture decisions log
├── AGENT_INSTRUCTIONS.md                    Rules every agent must follow
├── USER_PROMPTS.md                          Chronological user instructions
├── requirements.txt                         All pip dependencies
├── config/
│   └── default_config.json                  Default config (ai.*, voice.*, privacy.*)
├── assets/
│   └── character/
│       ├── reference/ai companion shubh.jpg  Official character reference
│       ├── shubh_companion.glb               Blender-exported 3D model
│       └── create_character.py              Blender generation script
├── src/companion/
│   ├── __init__.py                          APP_NAME, APP_VERSION
│   ├── app.py                               Main window, tray, Phase 4-8 wiring
│   ├── character_view.py                    Qt Quick 3D widget + drag
│   ├── chat_panel.py                        Chat UI (mic button, TTS toggle)
│   ├── config.py                            Config load/save/merge
│   ├── errors.py                            Exception hook
│   ├── logging_setup.py                     Rotating file + console logging
│   ├── ui/
│   │   ├── character_scene.qml              3D scene + all animations/expressions
│   │   └── character_asset/
│   │       ├── Shubh_companion.qml          Balsam-generated QML component
│   │       └── meshes/                      60 .mesh files from Balsam
│   └── modules/
│       ├── __init__.py
│       ├── ai_brain.py                      Ollama client, model selection, context
│       ├── app_awareness.py                 Foreground app detection (Phase 8)
│       ├── memory_engine.py                 SQLite memory store (Phase 7)
│       └── voice_engine.py                  Wake word + STT + TTS (Phase 6)
├── tests/
│   └── test_foundation.py                   51 tests (Phases 1-8, all pass)
└── data/                                    GITIGNORED — runtime data
    ├── memory.db                            SQLite memory database
    ├── config.json                          User config overrides
    └── piper_models/                        Piper TTS voice model cache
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
| Active model | `qwen2.5:3b` (1.9 GB, RTX 3050, ~2 GB VRAM, confirmed working) |
| GPU | NVIDIA RTX 3050 6 GB Laptop — 6144 MiB, driver 537.53 |
| RAM | 15.7 GB |
| Blender | 5.3.1 at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` |
| Git remote | `https://github.com/Cold-artist/AI-companion.git` branch `main` |
| Last commit | `c59c135` |

## Key Installed Packages

| Package | Version | Purpose |
|---|---|---|
| PySide6-Essentials | 6.12.1 | Qt GUI framework |
| PySide6-Addons | 6.12.1 | Qt Quick 3D |
| faster-whisper | 1.2.1 | STT + wake word |
| sounddevice | 0.5.6 | Mic + speaker I/O |
| piper-tts | 1.9.3 | Text-to-speech |
| openwakeword | 0.6.0 | Kept for future custom models |
| psutil | 7.2.2 | Process name lookup |
| pywin32 | 312 | Foreground window detection |
| requests | 2.34.2 | HTTP (pre-existing) |

---

## Rules for the Next Agent

1. Read `PRD.md`, `AGENT_INSTRUCTIONS.md`, `TECHNICAL_DECISIONS.md`, and `USER_PROMPTS.md` before writing any code.
2. Start Phase 9 — Screen Awareness. Do not skip to Phase 10.
3. Check `mss` and `Pillow` wheel availability for Python 3.14 before installing.
4. Check whether `llava:7b` fits alongside `qwen2.5:3b` in 6 GB VRAM before pulling. If not, use `moondream`.
5. Run `& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v` before and after every change. All 51 must still pass.
6. Never commit `data/`, `logs/`, `*.db`, `*.sqlite`, API keys, or screenshots.
7. Update this `HANDOFF.md`, `TECHNICAL_DECISIONS.md`, and `USER_PROMPTS.md` before finishing any task.
8. Commit with explicit paths — never `git add .`.
9. Push to `origin/main` after every completed task.

---

## Known Issues / Limitations

| Issue | Severity | Notes |
|---|---|---|
| Balsam component has visual-scale/geometry defect | Low | App defaults to Balsam path; character visible but proportions slightly off. Fix in Phase 13. |
| Phase 3 model is low-poly procedural | Low | Not an exact likeness. Acceptable for now. |
| Piper TTS voice model downloads on first TTS use | Info | ~65 MB to `data/piper_models/`. Normal behaviour. |
| Whisper `tiny` model downloads on first STT use | Info | ~75 MB to HuggingFace cache. Normal behaviour. |
| Full GUI smoke test stalls headlessly | Info | Qt Quick 3D render thread needs real GPU display. `--no-gui` test works fine. |
| No memory management UI | Low | Memory is saved and injected but user can't view/edit it in a UI yet. Phase 12 or add to chat panel. |
