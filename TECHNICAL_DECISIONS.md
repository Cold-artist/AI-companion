# TECHNICAL DECISIONS

Permanent record of architectural decisions, environment findings, dependencies, and constraints.

---

## TD-001 — Isolated Project Git Repository
- **Date:** 2026-12-29
- **Decision:** Initialized a dedicated Git repository inside `c:\Users\shubh\Documents\AI companion` with a `.gitignore` covering Python caches, virtual environments, runtime `data/` and `logs/`, SQLite databases, `.env`, and large local model files.
- **Reason:** Running `git status` initially detected an uninitialized parent repository at `C:\Users\shubh\.git`. An isolated project repository prevents accidentally tracking unrelated user home directory files.
- **Alternatives Considered:** Using the parent `C:\Users\shubh\.git` (rejected — unsafe and pollutes project history).
- **Consequences:** All project commits stay self-contained inside the workspace.

---

## TD-002 — Preserving Official Character Reference in Original JPEG Format
- **Date:** 2026-12-29
- **Decision:** Saved the uploaded character reference verbatim as `assets/character/reference/ai companion shubh.jpg` (705,320 bytes, JPEG signature `FF D8 FF E0`).
- **Reason:** The PRD references `ai companion shubh.webp`, but the uploaded file arrived as a genuine JPEG. Preserving the exact bytes avoids lossy re-encoding or misleading file extensions, while leaving `PRD.md` unmodified.
- **Consequences:** Phase 2 should load `assets/character/reference/ai companion shubh.jpg` (or convert to `.webp` only if the user explicitly requests it). Note that the faint bottom-right sparkle watermark is from image generation and must be excluded from the 3D model.

---

## TD-003 — Verified Development Environment & Hardware Baseline
- **Date:** 2026-12-29
- **Environment Findings (inside sandbox):**
  - **GPU:** `NVIDIA GeForce RTX 3050 6GB Laptop GPU`, `6144 MiB`, driver `537.53` (verified via `nvidia-smi`).
  - **RAM / CPU:** PRD specifies 16 GB RAM and Intel Core i5 13th Gen. (`Get-CimInstance` was blocked by sandbox CIM permissions; should be re-verified outside sandbox if exact model/speed is needed later.)
  - **Python:** `C:\Users\shubh\AppData\Local\Python\bin\python.exe` → **Python 3.14.0** with `pip 25.3` and `venv` module available.
  - **Windows Store alias:** `C:\Users\shubh\AppData\Local\Microsoft\WindowsApps\python.exe` and `py.exe` failed to execute inside sandbox.
  - **Anaconda:** `C:\Users\shubh\anaconda3\python.exe` returned Access Denied inside sandbox (outside workspace).
  - **Node.js:** `v24.15.0` (available for potential future Three.js tooling/checks if chosen in Phase 2).
  - **Git:** `2.50.0.windows.2`.
  - **Ollama:** Not installed (not found in `PATH` or `C:\Users\shubh\AppData\Local\Programs\Ollama\ollama.exe`). Needed in Phase 5.
  - **Blender:** Not installed (not found in `PATH` or `C:\Program Files\Blender Foundation`). Needed in Phase 2/3 if local Blender modeling/rigging is used.
- **Key Risk Flag — Python 3.14 Compatibility:** Python 3.14.0 is the only accessible Python binary right now. Before installing PySide6 (Phase 1), audio/Whisper (Phase 6), or CV/automation libraries (Phases 8–11), wheel availability on Python 3.14 must be verified. If key packages lack Python 3.14 wheels, installing Python 3.11 or 3.12 (free, official python.org installer) should be proposed to the user before proceeding.
- **Dependencies Added:** None yet (no packages installed during project initialization).

---

## TD-004 — `PySide6-Essentials` Selected for Phase 1 GUI on Python 3.14.0
- **Date:** 2026-12-29
- **Decision:** Installed `PySide6-Essentials 6.12.1` (`shiboken6 6.12.1`) in `.venv` via `requirements.txt` (`PySide6-Essentials>=6.8,<7.0`).
- **Reason:**
  - Zero-budget compliant (LGPL v3, completely free, no API keys or subscriptions).
  - Ships `cp310-abi3-win_amd64` wheels that install and run natively on **Python 3.14.0** (resolves the Phase 1 PySide6 risk noted in `TD-003`).
  - Lightweight (~81.9 MB wheel) vs full `PySide6` meta-package, avoiding unnecessary QtWebEngine / multimedia bloat until actually needed.
- **Alternatives Considered:** Full `PySide6` package (deferred — can add `PySide6-Addons` in Phase 2 only if Three.js/QtWebEngine is chosen for 3D rendering); Tkinter (rejected — weaker overlay/transparency/Qt ecosystem alignment with PRD).
- **Consequences:** Future-phase packages (`faster-whisper`, audio, CV, automation) will still need individual Python 3.14 wheel checks when their phases begin.

---

## TD-005 — Phase 1 Foundation Architecture (Config, Logging, Errors, Entry Point)
- **Date:** 2026-12-29
- **Decision:** Kept Phase 1 strictly modular using Python standard library for core services:
  - `src/companion/config.py`: `config/default_config.json` defaults + deep-merged `data/config.json` user overrides, atomic writes (`.json.tmp` → replace), graceful fallback on corrupted JSON.
  - `src/companion/logging_setup.py`: rotating file handler (`logs/companion.log`, 2 MB × 3 backups) + console output, handler deduplication.
  - `src/companion/errors.py`: `sys.excepthook` logging unhandled exceptions cleanly with optional UI dialog callback.
  - `src/companion/app.py`: minimal PySide6 `FoundationWindow` with `--smoke-test` (`auto_close_ms`) support that avoids polluting `data/config.json`.
  - `src/companion/modules/`: empty reserved namespace for Phases 2–12 (no premature stubs).
- **Reason:** Keeps the core independently testable headless and ensures GUI failures never hide startup/config/log errors.
- **Dependencies Added:** `PySide6-Essentials==6.12.1`, `shiboken6==6.12.1`.

---

## TD-006 — Public GitHub Remote & Mandatory Pre-Push Secret Safety
- **Date:** 2026-12-29
- **Decision:** Connected `origin` to `https://github.com/Cold-artist/AI-companion.git` (Public, branch `main`) and hardened `.gitignore` to block all local data, databases (`*.db`, `*.sqlite*`), screenshots/captures/recordings, backups, `.env*`, credentials, keys/certs (`*.pem`, `*.key`, `*.pfx`, `*.p12`), `config/local*.json`, and `*api_key*` / `*apikey*` files.
- **Pre-Push Rule:** Before every `git push`, always stage explicit paths (never blind `git add .`), inspect `git status --short` / `git diff --cached`, and scan staged text files for API keys, tokens, private keys, and passwords.
- **Initial Audit Result:** 18 tracked files scanned — zero secrets, tokens, keys, or runtime data files found.
- **Consequences:** All future API keys (if any optional service is ever added), personal memory, logs, screenshots, and user configs must live in `.env` or `data/`/`logs/` (gitignored) and never be hardcoded.

---

## TD-007 — Phase 2 Native 3D Rendering Stack
- **Date:** 2026-12-30
- **Decision:** Use Blender for local character modeling/GLB export and Qt Quick 3D for native rendering inside the existing PySide6 desktop application.
- **Reason:** Qt Quick 3D is designed to combine Qt Quick UI and spatial content in one renderer, avoiding a separate embedded browser runtime. Blender is free and supports a local asset workflow. The user delegated the stack choice by asking to proceed with the project instructions and PRD.
- **Dependencies:** Add `PySide6-Addons` alongside `PySide6-Essentials`; both use the same version range. Installed `PySide6-Addons==6.12.1` in the isolated `.venv`.
- **Environment:** Blender 5.3.1 was installed through the approved Windows package manager and verified by running its background Python export. Qt Quick 3D imports successfully in the project Python 3.14 environment.
- **Validation:** The exported GLB was loaded with Qt Quick 3D `RuntimeLoader` (`loaded`) in a native render session with zero QML errors.
- **Consequences:** Blender remains the source asset workflow; GLB is the runtime interchange format. Phase 2 is complete, and animation work proceeds separately under Phase 3.

---

## TD-008 — Balsam QML Component Pipeline for Part-Level Animation
- **Date:** 2026-12-30
- **Decision:** Keep GLB as the editable interchange/source artifact, but use Qt's Balsam asset conditioning tool to generate a QML component and `.mesh` assets for part-level Phase 3 animation.
- **Reason:** Qt Quick 3D `RuntimeLoader` is suitable for runtime GLB loading but does not expose imported animation playback in its documented API. Balsam generates QML `Model` nodes that can be grouped under pivots and animated with Qt Quick properties.
- **Validation:** Running the installed `.venv/Lib/site-packages/PySide6/balsam.exe` on the current GLB generated `Shubh_companion.qml` (683 lines) and 60 mesh files. The reproducible converter now writes required assets to `src/companion/ui/character_asset/`; a native preview test loaded the generated component with no QML errors.
- **Consequences:** The app defaults to the visually verified RuntimeLoader path. The Balsam component remains an experimental alternate because native capture showed a severe visual-scale/geometry defect. Leg/arm pivot animation is only visible on that alternate path until the defect is fixed.

---

## TD-009 — Phase 4 Transparent Desktop Overlay (complete)
- **Date:** 2026-12-30 (initial); updated same day for full Phase 4 completion.
- **Decision:** Implement the Windows overlay as a frameless, translucent, always-on-top `QMainWindow` with `Qt.Tool` flag (keeps it off the taskbar). Left-drag movement in `character_view.py`. Right-click context menu for state, expression, always-on-top toggle, auto-start toggle, hide, and exit.
- **Resize:** `QSizeGrip` (18×18 px) anchored bottom-right; repositioned in `resizeEvent`. Window size persisted to config on quit.
- **System tray:** Programmatically generated 32×32 icon (blue circle, "S" letter) — no external asset required. `QSystemTrayIcon` with show/hide/exit menu. Single-click toggles visibility. `app.setQuitOnLastWindowClosed(False)` keeps the process alive while hidden.
- **Hide/Show:** `window.hide()` sends the overlay to tray. `closeEvent` intercepts the close signal and hides instead of quitting in normal operation.
- **Auto-start:** `winreg` (Python stdlib) reads/writes `HKCU\Software\Microsoft\Windows\CurrentVersion\Run\AIDesktopCompanion`. Points to `.venv\Scripts\python.exe` + `main.py`. Opt-in only; default is `false` in config.
- **Validation:** 11 tests pass. Window flags (FramelessWindowHint, WindowStaysOnTopHint, Tool), minimum size, tray icon non-null, and `--no-gui` subprocess all verified headlessly. Full QML smoke test not automatable headlessly (Qt Quick 3D render thread requires a real GPU display).
- **Consequences:** Phase 4 fully complete. Phase 5 (Local AI / Ollama) is the next task pending user approval.

---

## TD-010 — Phase 5 Local AI Stack: Ollama + stdlib HTTP client

- **Date:** 2026-12-30
- **Decision:** Use Ollama (https://ollama.com) as the local LLM inference server. Communicate with it via Python stdlib `urllib` — no ollama-python package needed; `requests` already in the venv but stdlib is simpler for a JSON REST call. No new pip packages required.
- **Model selection:** Auto-detect from PREFERRED_MODELS list at startup: `qwen3:4b` → `qwen2.5:3b` → `llama3.2:3b` → `gemma3:4b` → `qwen2:1.5b`. First locally-available model wins. Chosen at runtime, not hardcoded.
- **Offline degradation:** If Ollama is not running or no model is pulled, the AI brain sets `status = "offline"` and every `send_message` call immediately returns an explanatory error string to the UI. The character overlay and all Phase 1–4 features remain fully functional.
- **Thread safety:** Inference runs in a `daemon=True` background thread. Qt UI updates are delivered via a `QObject`+`Signal` bridge (`_ResponseBridge`) so they always execute on the main thread.
- **Context management:** Conversation context kept as a list of `{role, content}` dicts (Ollama `/api/chat` format). Capped at `MAX_CONTEXT_TURNS * 2 = 20` messages to stay within model context limits on the hardware spec.
- **Chat UI:** `ChatPanel` is a standalone `QWidget` (separate from the transparent overlay). Message bubbles are colour-coded (blue = user, dark = assistant, red = error). Opens from the right-click context menu and system tray. Hides on close (never destroyed) so conversation history persists for the session.
- **Zero-budget compliance:** Ollama is Apache 2.0 licensed and free. All models in PREFERRED_MODELS are publicly available without payment.
- **Ollama install note:** Ollama is not yet installed on this machine. User must install it from https://ollama.com and pull a model (e.g. `ollama pull qwen2.5:3b`) before AI features activate. The app starts and all UI works without it.
- **Consequences:** Phase 5 complete. Phase 6 (Voice System) is next pending user approval.

---

## TD-011 — Phase 6 Voice System Stack

- **Date:** 2026-12-30
- **Ollama model selected:** `qwen2.5:3b` — confirmed as the permanent default. Runs fully on RTX 3050 GPU (1.9 GB / ~2 GB VRAM), <2 s response time, no context-limit issues. Priority order in `PREFERRED_MODELS` updated to list it first.
- **Wake-word:** openwakeword 0.6.0 with built-in `hey_jarvis` ONNX model (no training or separate download required). Runs in a background thread reading 1280-sample chunks at 16 kHz. Threshold 0.5. Triggers `start_listening()` on detection.
- **STT:** faster-whisper 1.2.1 with `tiny` model (75 MB). Runs on CUDA/int8 on the RTX 3050 (~200 MB VRAM); falls back to CPU/int8 automatically. VAD filter enabled. Captures up to 8 s of audio, stops on 1.5 s trailing silence.
- **TTS:** piper-tts 1.9.3 with `en_US-ryan-medium` voice (~65 MB ONNX model). Auto-downloaded to `data/piper_models/` on first use. Renders to `io.BytesIO` PCM buffer, played via `sounddevice.play()` — no temp files. `interrupt_speech()` calls `sounddevice.stop()`.
- **Audio I/O:** sounddevice 0.5.6 wraps PortAudio. Used for both mic recording (InputStream) and speaker playback (play).
- **Thread model:** Each subsystem in a daemon thread; Qt UI updates via `_ResponseBridge` QObject+Signal bridge in `chat_panel.py`.
- **Zero-budget compliance:** openwakeword (Apache 2), faster-whisper (MIT), piper-tts (MIT), sounddevice (MIT). All models are free and open.
- **Consequences:** Phase 6 complete. Phase 7 (Memory / SQLite) is next pending user approval.