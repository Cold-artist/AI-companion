# TECHNICAL DECISIONS

Permanent record of architectural decisions, environment findings, dependencies, and constraints.

---

## TD-001 — Isolated Project Git Repository
- **Date:** 2026-12-29
- **Decision:** Initialized a dedicated Git repository inside `c:\Users\shubh\Documents\AI companion`.
- **Reason:** Parent `C:\Users\shubh\.git` existed and was unsafe to use.
- **Consequences:** All project commits stay self-contained.

---

## TD-002 — Character Reference Preserved as JPEG
- **Date:** 2026-12-29
- **Decision:** Saved character reference as `assets/character/reference/ai companion shubh.jpg` (JPEG, 705,320 bytes).
- **Reason:** Uploaded file arrived as genuine JPEG despite PRD naming it `.webp`. Preserving exact bytes avoids lossy re-encoding.
- **Consequences:** Phase 2 loads from `.jpg` path. PRD left unmodified.

---

## TD-003 — Development Environment Baseline
- **Date:** 2026-12-29
- **GPU:** NVIDIA GeForce RTX 3050 6GB Laptop GPU, 6144 MiB, driver 537.53.
- **RAM:** ~15.7 GB total.
- **Python:** 3.14.0 at `C:\Users\shubh\AppData\Local\Python\bin\python.exe`.
- **Node.js:** v24.15.0 (available but not used).
- **Git:** 2.50.0.windows.2.
- **Ollama:** Installed Phase 5 to `C:\Users\shubh\AppData\Local\Programs\Ollama\ollama.exe`.
- **Blender:** 5.3.1 at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.

---

## TD-004 — PySide6-Essentials for GUI (Python 3.14 compatible)
- **Date:** 2026-12-29
- **Decision:** `PySide6-Essentials==6.12.1` + `shiboken6==6.12.1`. Added `PySide6-Addons==6.12.1` in Phase 2 for Qt Quick 3D.
- **Reason:** Ships `cp310-abi3-win_amd64` wheels compatible with Python 3.14. Zero-budget (LGPL v3). Lightweight vs full PySide6 meta-package.

---

## TD-005 — Phase 1 Foundation Architecture
- **Date:** 2026-12-29
- **Config:** `config/default_config.json` defaults + `data/config.json` user overrides, deep-merged, atomic write.
- **Logging:** Rotating file handler (`logs/companion.log`, 2 MB × 3 backups) + console.
- **Errors:** `sys.excepthook` logging unhandled exceptions with optional UI callback.
- **Entry point:** `main.py` with `--smoke-test` and `--no-gui` flags.

---

## TD-006 — Public GitHub Remote & Secret Safety
- **Date:** 2026-12-29
- **Remote:** `https://github.com/Cold-artist/AI-companion.git` (public, branch `main`).
- **Pre-push rule:** Stage explicit paths only; never `git add .`. Scan staged text for API keys/tokens/passwords before every push.
- **`.gitignore` covers:** `data/`, `logs/`, `*.db`, `*.sqlite*`, `.env*`, `*api_key*`, screenshots, Piper model cache, Python caches, `.venv/`.

---

## TD-007 — Phase 2 Native 3D Rendering: Blender + Qt Quick 3D
- **Date:** 2026-12-30
- **Decision:** Blender 5.3.1 for local character modelling/GLB export. Qt Quick 3D (via PySide6-Addons) for native rendering inside the PySide6 app.
- **Reason:** Avoids embedded browser runtime. Blender is free and supports a local asset workflow.
- **Validation:** GLB loaded with Qt Quick 3D `RuntimeLoader` (`loaded`) with zero QML errors.

---

## TD-008 — Balsam QML Component Pipeline for Part-Level Animation
- **Date:** 2026-12-30
- **Decision:** Use Balsam (Qt asset conditioning tool) to generate a QML component and `.mesh` assets from the GLB for part-level Phase 3 animation.
- **Reason:** `RuntimeLoader` does not expose animation playback API. Balsam generates QML `Model` nodes that can be animated with Qt Quick properties.
- **Known defect:** Balsam component has a visual-scale/geometry defect (proportions slightly off). App defaults to Balsam path because RuntimeLoader lacks pivot animation. Fix deferred to Phase 13.
- **Assets:** `src/companion/ui/character_asset/Shubh_companion.qml` + 60 `.mesh` files.

---

## TD-009 — Phase 4 Transparent Desktop Overlay (complete)
- **Date:** 2026-12-30
- **Window flags:** `FramelessWindowHint | WindowStaysOnTopHint | Tool` (keeps overlay off taskbar).
- **Transparency:** `WA_TranslucentBackground`, `setClearColor(QColor(0,0,0,0))`.
- **Drag:** Left-drag via `DraggableCharacterView` in `character_view.py`.
- **Resize:** `QSizeGrip` bottom-right (18×18 px), repositioned in `resizeEvent`. Size persisted to config.
- **System tray:** Programmatic 32×32 blue "S" icon. Single-click toggles visibility. `setQuitOnLastWindowClosed(False)` keeps process alive while hidden.
- **Hide/Show:** `window.hide()` → tray. `closeEvent` intercepts and hides instead of quitting.
- **Auto-start:** `winreg` (stdlib) writes/removes `HKCU\...\Run\AIDesktopCompanion`. Opt-in; default `false`.
- **Always-on-top toggle:** Checkable action in context menu. Re-applies flags with hide/show.

---

## TD-010 — Phase 5+6 Local AI & Voice Stack
- **Date:** 2026-12-30

### AI (Phase 5)
- **Inference server:** Ollama (Apache 2.0, free) at `http://127.0.0.1:11434`.
- **Model:** `qwen2.5:3b` — 1.9 GB on disk, ~2 GB VRAM. Confirmed: RTX 3050, <2 s response, no context-limit issues for everyday tasks. Selected as permanent default.
- **Model selection priority:** `qwen2.5:3b` → `qwen2.5:3b-instruct` → `qwen3:4b` → `llama3.2:3b` → `gemma3:4b` → `qwen2:1.5b`. First locally-available model wins. Configurable via `ai.preferred_model`.
- **HTTP client:** Python stdlib `urllib` — no ollama-python package needed.
- **Context:** `{role, content}` list, capped at `MAX_CONTEXT_TURNS * 2 = 20` messages.
- **Thread safety:** Inference in daemon thread. Qt UI updates via `_ResponseBridge` QObject+Signal.
- **Config keys:** `ai.ollama_base`, `ai.preferred_model`, `ai.max_context_turns`, `ai.inference_timeout`, `ai.num_predict`, `ai.temperature`.

### Voice (Phase 6)
- **Wake word:** "hey shubh" — Whisper-based rolling-window detector (2-second window, 1-second stride). Fuzzy Levenshtein matching (tolerance 2) handles variants ("hey shub", "hey shuba", "hey sub"). Configurable via `voice.wake_phrase`. No separate model or training required.
- **Why not openwakeword:** Only 6 pre-trained models available; "hey shubh" not among them. Custom training requires 500+ audio clips — not feasible. Whisper-based approach reuses the already-loaded model.
- **STT:** faster-whisper 1.2.1, `tiny` model (~75 MB VRAM), CUDA/int8. CPU/int8 fallback. VAD filter. Max 8-second capture; stops on 1.5-second trailing silence.
- **TTS:** piper-tts 1.9.3, `en_US-ryan-medium` voice (~65 MB ONNX). Auto-downloaded to `data/piper_models/` on first use. Renders to `io.BytesIO` PCM → `sounddevice.play()`. No temp files.
- **Audio I/O:** sounddevice 0.5.6 (PortAudio wrapper). Used for both mic (InputStream) and speaker (play).
- **Config keys:** `voice.wake_phrase`, `voice.wake_window_sec`, `voice.record_seconds`, `voice.tts_enabled`, `voice.whisper_model`.

---

## TD-011 — Phase 7 Memory System
- **Date:** 2026-12-30
- **Database:** SQLite WAL-mode at `data/memory.db` (gitignored).
- **Tables:**
  - `conversations` — session message log (session_id, role, content, timestamp).
  - `memory_items` — named facts with categories: `personal | project | task | preference | general`. Unique on (category, key). `pinned` flag.
- **Thread safety:** Single connection, `check_same_thread=False`, protected by `threading.Lock`.
- **Context injection:** `get_context_for_prompt()` builds pinned facts + recent history string, prepended to AI system prompt every inference call.
- **AiBrain integration:** `AiBrain(config, memory=mem)` — injects context, persists every exchange.
- **App wiring:** `MemoryEngine.start()` before `AiBrain.start()`. Clean `stop()` via `app.aboutToQuit`.
- **Zero dependencies:** stdlib `sqlite3` only.

---

## TD-012 — Phase 8 Application Awareness
- **Date:** 2026-12-30
- **Detection:** `win32gui.GetForegroundWindow()` → `win32process.GetWindowThreadProcessId()` → `psutil.Process(pid).name()`. Polls every 2 seconds (configurable via `app_awareness.poll_interval_sec`).
- **Classification:** 13 categories (`code_editor`, `browser`, `document`, `spreadsheet`, `pdf`, `terminal`, `file_manager`, `media`, `game`, `communication`, `settings`, `idle`, `other`). 50+ process name mappings.
- **Context injection:** `get_context()` returns a 1–2 sentence string. `AiBrain.set_app_context()` appends it to the system prompt on the next inference call.
- **Character reactions:** `media` / `game` → sitting state; `code_editor` / `document` / `terminal` → idle state.
- **Graceful degradation:** If `win32gui` or `psutil` import fails, all methods return safe defaults. App still runs.
- **New packages:** `psutil>=5.9` (MIT), `pywin32>=306` (PSF). Both have `abi3` wheels for Python 3.14.

---

## TD-013 — Phase 9 Pre-decisions (for next agent)

**Screen Awareness approach (not yet implemented):**

- **Screenshot:** Use `mss` (MIT, zero-budget) for fast primary-monitor capture. Fallback: `PIL.ImageGrab`. Check Python 3.14 wheel for `mss` before installing (`pip install mss --dry-run`).
- **Vision model:** `llava:7b` via Ollama. VRAM budget: RTX 3050 has 6 GB. `qwen2.5:3b` uses ~2 GB → `llava:7b` needs ~4 GB → total ~6 GB. Tight but fits if no other GPU process runs. Ollama auto-unloads models after `keep_alive` timeout (default 5 min), so sequential use is fine. If OOM: fall back to `moondream` (~1.8 GB).
- **API:** Ollama `/api/generate` with `images` field (base64-encoded JPEG). Same pattern as text chat.
- **Privacy:** Respect `privacy.screen_awareness_enabled` (default `false` in config) and `privacy.excluded_apps` list. Never auto-upload. Only capture on explicit user request or manual trigger.
- **UI:** "Analyse screen" in right-click context menu. Result fed back to chat panel as an AI response.

---

## TD-014 — Phase 9 Screen Awareness (implemented)
- **Date:** 2026-12-30
- **Capture:** `mss>=10.0,<11.0` (MIT) with `PIL.ImageGrab` fallback; Pillow 13.0.0 for JPEG encoding. Images downscaled to max width 1280, JPEG quality from `screen_awareness.jpeg_quality` (default 70). Captured images stay in memory — never written to disk.
- **Vision model:** pulled `moondream:latest` (1.7 GB) instead of `llava:7b` for 6 GB VRAM safety beside `qwen2.5:3b`. `select_vision_model()` prefers moondream, then llava variants; configurable via `screen_awareness.vision_model`.
- **API:** Ollama `/api/generate` with `images: [base64_jpeg]`, `stream: false`, `num_predict: 256`, `temperature: 0.2`. Background daemon thread. If the model returns an empty response, retries once with the simple prompt "Describe what is in this image in one short sentence." (observed moondream returning empty for some phrasings).
- **Privacy controls:** `privacy.screen_awareness_enabled` (default false), pause toggle, `privacy.excluded_apps` matched as lowercase substrings against the foreground process name (blocks capture). Periodic analysis OFF by default (`screen_awareness.periodic_analysis=false`, `interval_sec=60`). Visible status in chat header (`screen: on/off/paused`).
- **UI wiring:** Context menu items "Analyse screen", "Screen awareness" toggle, "Pause screen awareness"; chat panel 📸 button and phrase routing ("what's on my screen", "analyse the screen", etc.); manual analysis bypasses enabled/paused but still respects excluded apps.
- **Tests:** 9 new tests in `TestPhase9ScreenAwareness`; 60/60 pass. Live end-to-end verified with real capture and moondream.
- **Known:** analysis results are shown in chat but not stored in memory DB yet.

---

## TD-015 — Phase 10 Online Intelligence (implemented)
- **Date:** 2026-12-30
- **Internet check:** HTTPS HEAD to DuckDuckGo then Google with 4 s timeout; `OnlineResearcher.is_online()` caches the result for 20 s.
- **Web search:** DuckDuckGo HTML endpoint (`https://html.duckduckgo.com/html/`, configurable via `online.search_engine_url`) using existing `requests`-era stdlib `urllib`; no API key. Parsed with regex into `{title, url, snippet}`; redirect links decoded from `uddg` param.
- **Page collection:** fetch top 3 result pages, strip scripts/styles with stdlib `HTMLParser`, trim to 1200 chars per page.
- **Browser automation:** `playwright==1.66.1` with installed system Chrome (`channel="chrome"`), headless fallback to bundled browser, then HTTP search fallback. No browser download. Headless test confirmed working.
- **Summarisation:** local Ollama chat model (`qwen2.5:3b`) with only the query and public snippets; fallback plain list if Ollama is unavailable; always appends `Sources:` URLs.
- **Routing:** `ChatPanel._is_online_request()` matches phrases like "search the internet", "search online", "search for", "latest …", "latest news", "find current jobs". Offline gets an honest error. Context menu has "Search the internet" with an input dialog.
- **Privacy:** memory/app context/screenshots are never sent with searches.
- **Config:** `online.enabled`, `online.max_results` (5), `online.timeout_sec` (15), `online.browser_automation` (true), `online.search_engine_url`.
- **Tests:** 12 new tests in `TestPhase10OnlineIntelligence`; 72/72 pass. Live search + summary and live Chrome automation verified.

---

## TD-016 — Phase 11 Computer Automation (implemented)
- **Date:** 2026-12-30
- **Module:** `src/companion/modules/automation.py`.
- **Apps:** friendly-name map (`_APP_MAP`) to executables/URIs; launches via `os.startfile`, `shutil.which` + `subprocess.Popen`. `close_app` uses psutil terminate. Unknown apps raise a clear error.
- **Files:** stdlib `os.walk` search over Desktop/Documents/Downloads/Pictures (or `automation.search_roots`), depth cap 5 and result cap from `automation.max_file_results` (20). Create/open folders and open projects (VS Code if present, else Explorer).
- **Browser:** `open_url` (http/https only, validated) via default browser; `fill_form` via Playwright with installed Chrome; submitting requires caller-confirmed `submit=True`.
- **Safe calculator:** AST-based evaluator with whitelisted ops/functions; rejects imports/calls outside the list and caps exponents.
- **Input:** PyAutoGUI 0.9.54 (BSD) for `type_text` and `mouse_click`, imported lazily.
- **Permissions:** automatic actions = open app/folder/project/url, search files, create folder, calculate. Confirmation required = close app, delete file, type text, mouse click, form submit. `AutomationManager.execute()` stores a pending action; `confirm(True/False)` runs or cancels it; chat accepts `yes`/`no` replies.
- **Routing:** `AutomationManager.execute(text)` returns `(handled, reply)`; chat panel checks it before online/AI routing. Context menu adds "Open application" and "Search files" input dialogs.
- **Reminders:** simple `ReminderManager` with timer threads; fires into chat via callback.
- **Tests:** 16 new tests in `TestPhase11Automation`; 88/88 pass. GUI menu/dialog wiring not visually checked.

---

## TD-017 — Phase 12 Behaviour Engine (implemented)
- **Date:** 2026-12-30
- **Module:** `src/companion/modules/behaviour_engine.py` — pure Python, no Qt imports.
- **Moods:** neutral, happy, curious, concerned, sleepy; mapped to existing QML `expressionState` values. Temporary moods decay back to neutral after a set duration.
- **Idle/greeting:** greeting on first tick after start (configurable); sleeps after `behaviour.sleep_after_sec` (default 300 s) of no interaction, waking with a short message on next interaction; occasional idle posture changes every `behaviour.idle_posture_sec` (default 90 s).
- **Break reminders:** counts active work time (work app categories or recent interaction); reminds after `behaviour.break_reminder_minutes` (default 60), with cooldown and reset. Disable via `behaviour.break_reminders=false`.
- **Activity reactions:** `on_app_changed(info)` reacts to media/game (sitting, happy), work apps (curious, idle), communication (quiet neutral), and stays quiet while sleeping. Disable via `behaviour.autonomous_reactions=false`.
- **Task celebration:** `notify_task_completed()` sets happy mood, talking state, and a short message.
- **Threading:** background daemon thread calls public `tick()` every `behaviour.tick_sec` (default 10 s); deterministic for tests. Callbacks `on_state`, `on_expression`, `on_message`.
- **UI wiring:** app.py uses a `QObject` signal bridge (`_BehaviourBridge`) so state/expression changes apply on the Qt main thread; messages go to chat via `show_notice`; `ChatPanel.on_user_activity` calls `notify_interaction()` on send/voice input; app-change callback feeds both brain and behaviour engine.
- **Not implemented:** "look towards the mouse" — the current QML scene has no eye/gaze property; deferred to Phase 13.
- **Tests:** 13 new tests in `TestPhase12BehaviourEngine`; 101/101 pass. GUI animation wiring not visually checked.

---

## TD-018 — Phase 13 Optimisation & Stability (implemented)
- **Date:** 2026-12-30
- **TTS fix:** piper-tts 1.9.3 API changed. `PiperVoice.load()` no longer accepts `data_path` / `download_onnx`, and `to_stream()` was removed. Fixed `voice_engine.py`: download via `piper.download_voices.download_voice(voice, dir)` when the `.onnx` file is missing, load with `PiperVoice.load(model_path)`, and synthesise with `voice.synthesize(text)` collecting `AudioChunk.audio_int16_bytes` through helper `_synthesise_pcm()`. Live check: voice loaded, 2.02 s of PCM generated for a test sentence.
- **Animation/framing fix:** character scene scale raised from 0.82 to 0.95, camera moved from z=12 to z=10.5, antialiasing quality lowered from High to Medium (some GPU savings). Verified by desktop screenshot: character renders larger and fully inside the overlay.
- **GPU/model lifecycle:** added `ai.keep_alive` config (default `"5m"`) and pass it in Ollama chat payloads so models unload predictably when unused.
- **Startup/threading:** model loads, wake-word detection delay, and behaviour loops stay in background daemon threads; shutdown stops behaviour, reminders, voice, screen, awareness, memory, brain.
- **Tests:** 8 new tests in `TestPhase13StabilityOptimisation` (TTS helper API, no old Piper calls, keep_alive config, QML pivot aliases exist, framing values, 300 behaviour ticks stable, 150-message memory run, offline calculator/behaviour). Total 109/109 pass.
- **Still open:** gaze/look-at-mouse is not implemented (QML has no gaze property). Long-running soak beyond the 300-tick unit run was not measured.

---

## TD-019 — Post-Phase Polish: Character Likeness v2, Mouse Gaze, Memory Viewer (implemented)
- **Date:** 2026-12-30
- **Character model v2:** rewrote `assets/character/create_character.py` to match the reference image much better: chibi proportions with oversized head (head ~1.3 wide vs body 1.3), voluminous center-parted wavy dark hair built from multiple Bezier lock curves, thick black rectangular sunglasses with dark lenses and visible eyes/glints, friendly closed-mouth smile, small nose, subtle cheek colour, charcoal bomber jacket over dark hoodie with collar, zipper, chest patch, pockets and ribbed cuffs, light-grey baggy sweatpants with drawstring, ankle cuffs and a white swoosh on the character's left thigh, black/white low-top sneakers with white toe box, tongue, laces and side flash, waving right hand with fingers, left hand in pocket. 110 mesh assets regenerated via Balsam.
- **Converter fix:** `convert_for_qt.py` now handles Balsam models with no explicit `position` (curves exported as meshes at origin) by using (0,0,0) and inserting a computed position line. Pivot groups updated to new coordinates (legs, knees, arms, brows, eyes, seat) and new part names (sneakers, laces, cuffs, shoulders, fingers, curtain, swoosh).
- **Scene/QML updates:** camera (0, 2.5, 10.5), scale 0.82, sitting offset -0.50, mouth position (0, 4.25, 0.54), brow positions (-0.29, 4.94, 0.50)/(0.29, 4.94, 0.50).
- **Mouse gaze (PRD §11.2):** QML properties `lookYaw`/`lookPitch` rotate the character toward the cursor; app.py polls cursor position every 120 ms and sets yaw ±16°, pitch ±8°. Idle/listening sway animations on `eulerRotation.y` removed so gaze is not fought.
- **Memory viewer (PRD interaction menu "View memory"):** new `src/companion/memory_panel.py` (`MemoryDialog`) lists items, shows pinned marker, supports delete selected and clear all (with confirm dialog). Opened from tray and right-click menus.
- **Chat visibility on voice:** ChatPanel `_bring_to_front()` shows/raises the chat window on listening start, transcript, and AI response, so spoken interactions show the reply text.
- **Verification:** 110/110 tests pass. Live text chat test: `qwen2.5:3b` replied through ChatPanel. App restarted; log clean (Ollama, Piper TTS, Whisper, wake word, behaviour greeting); desktop screenshot confirms the new character renders on the overlay. Preview render at `data/character_preview.png`.

---

## TD-020 — Reference-Faithful Character, Desktop Walking, Smaller Window, Voice and Command Fixes (implemented)
- **Date:** 2026-12-30
- **User requests addressed:** remove sleeping/sitting; remove the up-and-down waving hand; make voice commands ("hey shubh open up my youtube", "find jobs for me with filters") actually work; make the character walk left/right/up/down across the desktop in 3D; make it smaller; match the reference photo exactly.
- **Character model v3 (`create_character.py`):** both arms rest naturally (left hand in pocket, right arm relaxed at side) — no raised waving arm and no waving animation. Stool removed. Near-black wavy middle-parted hair, larger rounded black sunglasses with dark brown lenses and visible eyes/glints, no odd cheek blobs, thick eyebrows, charcoal bomber jacket with lapels/zipper/chest patch/pockets/ribbed hem, tapered baggy grey sweatpants with drawstring and white swoosh on the character's left thigh, chunky black-white sneakers. 94 Balsam meshes generated. Pivots: legs at hips (z 2.24), knees at z 1.38, `leftArmPivot`/`rightArmPivot` at shoulders, brow/eye pivots updated to new head coordinates. `seatPivot` and `raisedArmPivot`/`lowerArmPivot` removed.
- **QML scene (`character_scene.qml`):** states are now only `idle`, `walking`, `listening`, `talking`. Sitting/sleeping/waking code, stool, and state labels removed. Scale 0.68, camera (0, 2.0, 10.0). Walking cycle swings legs/knees and arms at the sides with a small bob; `walkYaw` turns the body toward the travel direction. Mouse gaze (`lookYaw`/`lookPitch`) still turns the head/body toward the cursor while idle/listening/talking.
- **Desktop walking (`app.py`):** `_Wander` controller moves the overlay window itself toward random points inside the screen's available geometry (left, right, up, down) at 150 px/s with 3–7 s pauses, playing the walk cycle while moving. Pauses while the user drags the character (`DraggableCharacterView.dragging`) or while listening/talking.
- **Smaller window:** default window 260×300 (min 180×240); `config/default_config.json` updated.
- **No sleeping/sitting in behaviour engine:** removed sleep-after-inactivity, waking state, sleepy mood, sitting reaction and idle posture cycling. Media/games give a happy expression and idle; work apps give a curious expression; greet/notify_interaction emit idle (forced).
- **Voice fixes (`voice_engine.py`):**
  - CUDA Whisper load is verified with a tiny transcription; if cuBLAS is missing it falls back to CPU/int8 (the app log had shown CUDA loaded while transcribe failed silently on every wake window).
  - Wake detection now uses 4 s windows with `initial_prompt="Hey Shubh."`, a speech-RMS gate (prevents prompt echo on silence), and fuzzy phonetic matching (`Hey, shove`, `Shubler`, `Shub` etc. are accepted; `Shut up` is rejected).
  - One-breath commands ("hey shubh open youtube") are sent straight after the wake word; wake-word-only waits for the next sentence with `wait_for_speech=True`.
  - Final transcription no longer uses the broken onnxruntime VAD (`vad_filter=True` raised an INVALID_ARGUMENT error); the wake prefix is stripped before routing.
  - Silence detection uses an adaptive noise-floor threshold (mic noise floor measured ~443 RMS).
- **Automation fixes (`automation.py`):** added a site map (youtube, google, gmail, github, linkedin, instagram, x, facebook, whatsapp, chatgpt, netflix, amazon, flipkart, reddit, spotify, maps, drive, notion, stackoverflow, pinterest, snapchat, telegram, naukri, indeed, internshala). "open up my youtube", "open my github", "go to linkedin", bare domains and trailing punctuation now open the website; unknown names still go to `open_app`.
- **Online search fixes (`online_research.py`, `chat_panel.py`):** DuckDuckGo HTML returned HTTP 403, so `search_web` now uses Bing HTML first (`_parse_bing_html`, `_decode_bing_url` for redirect links) with DDG as fallback; browser search uses Bing. Job queries add real job-board search links (LinkedIn, Indeed, Naukri) with keywords/location and filters. Chat cleans spoken queries ("find jobs for me with filters" → "jobs") and treats "jobs for me / jobs in / job search / find a job" as online requests.
- **Verification:** 117/117 tests pass (new tests: whisper misspellings, wake-prefix stripping, Bing parsing/URL decoding, job-board links, query cleaning, open-up-my-youtube, no sitting/sleeping in QML, smaller window default, awake behaviour). Live checks: `Open up my youtube` → opens youtube.com; `OnlineResearcher.research("jobs in pune")` returned a summary with LinkedIn/Indeed/Naukri links; app ran with CPU Whisper fallback and wake stream open, no transcription errors; two desktop screenshots showed the smaller character walking across the desktop (right/down) with arms down. Real microphone wake-word speech was not re-tested in this session (Whisper was validated on TTS audio).

---

## TD-021 — No Chat Auto-Open, No Random Speech, Echo-Proof Voice, Listening Aura + Chime, Smarter Commands (implemented)
- **Date:** 2026-12-30
- **User requests addressed:** stop the chat box opening by itself; stop the character speaking randomly; only listen and act on the user's voice; show a small aura and play an opening sound while listening; fix repeated words when speaking/listening; make it perform real tasks; give one fixed greeting "Hello, what can I do for you today?".
- **Chat auto-open removed (`chat_panel.py`):** deleted `_bring_to_front()` calls from response, transcript, and listening-start handlers. The chat opens only from tray "Open chat" or the right-click menu. Voice/automation replies run silently in the background and are spoken through TTS.
- **Random speech fixed:** behaviour/reminder messages now emit a separate `notice` signal that only adds a bubble — no TTS, no auto-show. Changed `GREETINGS` to the single fixed line; `app.py` starts one background thread that waits for TTS readiness and speaks "Hello, what can I do for you today?" once. Nothing else speaks unprompted.
- **Echo / repeat fix (`voice_engine.py`):** the wake loop now drains all queued audio and resets the ring after a wake trigger, during capture, while speaking, and for a post-TTS cooldown (`_resume_after`, 0.9 s after speech ends; 2 s after wake handling). This stops leftover windows containing the original command or TTS echo from re-triggering the assistant. `speak()` also ignores an identical line queued within 1.5 s. `start_listening()` sets `_listening` before starting the thread; new `on_listening_end` callback resets the UI state when capture ends with no speech.
- **Listening aura + chime:** `character_scene.qml` draws a small pulsing translucent blue/violet aura behind the character only when `animationState === "listening"`; the old "Listening… / Speaking…" text plate was removed. `app.py` plays a short generated two-tone WAV chime via `winsound` (async; `QApplication.beep()` fallback) when `ChatPanel.listening_started` fires, with a 0.8 s guard against double plays. `_on_anim_state` now applies `idle` as well as listening/talking so the character leaves the listening/talking pose correctly.
- **Smarter commands (`automation.py`):** added `_clean_command()` to strip wake/polite fillers ("can you … for me please"); new commands: time/date; volume up/down/mute; play/pause; next/previous track; screenshot to `Pictures/Shubh/`; show desktop, lock PC, alt-tab, new/close tab, refresh, back, copy/paste/cut/undo/select-all/save, scroll up/down; YouTube search/play (`play lofi beats on youtube`, `search youtube for …`); Google search; folder shortcuts (downloads, documents, desktop, pictures, music, videos, home, This PC); open file by name. `_reply` dispatches `media`, `hotkey`, `screenshot`, and `open_file` actions. `ai_brain.py` system prompt now lists real capabilities and asks for short spoken-style replies without markdown.
- **Verification:** 117/117 unit tests pass. Command routing checked with mocked browser/PyAutoGUI for filler cleanup, YouTube/Google search URLs, folder shortcuts, volume/media keys, screenshot, show desktop, time, and reminders. QML scene loaded in a smoke run with no QML errors. Real-microphone wake-word/live listening was not re-tested here; the aura/chime were not visually verified in a live listening session.

---

## TD-022 — Wake Word Restores the Hidden Companion (implemented)
- **Date:** 2026-12-30
- **Request:** After hiding/removing the companion, saying "hey shubh" must show it again.
- **Change (`app.py`):** connected `ChatPanel.listening_started` (fired on wake-word detection and mic open) to `_show_on_wake()`. If the overlay is minimized it calls `showNormal()`; if hidden to tray it calls `show()` and logs "Companion shown by wake word."; then it raises and activates the window. Voice wake detection keeps running while the window is hidden because the app stays in the tray and the voice thread is independent of window visibility.
- **Limits:** "Hide companion" and the window close button keep the app running in the tray, so the wake word can bring it back. "Exit companion" quits the process, so voice detection stops until the app is started again.
- **Verification:** 117/117 unit tests pass and `app.py` compiles. The hidden-to-visible wake flow was not tested with a live microphone in this session.
- **Startup bug fix:** `_ResponseBridge` was missing the `listening_ended` signal, so constructing `ChatPanel` raised `AttributeError` on launch. Added `listening_ended = Signal()` and verified `ChatPanel` builds in an offscreen Qt check. App launched live: overlay started, Piper TTS loaded, wake-word mic stream open, fixed greeting shown.

---

## TD-023 — Alexa-Style Wake Word and Reliable Voice Commands (implemented)
- **Date:** 2026-12-30
- **Problem from logs:** wake word triggered, but wake loop kept its mic stream open while capture opened a second stream; most captures came back empty or garbled, so commands never reached automation or TTS. Typed messages also emitted the `listening` animation state.
- **Fix (`voice_engine.py`):** one mic stream now handles wake detection and command capture (`_capture_from_queue` runs on the wake loop's queue). Push-to-talk also uses that stream when it is open. Capture has an 8 s timeout that also fires when no audio arrives. Added `COMMAND_MODEL = base.en` for command transcription (tiny stays for wake detection), command prompt + `beam_size=5` + VAD filter, repeated-phrase cleanup, and leading "Hey," filler stripping. Wake matching now requires a hey-like word before shubh-like name (Alexa style); a bare "shubh" does not trigger.
- **Fix (`chat_panel.py`):** typed send, screen analysis, and web search no longer emit `listening`; only real mic wake/capture shows listening. Replies still emit `talking`.
- **Fix (`automation.py`):** cleaner prefix stripping including "Hey," and "Let's"; YouTube aliases (`you tube`, `utube`, `u2`); "open up a YouTube" supported.
- **Verification:** 117/117 unit tests pass. Mocked wake loop test confirmed one mic stream, wake → capture → transcript works. Simulated capture helper test passed. STT checked with synthetic audio. Two duplicate `main.py` process trees were found from earlier launches and stopped before relaunch; one instance is now running with base.en loaded and wake stream open. Real-mic verification with the user's voice is still pending.

---

## TD-024 — Stop Endless False Wake-Ups, Keep the Spoken Command, Open Apps/Folders Reliably (implemented)
- **Date:** 2026-12-31
- **Problems from logs and user report:** the companion woke and listened again and again with no speech; said odd lines ("Here you go.", "Do those both.", "What would it be?"); spoke by itself; did not open apps or folders and asked for a path.
- **Root cause of false wake-ups (`voice_engine.py`):** wake windows used `initial_prompt="Hey Shubh."`, so Whisper wrote "Hey Shubh." on silence, noise, or any speech. The old fuzzy two-word edit-distance fallback plus loose hey words ("a", "ok", "he") also matched normal sentences. Each false wake then sent a hallucinated transcript to the AI, which spoke the strange reply and sometimes triggered another wake.
- **Fixes (`voice_engine.py`):** removed the wake prompt; strict wake matching now needs a clear call word (`hey`, `hay`, `hi`, `hello`, `eh`, `yo`) right before a name token that starts with `shub`/`subh`/`shoob` or has the skeleton `shb`/`shv`/`sb`; removed the edit-distance window fallback; added `no_speech_threshold`, `log_prob_threshold`, `temperature=0` for wake STT; wake window from config (2–4 s, default 3 s), stride 0.5 s. Rate-limited `Wake mic heard: ...` log line added for diagnosis.
- **Command capture (`voice_engine.py`):** after the wake phrase, the whole wake window is passed to command STT so a one-breath command ("hey shubh open notepad") is not lost. If the window holds only the wake phrase, it is dropped and capture waits for a fresh sentence (up to 8 s). PTT and wake capture both need real speech above the noise gate before transcribing; silence is no longer transcribed. Post-speech cooldown raised to 1.5 s, post-capture to 1.0 s. Added `_transcribe_command()` helper with repeat cleanup and wake/filler stripping.
- **App and folder opening (`automation.py`):** `open_app` now finds installed apps through Windows App Paths (registry) and Start Menu shortcuts (`_app_path_from_registry`, `_find_start_menu_shortcut`), so names like Brave, Chrome, Word open without a full path. Added aliases (`note pad`, `brave`, `brave browser`, `browser`, `file manager`). `open_folder` resolves a simple folder name (`open downloads folder`, `open the AI companion folder`) by searching the user folder and shallow Desktop/Documents/Downloads/Pictures. Spoken tails like "in brave" or "website" are stripped. A bare site/app/folder name ("youtube", "notepad") now runs the action instead of going to the AI.
- **AI prompt (`ai_brain.py`):** tells the model not to claim it opened or changed something unless the action really ran; asks the user to repeat unclear commands.
- **Verification:** 119/119 unit tests pass (new tests: hallucination phrases do not wake; bare "youtube"; "open downloads folder"). Fake-mic capture check passed for one-breath window, wake then speech, and silence (no transcript). Command routing checked with mocked openers for notepad, YouTube, downloads/documents folders, "youtube in brave", website tail, bare youtube, chrome, brave shortcut lookup. Real microphone with the user's voice is not re-tested here.

---

## TD-025 — GPU Whisper + Stronger Wake Model So "Hey Shubh" Works (implemented)
- **Date:** 2026-12-31
- **Problem:** after TD-024 the app stopped false waking, but it also stopped hearing the user at all; the log had no wake hits. The no-prompt tiny model on CPU was too weak for the user's voice/accent, and the log was quiet, so the user saw no aura, no chime, and no action.
- **Root cause:** wake detection still used Whisper `tiny` on CPU without a prompt, with strict matching. Synthetic checks showed tiny misheard one "Hey Shubh" phrase as "Hey, shut up" and only `base.en` recognised all tested phrases. CPU speed also limited the wake stride.
- **Fix (`voice_engine.py`):** added `_enable_cuda_dlls()` which adds `site-packages/nvidia/*/bin` to PATH and DLL search paths (from optional pip packages `nvidia-cublas-cu12` and `nvidia-cudnn-cu12`). `_load_stt` now tries `base.en` on CUDA/float16 first, then CPU, then `tiny` as fallback, and uses the loaded model for both wake and commands. Strict wake matcher kept (no wake prompt, no fuzzy window). Wake window 2.0 s, stride 0.35 s; GPU base.en takes ~0.05 s per window, so detection is fast. `nvidia-cublas-cu12` and `nvidia-cudnn-cu12` added to requirements.txt.
- **Verification:** 119/119 unit tests pass. Synthetic GPU check: base.en recognised "Hey Shubh.", "Hey Shubh, open notepad.", "Hey Shubh open YouTube.", "Hey Shubh, what time is it?" (~0.04-0.09 s each); silence and noise did not wake. Live log after restart shows `Whisper 'base.en' loaded (CUDA/float16) for wake and commands` and no false wake in 30 s. Real microphone with the user's voice is still pending.

---

## TD-026 — Remove the Loudness Gate That Blocked the User's Voice (implemented)
- **Date:** 2026-12-31
- **Problem:** after TD-025 the app still did not react to "hey shubh". Logs showed no wake transcript at all after startup, even though the mic worked.
- **Root cause:** the wake loop skipped every window with RMS below `max(SPEECH_RMS_GATE=0.018, noise_floor*2.2)`. With quiet room noise (0.012) the gate was 0.018, and it rose higher when media played. A normal speaking voice could fall under it and never reach Whisper. The old gate was added when the wake prompt made Whisper hallucinate on silence; there is no wake prompt now.
- **Fix (`voice_engine.py`):** wake loop now skips only RMS < 0.004 (near-digital silence). Noise floor still tracked for command capture. Every non-empty wake transcript is logged at INFO (rate-limited 1.5 s), a mic level line is logged every 30 s, and a warning is logged if no mic chunks arrive for 10 s. Wake window 2.0 s, stride 0.35 s, base.en CUDA. Matcher also accepts common Whisper mishearings seen live: "Hey, Sup!", "Payshub" (fused hey+name tokens), and "pay" as a hey-like lead word. "Hey, shut up.", "Hey, show me." and other normal speech still do not wake.
- **Verification:** 119/119 unit tests pass. Live log after restart shows `Wake mic level: rms=0.0123` and wake transcripts, with no false wake. Real-voice wake test pending.

---

## TD-027 — Clearer Wake, Follow-Up Listening, Reliable App/Song Commands, Screen Answers (implemented)
- **Date:** 2026-12-31
- **Problems from user report and logs:** (1) "hey shubh" often not recognised, while "hey ssup" works. (2) "open notepad" failed once because Whisper repeated the phrase ("open up the Notepad open the Notepad open Notepad") and the whole string was sent as the app name. (3) "open file manager" was caught by the "open file X" file-search branch and opened a random Python file. (4) After a reply the companion stopped listening, so a follow-up needed the wake word again. (5) Replies were too short and ended with "want to know more?". (6) "what am I doing / what did I open / what is going on" did not reach the screen vision model. (7) WhatsApp/Spotify/other app names went to websites instead of installed apps; "play music" and "play X on spotify" were missing.
- **Voice (`voice_engine.py`):** added "ssup", "shuv", "shoobh" to wake words. Added `_collapse_repeated_words` inside `_dedupe_repeats` so repeated groups collapse. Added `_filler_only` and `_looks_like_command`: the wake-window command is only accepted when real command-like text is left after the wake phrase (fixes noise like "Sup come on hey Sup." being sent to the AI). After TTS ends, the engine listens for a follow-up for 5 s without the wake word (`_followup_pending`, `no_speech_timeout`); if no speech comes it stops quietly.
- **Automation (`automation.py`):** `_clean_command` cuts a command when the same command verb repeats ("open X open X"). More Windows apps and URI apps added (WordPad, control panel, recycle bin, Microsoft Store, Photos, Camera, Clock, Xbox, Phone Link, Teams, VLC, OBS, Blender, Telegram, Zoom, Epic Games); Start Menu fallback still covers any installed app. `open_app_or_site` tries the desktop app first, then the website (WhatsApp app then WhatsApp Web). Fixed `open file X` to ignore "file manager"/"file explorer". Added "play music" (YouTube Music), "play X on spotify" (Spotify search), and trimmed "song(s)/music/video(s)" tails from YouTube searches.
- **Screen (`screen_awareness.py`, `chat_panel.py`):** broadened screen questions ("what am I doing", "what is going on", "what did I open", "can you see my screen", "what is this", ...). Vision prompt now includes the active app, category, and window title, and the answer is prefixed with the active app when the model leaves it out. Screen awareness stays opt-in in defaults; on-demand analysis still works (force=True) and the user config now has it enabled.
- **AI (`ai_brain.py`, `app.py`):** system prompt asks for a full 2–4 sentence answer and forbids "want to know more?" teasers. App context passed to the prompt now includes process name and window title.
- **Verification:** 126/126 unit tests pass (7 new tests). Live check: screen analysis answered with the VS Code window title and activity in ~8 s. Restarted app; log shows GPU base.en loaded, and follow-up listening captured "What is the date" without the wake word. Real-mic wake phrase, aura, and app opening still need the user's check.

---

## TD-028 — Friendly Site Names, Any App/Folder, "Open + Play" Compound, Strict Wake (implemented)
- **Date:** 2026-12-31
- **Problems from user report and logs:** (1) The companion spoke full URLs ("Opened https://www.youtube.com/results?search_query=..."). (2) "Open Spotify app in my laptop" and "Open Notepad right" failed because the whole sentence was used as the app name; folders and installed apps outside the short list were not found. (3) "Open spotify and play <song>" did not work; Spotify playback only opened a web search and "play X" opened a results page without playing. (4) "Hey sup" / "hey ssup" woke the companion although the user only said a greeting.
- **URL speech (`automation.py`):** new `_SITE_NAMES` map and `friendly_site_name(url)`. `open_url` now replies "Opened YouTube.", "Opened Spotify.", "Opened Gmail." etc. Unknown domains use the domain label ("Opened Example."); URLs are never spoken.
- **App/folder opening (`automation.py`):** new `_strip_spoken_target` removes spoken tails such as "app in my laptop", "on my PC", "folder in file explorer", "website", and leading "the/my". Used for generic open, folder names, project names, and inside `open_app`. Generic open now opens a direct path (folder or file) if it exists. `open_app_or_site` fallback also tries a folder name in the user folders, then a file search by name. Search roots now include OneDrive Desktop/Documents/Downloads/Pictures. Open replies use names ("Opened folder Downloads.", "Opened notes.txt.") instead of full paths. `open_project` resolves folder names like `open_folder`.
- **Play commands (`automation.py`):** `resolve_youtube_video(query)` reads the first YouTube result ID (urllib, 6 s timeout) so `play <song>` / `play <song> on youtube` opens `watch?v=...&autoplay=1` and replies "Playing <song> on YouTube."; if offline it falls back to the YouTube results page. `play_on_spotify(query)` opens the Spotify desktop app (installed on this PC) with `spotify:search:<query>` and replies "Opened Spotify and searched for <song>."; generic queries ("this music", "music") open Spotify with `spotify:`. Browser search is the fallback when the app is missing. Compound requests `open <X> and play <Y>` are split: Spotify target routes to `play_on_spotify`, other targets open first then play on YouTube. Spotify has no offline/unsigned way to auto-start a searched track, so Spotify opens with the song searched (not a claim of playback).
- **Wake (`voice_engine.py`):** removed loose wake words "sup", "ssup", "shup", "shuv", "eh", "yo", "pay" and the "sb" consonant skeleton. Only "shubh"-like words (shubh, shub, shuba, subh, ...) with a leading hey/hay/hi/hello trigger. "hey sup" and "hey ssup" no longer wake; "hey shove" stays as a mishearing of shubh.
- **Verification:** 131/131 unit tests pass (new tests: strict wake, YouTube first-video play, friendly URL replies, "app in my laptop" cleanup, compound open+play, Spotify app URI). Live checks: `resolve_youtube_video("shape of you")` returned a video ID; `spotify:search:shape of you` opened Spotify Premium on this PC. Real-voice test of the new flow is still pending.

---

## TD-030 — Spotify Playback, Close Commands, and Wake Misspelling Recovery (implemented)
- **Date:** 2026-12-31
- **Wake reliability (`voice_engine.py`):** added a conservative edit-distance fallback for the name token only when an explicit hey-like call word appears in the same transcript. The fallback accepts close Whisper substitutions while keeping `"hey sup"` and `"hey ssup"` from waking.
- **Spotify playback (`automation.py`):** `resolve_spotify_track_id()` first checks Spotify public search HTML and then Bing canonical Spotify track links. `play_on_spotify()` opens `spotify:track:<id>` for direct playback when an ID is found. If lookup fails, it opens `spotify:search:<query>` and starts a 4-second desktop playback fallback that presses Enter and the play/pause media key.
- **Close apps (`automation.py`):** explicit `close`, `quit`, or `kill <app>` commands now execute immediately through `close_app()` instead of waiting for confirmation. `requires_confirmation("close_app")` is false.
- **Close folders (`automation.py`):** added `close_folder()` and routing for `close folder <name>` and `close <name> folder`; visible Explorer windows matching the folder name receive `WM_CLOSE`.
- **Media controls (`automation.py`):** pause/resume/play/pause/next/previous/mute and volume commands use PyAutoGUI media keys.
- **Verification:** 134/134 unit tests pass, including close-app, close-folder, Spotify direct-URI, compound Spotify, media routing, strict wake, and wake misspelling checks. Live media pause routing and headless startup pass. Real microphone wake and live desktop window control still require spoken visual verification.

---

## TD-031 — Stop Ambient Follow-Up Commands and Scope Desktop Actions (implemented)
- **Date:** 2026-12-31
- **Evidence:** The live startup log showed the greeting followed by wake-free capture and transcript `"Sherb."`. Further TTS replies repeatedly launched follow-up capture, and ambient transcripts were routed into weather searches. Spotify track resolution returned no ID in this environment, but the fallback still sent delayed Enter/play-pause keys to whichever window was focused. Folder closing matched any visible window title by substring.
- **Voice (`voice_engine.py`, `chat_panel.py`):** TTS no longer arms follow-up capture by default. Only a response to an explicit wake-word or push-to-talk request may arm one five-second follow-up; a reply to that follow-up does not arm another. Startup greetings, typed replies, and failed TTS playback never arm capture. The engine exposes the capture origin through `last_capture_was_followup` so chat can consume the one-shot permission safely.
- **Spotify (`automation.py`):** removed the delayed, unscoped keyboard fallback. If a track ID cannot be resolved, the desktop app opens the Spotify search URI and the response asks the user to select a result rather than claiming playback. Requests such as `"play this song"` now ask for a title/artist instead of searching for the literal word `"this"`.
- **Folder closing (`automation.py`):** named-folder close commands now route through the folder closer. Window handling filters for `explorer.exe` and exact folder-title matches instead of sending `WM_CLOSE` to any window whose title contains the folder name.
- **Verification:** 141/141 tests pass, including a regression for transcript routing (which previously raised an `AttributeError`), one-shot follow-up permissions, safe Spotify fallback, vague song clarification, `close Downloads`, and excluding non-Explorer windows. Headless startup and live overlay startup pass; the live startup log has no follow-up capture after the greeting. Real wake-word accuracy and Spotify playback remain user-acceptance items.

---

## TD-029 — Runtime Hardening and Polished Package Compatibility (implemented)
- **Date:** 2026-12-31
- **Application context (`app_awareness.py`):** the polling loop now treats either process-name or window-title changes as a context update. This fixes stale AI/screen context when a browser or editor stays in the foreground while the open tab/document changes.
- **Memory lifecycle (`memory_engine.py`):** `start()` is now idempotent while a connection is open, and `stop()` closes and clears the connection under the existing lock only when one exists. Repeated starts/stops no longer leak or double-close SQLite connections.
- **Piper package compatibility (`voice_engine.py`):** TTS loading now imports `PiperVoice` and `download_voice` from `piper_tts`, matching the installed `piper-tts 1.9.3` package and removing use of the deprecated/diagnostically unresolved `piper.voice` namespace.
- **Pylance validation:** Piper/TTS and TTS syntax diagnostics are clean. The remaining Windows module-source diagnostics for `win32gui`/`win32process` are interpreter/source-resolution limitations, not runtime import failures; live imports work through `pywin32`.
- **Verification:** 133/133 unit tests pass after adding two focused regressions. Live Ollama chat returned `ready`; screen capture produced a 173 KB base64 JPEG payload and local vision analysis returned a result; Piper TTS loaded and the real app started with memory, Ollama, app awareness, Piper, Whisper/CUDA, behaviour, and the wake mic stream all initialising cleanly.

---

## TD-032 — Diagnose Wake Matches and Clarify Unspecified Playback Requests
- **Date:** 2026-12-31
- **Evidence:** A routing probe reproduced `execute("play the song")` passing `"the"` to YouTube search after stripping `"song"`. Runtime logs also contained the command transcript `"YouTube open Spotify"`, which the voice intent gate did not recognize as a command.
- **Wake diagnostics (`voice_engine.py`):** keep the existing wake thresholds unchanged until a representative real-microphone sample is available. Log the exact transcript and Whisper `avg_logprob` / `no_speech_prob` values for each actual wake match.
- **ASR cleanup (`voice_engine.py`):** remove a leading `"YouTube"` / `"you tube"` only when the remaining transcript begins with a recognized command or question. This addresses the observed fused wake-name transcription without treating ordinary YouTube mentions as wake words.
- **Playback clarification (`automation.py`):** pass the full play request to the existing YouTube helper so it can detect vague phrases before removing suffix words. Unspecified titles such as `"the song"`, `"a song"`, or `"the track"` now ask for a title instead of searching or auto-playing an unrelated result.
- **Verification:** 145/145 unit tests pass; `main.py --no-gui` passes. Pylance reports no new source errors. A live public lookup for `"Shape of You Ed Sheeran"` returned no Spotify track ID, so the honest fallback is search, not claimed playback. Real microphone activation and successful Spotify playback remain unverified.

---

## TD-033 — Close Applications Without Terminating Their Processes
- **Date:** 2026-12-31
- **Evidence:** `close_app()` used `psutil.Process.terminate()`, which can discard unsaved work. Installed PyWin32 reports `win32gui.PostMessage.__doc__` as `None`, so the close-request counter must not treat its return value as a success flag.
- **Decision:** enumerate process IDs matching the explicit app name, then post `WM_CLOSE` only to visible, unowned top-level windows for those PIDs. Owned dialogs (including save prompts) are skipped. Never fall back to process termination; report an error if no visible app window can be closed.
- **Verification:** a focused test confirms only the matching unowned window receives `WM_CLOSE`, no process is terminated, and a process without a visible window returns an explicit error. The Win32 APIs/constants import in the selected Windows environment. Real save-prompt behavior still needs desktop acceptance testing.

---

## TD-034 — Discard Wake-Only ASR Repetition
- **Date:** 2026-12-31
- **Evidence:** Live logs showed a matched wake transcript `"Hey Shub."`, followed by a wake-window command transcript `"YouTube."` and a full-capture transcript `"YouTube."`. Because the full-capture result bypassed the wake-window intent filter, the bare-site automation opened YouTube even though no command followed the wake phrase.
- **Decision:** In wake-initiated captures only, discard and log an exact `"YouTube"` / `"you tube"` transcript. Do not discard PTT text or transcripts that contain additional request words.
- **Verification:** Regression test exercises the final wake-capture callback path with `"YouTube."` and confirms no transcript is dispatched. 145/145 tests pass; headless startup succeeds. The microphone sequence was observed before the fix; post-fix microphone acceptance remains pending.

---

## TD-035 — Root-Cause Revival: Silero VAD Wake Gate, Prompt Removal, Command & Lifecycle Fixes
- **Date:** 2027-01-01
- **Root causes found from live `logs/companion.log` and full code audit:**
  1. **Continuous hallucination spam in `voice_engine.py`:** Ambient mic RMS measured `0.01279` (floor `0.0067–0.0169`), while wake detection only skipped `rms < 0.004` and ran Whisper `base.en` with `vad_filter=False` every `0.35s`. This burned GPU continuously and filled logs with looping hallucinations (`"Okay. Okay..."`, `"I'm going to go ahead..."`, `"B-b-b-b..."`, `"I'm sorry..."`), drowning real speech.
  2. **Poisoning `COMMAND_PROMPT`:** Command STT passed `initial_prompt="Commands: open YouTube, open Chrome..."`, directly causing Whisper to hallucinate `"YouTube."` and `"YouTube open Spotify."` (TD-032/034 had only band-aided those outputs).
  3. **Wake `log_prob_threshold=-1.0`:** Live real matches (`"Hey Shub."`) had `avg_logprob=-1.30`, `no_speech_prob=0.06`.
  4. **Automation phrasing & safety bugs (`automation.py`):** `_clean_command()` truncated valid repeated-verb phrases (`"open the open source folder"`), missed real transcripts (`"Now play the song Argu."`, `"In Spotify app play the song RZU."`), lacked `spotify:` URI fallback inside `open_app("spotify")` for Store installs, and `open_app_or_site` executed random matching files via `os.startfile()` on misspelled/unknown app names.
  5. **Over-broad chat routing & overlapping requests (`chat_panel.py`):** `_is_screen_question()` hijacked `"what is this python error"` into `moondream`; `_is_online_request()` matched `"latest "` (`"show me the latest file"`); `_send()` didn't block overlapping calls while `_thinking` was True.
  6. **Config drift & lifecycle bugs (`ai_brain.py`, `screen_awareness.py`, `online_research.py`, `app.py`, `app_awareness.py`):** All three Ollama modules hardcoded `127.0.0.1:11434` instead of reading `ai.ollama_base`; `AiBrain` offline recovery ignored `ai.preferred_model`; `online_research.py` had duplicate `if "[1]" not in answer` branches; `app.py` stole focus (`activateWindow()`) on visible wake words, used `python.exe` instead of `pythonw.exe` in Windows auto-start, and wandered even when hidden; `AppAwareness._poll_loop()` ignored initial `self._current_process` / `self._current_title`.
- **Fixes applied:**
  - `voice_engine.py`: Added `_has_speech()` using bundled `faster_whisper.vad` (Silero VAD, verified working natively on Python 3.14.0, returns `[]` on silence and ambient noise) before wake Whisper calls; removed `COMMAND_PROMPT` (`None`); enabled `vad_filter=True` on wake STT with `log_prob_threshold=-1.5` and `WAKE_STRIDE_SEC=0.45`; kept `_noise_floor` capped to quiet non-speech frames (`< 0.025`); lowered `WAKE_RING_WAIT` from `1.8s` to `0.9s`.
  - `config/default_config.json` & `data/config.json`: Aligned `voice.wake_window_sec` to `3.0`.
  - `automation.py`: Fixed repeated-verb clause collapse, added conversational lead-in cleanup (`now`, `just`, `actually`, `so`), added `in/on spotify (app) play ...` + `"to spotify"` + `"the song "` prefix stripping, added `spotify:` URI fallback in `open_app()`, and removed random-file execution from `open_app_or_site`.
  - `chat_panel.py`: Guarded `_send()` while `_thinking`; tightened `_is_screen_question()` and `_is_online_request()`.
  - `ai_brain.py`, `screen_awareness.py`, `online_research.py`: Honored `ai.ollama_base` and `ai.preferred_model` on reconnect; removed duplicate source-append branch.
  - `app.py`, `app_awareness.py`: Preferred `pythonw.exe` for auto-start; stopped stealing focus on already-visible wake; paused `_Wander` when hidden; initialized `_poll_loop` from existing state.
- **Note on 3D character likeness:** `data/character_preview.png` confirms the character is genuinely 3D and matches the outfit conceptually, but remains blocky procedural geometry (not yet close to the reference photo's fidelity). Left untouched in this revival pass to prioritize making core voice/AI/automation rock solid first.

---

## TD-036 — Real Web Search (`ddgs`), Spotify Direct Track IDs, Full Windows App Discovery, Whisper `small.en`
- **Date:** 2027-01-01
- **Evidence from live session log (`11:07–11:19`) and probes:**
  1. **Search was returning total garbage:** `search_web("latest Python frameworks")` returned NDTV/AajTak Hindi news and random unrelated pages (`GA4 tag ID`, `RetroPie`, `safe search`); `lite.duckduckgo.com` returned a 15 KB bot page.
  2. **Spotify track lookup failed:** `open.spotify.com/search/...` and Bing HTML both returned `None` for `"Aarzu"`.
  3. **Missing installed apps:** `open_app()` did not query `Get-StartApps` (`shell:AppsFolder\<AppID>`), missing Store/UWP/Squirrel/PWA apps like Discord, Claude, ChatGPT, Cursor, Antigravity, Blender 5.3, Crunchyroll, Duolingo, etc.
  4. **Whisper `base.en` misheard Indian-English speech:** Live logs showed `"Discord"` → `"the squad"`, `"Task Manager"` → `"text maker"`, `"Grok AI"` → `"Grog AI"`, `"Hey Shubh"` → `"Hey, Shoop!"` / `"Hey Chub"` / `"Hey, Jub."` / `"He should"`, and `"He should close the Spotify app."` leaked the wake prefix into automation.
  5. **Active-app music routing:** After opening Spotify, saying `"Play Arzu"` routed to YouTube in Brave instead of Spotify.
- **Fixes applied:**
  - Installed **`ddgs==9.16.3`** (MIT, ₹0, zero API key, native Python 3.14 wheels) as primary backend for both `search_web()` (`online_research.py`) and `resolve_spotify_track_id()` (`automation.py`, verified returning `0wHYuCTWPntEgWiUVED4wB` for `"Aarzu"`).
  - Added cached `Get-StartApps` lookup (`_get_start_apps`, `_find_installed_start_app`) with exact, prefix/word, and conservative `difflib` fuzzy matching (`cutoff=0.78`) in `automation.py`.
  - Upgraded Whisper STT from `base.en` (74M) to **`small.en`** (244M, `CUDA/float16`, ~0.6 GB VRAM on RTX 3050 6 GB; pre-downloaded and verified), keeping `base.en` and `tiny` as fallbacks.
  - Added observed live wake variants (`shoop`, `chub`, `jub`) strictly beside clear `hey`/`hi`/`hello` call words; stripped residual misheard wake lead-ins (`he should`, `here's your`, `hey should`, `hi job`) before command verbs; stripped `"i want you to "`.
  - Passed `active_app` into `AutomationManager.execute()` from `chat_panel.py` so generic `"play <song>"` routes to Spotify when Spotify is active.
  - Expanded `_is_online_request()` with `"search about"`, `"search and tell me"`, `"find info on"`, `"tell me about"`, `"who is "`.
- **Dependencies added:** `ddgs==9.16.3` (`primp==2.1.0`, `lxml==6.2.1`), all free/open-source with Python 3.14 wheels.
- **Verification:** 154/154 unit tests pass (`17.600s`); live `ddgs` search returned 5/5 real Python framework articles and 5/5 real Spotify track IDs for `"Aarzu"`; `small.en` loaded on CUDA/float16.

---

## TD-037 — Compact Beats Overlay, Bottom Anchor, and Visible Tentacle Motion
- **Date:** 2027-01-01
- **Evidence:** The saved/default overlay size was 110×130, but `BeatsCharacterView` had a 180×240 minimum. A Qt offscreen probe confirmed the top-level window stayed 110×130 while its child remained 180×240, clipping the character. The existing `±5°` sway changed 489 pixels in a 110×130 render; the new animation changes 741 pixels at a representative phase.
- **Decision and changes:**
  - Keep the configured 110×130 default and apply a matching 90×110 minimum to both the overlay and character child so the view fits instead of clipping.
  - Place the initial and double-click return position 8 px above the available screen bottom.
  - Pin vertical position before the listening/speaking pause, so voice activity stops horizontal drifting but does not pull Beats away from the bottom. Manual dragging remains temporarily exempt.
  - Increase the five tentacles' sinusoidal sway from ±5° to ±12°.
  - Make the startup status log renderer-neutral; the visible character is the user-directed QPainter/SVG Beats design, not Qt Quick 3D.
- **Verification:** 157/157 tests pass. Added regressions for actual 110×130 parent/child widget geometry, bottom anchoring while active (and no pinning mid-drag), and rendered pixel change from tentacle motion. Python compilation and `git diff --check` pass. A normal GUI run remained visible after more than 20 seconds; Windows reported a 110×130 visible window 9 px above the work-area bottom. GUI smoke startup logs `110x130`; its test window closes but the process remains because tray operation disables `quitOnLastWindowClosed`.
- **Limitations:** Sustained visual acceptance on the user's desktop is pending. The prior `rootObject` exceptions are absent from the current smoke run; that does not itself establish the cause of any future disappearance.

## TD-038 — High-Contrast Activity Feedback and Listening Cues
- **Date:** 2027-01-01
- **Requirement:** Make Beats' listening state easy to see, signal when listening starts/stops, and show progress while the assistant thinks, searches, or analyzes the screen without unexpectedly opening chat.
- **Decision and changes:**
  - Use a distinct high-contrast aura color and compact status badge for listening, thinking, searching, and screen analysis.
  - Play separate rising and falling short tones at listening start and stop; deduplicate lifecycle notifications so a single capture does not produce repeated cues.
  - Route local inference, online research, and screen analysis into the visible character state; pause idle wandering during these active states.
  - Keep chat hidden for voice requests; the character itself provides progress feedback.
- **Verification:** Added focused tests for rendered activity-state visibility, distinct cue waveforms, progress feedback without opening chat, and listening callback deduplication. All 161 tests pass; the 7 focused Beats tests pass without the deferred Qt test signal error. `py_compile` and `git diff --check` pass.
- **Limitations:** Audio and microphone behavior have not been acceptance-tested live. The running app was restarted to load the changes; desktop visual acceptance remains pending.

## TD-039 — “Hey Beats” Wake Phrase and Conservative Wake Matching
- **Date:** 2027-01-02
- **Evidence:** Recent wake logs showed speech windows being transcribed as unrelated phrases, while broad Shubh-specific sound-alike matching could accept a wake-like phrase embedded late in a longer sentence. Whisper segment confidence was logged but not used to decide whether to start capture.
- **Decision and changes:**
  - At the user's choice, set the default and saved wake phrase to **“Hey Beats”**, with only explicit “Hey Beets” and “Hey Beat” transcription aliases. “Cool” was not selected because it is a common standalone word.
  - Match the configured phrase only within the first two transcript tokens, so a phrase appearing later in surrounding conversation does not wake the app.
  - Require Whisper `avg_logprob >= -1.5` and `no_speech_prob <= 0.4` before starting a wake capture.
  - Keep the existing rolling Whisper recognizer and same-stream capture; strip the new phrase before dispatching one-breath commands.
- **Verification:** Added regressions for exact/alias wake phrases, old and late-position phrase rejection, confidence filtering, and stripping the new phrase before a one-breath command. The full suite passes: 161/161 tests; Python compilation and `git diff --check` pass.
- **Limitations:** After restart, the live log recorded “Hey, beats” with `avg_logprob=-0.76`, `no_speech_prob=0.01` and entered capture, which ended with an empty transcript. This shows the wake candidate passed the new gate, but does not confirm the user intentionally spoke it or that one-breath command capture works live. Confirm both before further tuning.
