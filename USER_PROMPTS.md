# USER PROMPTS HISTORY

Chronological, permanent record of explicit user instructions, requirements, corrections, and approvals for the Personal AI Desktop Companion project.

---

## Entry 1 — 2026-12-29T14:08:13+05:30 (Initial Specification & Instructions)

**Context:** Project kick-off in empty workspace `c:\Users\shubh\Documents\AI companion`.

**Uploaded Asset:**
- Official character reference image uploaded as `media_1798533482540_126fdfa1.jpg` (705,320 bytes, verified JPEG `FF D8 FF E0` signature).
- Copied verbatim (unmodified) to `assets/character/reference/ai companion shubh.jpg`.
- Note: The PRD text refers to `assets/character/reference/ai companion shubh.webp`; the original uploaded file arrived as `.jpg` and was preserved without silent re-encoding or renaming the extension.

**Visual Reference Observations (from supplied image):**
- Stylized 3D young male cartoon character, waving with right hand, left hand in pocket.
- Wavy medium-length dark hair parted in the middle.
- Black rectangular sunglasses (slightly translucent, showing dark eyes) and friendly smiling expression.
- Dark charcoal/black zip-up bomber/jacket over a dark hoodie.
- Light grey sweatpants with drawstrings and white swoosh logo on left thigh.
- Black-and-white low-top sneakers (Dunk-style).
- Note: Subtle sparkle watermark in bottom-right corner of the reference photo is NOT part of the character design.

**Supplied Documents (preserved in full in repository):**
1. **Product Requirements Document (PRD) v1.0** — preserved verbatim in `PRD.md`.
2. **Multi-Agent Development and Handoff System** — preserved in `AGENT_INSTRUCTIONS.md`.
3. **Master AI Agent Instructions** — preserved in `AGENT_INSTRUCTIONS.md`.
4. **Incremental Development and Phase-by-Phase Engineering** — preserved in `AGENT_INSTRUCTIONS.md`.

**Key Non-Negotiable Constraints Explicitly Stated:**
- Target: Windows 10/11, offline-first, modular, local AI, Python.
- Budget: ₹0 completely free (no paid APIs, subscriptions, paid cloud, paid assets, or trial dependencies).
- Hardware: 16 GB RAM, NVIDIA GTX/RTX 3050 (6 GB VRAM), Intel Core i5 13th Gen.
- Character must be genuinely 3D and faithful to the supplied reference image.
- Auto-start with Windows, transparent desktop overlay, voice + wake word + text, local AI + local memory (SQLite) + app/screen awareness + computer automation + autonomous behaviour engine + optional online research with Playwright when internet is available.
- Privacy-first: local storage, no automatic screenshot uploads, visible monitoring status, private app exclusions, explicit confirmations for destructive/external actions.
- Incremental development: one task at a time; wait for user approval between major phases.

---

## Entry 2 — 2026-12-29T14:14:31+05:30 (Phase 1 Approval)

**User Prompt (verbatim):** `ok start  yes`
**Decision:** Approved continuing Phase 1 — Project Foundation.

---

## Entry 3 — 2026-12-29T15:22:13+05:30 (GitHub Repository Created)

**User Prompt (verbatim):** `i have created a repo for it`
**Attached Screenshot:** GitHub repository `https://github.com/Cold-artist/AI-companion` (Public, branch `main`).
**Action:** Added `origin` remote, integrated `origin/main`, pushed local `main`.

---

## Entry 4 — 2026-12-29T15:24:55+05:30 (Git Data & Secret Safety)

**User Prompt (verbatim):** `yes nake sure that the data should be safe wgile u push the code to git including api and other mojar`
**Requirement:** Strictly protect all private/local data, API keys, tokens, credentials, screenshots, recordings, and databases before every Git commit/push.

---

## Entry 5 — 2026-12-29T15:29:22+05:30 (Clean Handoff Requested)

**User Prompt (verbatim):** `can u do that stuff in 25 tokens plus before leaing the task u also need to update the file so next agent can pull the work from where we left if u can do that in thta much its good or just leave and update it`
**Action:** Updated HANDOFF.md, committed, pushed. Did not start Phase 2 under tight token budget.

---

## Entry 6 — 2026-12-29T15:32:34+05:30 (Mandatory Low-Token Handoff Rule)

**User Prompt (verbatim):** `also i also want that make sure to updATE this that every agent need to update that before it goes to zero tokens so it dont create any problems in mid`
**Requirement:** Every AI agent must proactively update HANDOFF.md (plus USER_PROMPTS.md / TECHNICAL_DECISIONS.md as needed), verify secret-free state, commit, and push **before** hitting zero tokens/context.
**Action:** Added mandatory proactive low-token checkpoint rule to `AGENT_INSTRUCTIONS.md` Section 14.

---

## Entry 7 — 2026-12-30 (Proceed with PRD and Agent Instructions)

**User Prompts (verbatim):**
> ok start building
> do everything as mention in instrction and prd
> ok just start working on it man

**Requirement:** Proceed with implementation according to the PRD and agent instructions. Maintain the one-task/one-phase-at-a-time workflow.

---

## Entry 8 — 2026-12-30 (Movable Character)

**User Prompt (verbatim):** `bro u should know that character is movable not just in same position u getting it and just complete this and move to enext phase according to prd`
**Requirement:** The desktop character must be movable (draggable). Progress through PRD phases in order.

---

## Entry 9 — 2026-12-30 (Advance Only When Current Phase Is Complete)

**User Prompt (verbatim):** `ok if its done move to next phase`
**Requirement:** Advance to the next PRD phase only after the current phase is actually complete.

---

## Entry 10 — 2026-12-30 (Complete Phase 2 and Continue)

**User Prompt (verbatim):** `sure do it and complete it`
**Requirement:** Finish the current authorized character integration work and continue to the next PRD phase once Phase 2 is complete.

---

## Entry 11 — 2026-12-30 (Continue Phase 3)

**User Prompt (verbatim):** `sure go for it buddy`
**Requirement:** Continue the authorized Phase 3 animation work.

---

## Entry 12 — 2026-12-30 (Complete Phase 3 Work)

**User Prompt (verbatim):** `yaa go lets complete it`
**Requirement:** Continue and complete the active Phase 3 animation work according to the PRD.

---

## Entries 13–28 — 2026-12-30 (Continuation entries, Phase 3 through Phase 4 start)

Multiple "next step", "go for it", "move to next phase" prompts authorising continuation of Phase 3 animation tasks (gait refinement, expressions, blink, eye motion, sitting, sleeping, talking/listening) and Phase 4 start (desktop overlay).

---

## Entry 28 — 2026-12-30 (Advance to Phase 4)

**User Prompt (verbatim):** `cmmon move to other pahse after completing this`
**Requirement:** Complete Phase 3, then move to the next PRD phase (Phase 4).

---

## Entry 29 — 2026-12-30 (Continue Phase 4 from handoff)

**User Prompt (verbatim):** `yeaa sure man start from where the agent left and work proffesionally and as instructed`
**Requirement:** Resume Phase 4 from the previous agent's stopping point. Complete all remaining Phase 4 items: system tray, hide/show, corner resize, Windows auto-start.
**Action:** All Phase 4 items completed. 11 tests pass. Committed `8dfa4a3` and pushed.

---

## Entry 30 — 2026-12-30 (Phase 5 + Install Ollama + Phase 6)

**User Prompts (verbatim):**
> sure man go for it
> move to next phase also install ollama and pick the best one model thatt works everytime and without hiting liits

**Requirement:** Start Phase 5 (Local AI), install Ollama, select the best model for the hardware, then proceed to Phase 6 (Voice System).
**Action:**
- Phase 5: AI brain + chat panel built. Ollama installed; `qwen2.5:3b` selected and confirmed (1.9 GB, RTX 3050, <2 s, no context-limit issues). End-to-end inference test passed.
- Phase 6: Voice engine built (`voice_engine.py`) — faster-whisper STT, piper-tts TTS, openwakeword retained. Chat panel updated with mic button + TTS toggle. 19/19 tests pass. Committed `c6ce792`, `35925ed`.

---

## Entry 31 — 2026-12-30 (Change wake word to "hey shubh" + Phase 7)

**User Prompt (verbatim):** `aye it should come from hey shubh is it possible to put this insted jarvis and go for next phase`
**Requirement:** Replace "hey jarvis" with "hey shubh" as the wake word. Proceed to Phase 7.
**Action:**
- Wake word replaced: Whisper-based rolling-window detector (2-second window, 1-second stride) checks transcript for "hey shubh". Fuzzy Levenshtein matching (tolerance 2) handles variants. Phrase is config-driven via `voice.wake_phrase`.
- Phase 7: Memory engine built (`memory_engine.py`) — SQLite WAL, conversations + memory_items tables, context injection into AI prompts, full CRUD API. 43/43 tests pass. Committed `144f78f`, `c7618d9`.

---

## Entry 32 — 2026-12-30 (Phase 8)

**User Prompt (verbatim):** `move to next ahse as per prd`
**Requirement:** Start and complete Phase 8 — Application Awareness as per PRD.
**Action:** Built `app_awareness.py` (pywin32 + psutil foreground window detection, 13 app categories, 50+ process name mappings, context injection, character state reactions). `AiBrain.set_app_context()` added. 51/51 tests pass. Committed `c59c135`.

---

## Entry 33 — 2026-12-30 (Handoff update before token end)

**User Prompt (verbatim):** `just update everything in the files so when ur token ends other ganet can work form where ul eft`
**Requirement:** Fully update HANDOFF.md, USER_PROMPTS.md, and TECHNICAL_DECISIONS.md so the next agent has a complete, accurate, self-contained starting point.
**Action:** All five mandatory documents updated. Committed and pushed.

---

## Entry 34 — 2026-12-30 (Phase 9 — Screen Awareness)

**User Prompt (verbatim):** `so just read all the files and understand what needs to be done and see if u can do that task`

**Requirement:** Read all project documents, understand the pending work, and implement it if possible.

**Action:** Implemented Phase 9 — Screen Awareness:
- Added `screen_awareness.py` (mss capture, Pillow JPEG, Ollama vision via `moondream:latest`, privacy controls, optional periodic analysis).
- Added `screen_awareness.*` config keys; added `mss` + `pillow` to requirements.
- Wired chat panel (📸 button, screen-question routing, status label) and context menu (Analyse screen, Screen awareness toggle, Pause screen awareness).
- Pulled `moondream:latest` (1.7 GB) and verified live screen capture + analysis.
- 60/60 tests pass. Updated HANDOFF.md and TECHNICAL_DECISIONS.md (TD-014).

---

## Entry 35 — 2026-12-30 (Phase 10 — Online Intelligence + Push to GitHub)

**User Prompt (verbatim):** `yes fo for next pjhase as the prd and all files as given  also u have to push everything to my git repo also cold-artist is my name and repo name AI-companion`

**Requirement:** Implement Phase 10 per PRD, then push all work to `Cold-artist/AI-companion`.

**Action:** Implemented Phase 10 — Online Intelligence:
- Added `online_research.py` (internet check, DuckDuckGo HTML search, page text fetch, Playwright Chrome automation, local LLM summary with sources, offline honest message).
- Added `online.*` config keys; added `playwright` to requirements.
- Wired chat panel (online request routing, `search_online`, `online_ready` signal) and context menu ("Search the internet").
- 72/72 tests pass. Live search + qwen summary + live Playwright Chrome check passed.
- Updated HANDOFF.md and TECHNICAL_DECISIONS.md (TD-015). Committed and pushed to `origin/main`.

---

## Entry 36 — 2026-12-30 (Phase 11 — Computer Automation)

**User Prompt (verbatim):** `sure go for it`

**Requirement:** Continue to the next PRD phase (Phase 11 — Computer Automation).

**Action:** Implemented Phase 11:
- Added `automation.py` (open/close apps, file search, folders, projects, URLs, form fill, typing/mouse, safe calculator, reminders, permission confirmation flow).
- Added `automation.*` config keys; added `pyautogui` to requirements.
- Wired chat routing (including `yes`/`no` confirmations), context-menu "Open application" and "Search files", reminder notices.
- 88/88 tests pass. Updated HANDOFF.md and TECHNICAL_DECISIONS.md (TD-016). Committed and pushed to `origin/main`.

---

## Entry 37 — 2026-12-30 (Phase 12 — Behaviour Engine + When can I see the companion)

**User Prompt (verbatim):** `sure go for it also when will  i be able to see my comapanio n on screen`

**Requirement:** Implement Phase 12 — Behaviour Engine per PRD. Also answer when the character will be visible on screen.

**Action:** Implemented Phase 12:
- Added `behaviour_engine.py` (moods, greeting, sleep/wake on inactivity, idle posture changes, app-activity reactions, task celebration, break reminders).
- Added `behaviour.*` config keys; wired Qt signal bridge for character states/expressions, chat activity hook, app-change hook.
- 101/101 tests pass. Updated HANDOFF.md and TECHNICAL_DECISIONS.md (TD-017). Committed and pushed to `origin/main`.
- Answered: character overlay already runs from Phase 4; launch with `& '.\.venv\Scripts\python.exe' main.py`.

---

## Entry 38 — 2026-12-30 (Run app + Phase 13 — Optimisation & Stability)

**User Prompt (verbatim):** `.\.venv\Scripts\python.exe main.pyruun this as usaid also go for 13 phase if 12 phase is completed properly`

**Requirement:** Run the app with `main.py` as described. Proceed to Phase 13 if Phase 12 is complete.

**Action:**
- Ran `main.py`; checked log and desktop screenshot. Found and fixed Piper TTS API error (`data_path` / `to_stream` removed in piper-tts 1.9.3). Downloaded TTS voice model; verified synthesis (2.02 s PCM).
- Phase 13: improved character framing (scale 0.95, camera z=10.5), lowered antialiasing to Medium, added `ai.keep_alive` (5m), added stability/regression tests.
- Restarted app; log clean (Piper loaded, Whisper loaded, wake word listening, behaviour greeting). Screenshot confirms character visible and larger.
- 109/109 tests pass. Updated HANDOFF.md and TECHNICAL_DECISIONS.md (TD-018). Committed and pushed to `origin/main`.

---

## Entry 39 — 2026-12-30 (Character likeness fix, chat/TTS check, next-phase polish)

**User Prompt (verbatim):** `bro i want everything as prd prfect also this one comapnion can talk and also dont respond and its not looking like what i give the pic man also go for netx phase`

**Requirement:** Make everything PRD-perfect. Fix companion talking/responding issue. Make character look like the supplied reference image. Continue with the next phase.

**Action:**
- Verified text chat replies via live ChatPanel + qwen2.5:3b test. Added chat auto-open/raise on voice listening, transcript, and AI responses so spoken replies show on screen; Piper TTS was fixed in Phase 13 so speech works.
- Rebuilt the 3D character (Blender script v2) to match the reference: chibi proportions, wavy center-parted dark hair, black rectangular sunglasses, smile, bomber jacket over hoodie, grey baggy sweatpants with drawstring and white swoosh, black-white sneakers, waving right hand, left hand in pocket. Fixed `convert_for_qt.py` for zero-position Balsam meshes and updated pivots. Regenerated 110 mesh assets. Updated QML camera/scale/mouth/brow positions.
- Post-phase polish (all 13 PRD phases were already complete): mouse-gaze (`lookYaw`/`lookPitch` + cursor timer), memory viewer dialog in tray/context menus, QML idle sway cleanup.
- 110/110 tests pass. Restarted app; log clean; desktop screenshot confirms the new character on screen. Updated HANDOFF.md and TECHNICAL_DECISIONS.md (TD-019). Committed and pushed to `origin/main`.

---

## Entry 40 — 2026-12-30 (Character polish and fixes: no sleep/sit, no waving, working voice/commands, desktop walking, smaller, reference match)

**User Prompt (verbatim):** `1 . ( remove all the things of its like slepping and sitting they are not looking good ) 2 . ( i dont want hiis ome hand up and down its loooking so cheap it must be just casully walking or looking up to my tab what im doing ) 3. ( its not working as we planned it doesnt respond to me man and nothing working like if i speka hey shubh open up my youtube or find jobs for me with filters nothing ) 4 . ( imp its must fully 3d and walking left right top botoom not just like being in a same place and only leg are moving object is in one place ) 5 . (make it some small ) 6 . let me put a pic of what i want in git and see thta pic and that i need i dont want changes in that pic exactly that ) go in assest character one file and open the refrence one folder its an image in that and thats what i want exactly`

**Requirement:** Remove sitting/sleeping; remove waving hand; make wake-word voice commands and "find jobs" work; make the character walk around the desktop (left/right/up/down) in 3D; make it smaller; match the reference image.

**Action:**
- Rebuilt the character (script v3) with arms resting naturally (no raised waving arm), no stool, larger rounded sunglasses, cleaner face, tapered baggy pants, chunky sneakers, reference hair/jacket/swoosh. Converted to 94 Balsam meshes; pivots updated.
- QML: only idle/walking/listening/talking; removed sitting/sleeping/waking/stool; scale 0.68; walk cycle; `walkYaw`; gaze kept.
- App: window default 260×300; `_Wander` walks the overlay across the desktop; context menus trimmed.
- Behaviour engine: no sleep, waking, sitting, or sleepy mood.
- Voice: CUDA Whisper verified with CPU fallback; 4 s wake windows with prompt + RMS gate; phonetic wake matching; one-breath commands; wake-prefix stripping; VAD crash removed; adaptive silence threshold.
- Automation: site map for "open up my youtube", "open my github", "go to linkedin", domains.
- Online: Bing HTML search (DDG was 403), Bing browser search, job-board links for job requests, query cleaning.
- 117/117 tests pass. App ran and screenshots showed the smaller character walking across the desktop. Updated TECHNICAL_DECISIONS.md (TD-020). Committed and pushed to `origin/main`.

---

## Entry 41 — 2026-12-30 (No chat auto-open, no random speech, listening aura + chime, smarter commands)

**User Prompt (verbatim):** `bro first of all i dont want its chat box open agagin and again and its start randomly speaking not on my command aslo its not listenning anything that open my browser my this or that 1 . ( it just speak and respond and when i speak it must just listen and do whatever i want ) 2 . ( when i speak make a small aura type thing around it while listening which make opening sound that i know and dont make that chat companion open up for that its irratating ) 3 . ( its strted speaking randomly on its own and if its listenning then onlyt hat or when speaking saying words repeadtly ) 4 .( make it smarter man its to annoying it doesnt perform any task) 5 . ( it only respond when i speak and it must just say hello what can i do for u today) also make it smart and an actuall ai companion which can do anything over my screen on command`

**Requirement:** Chat must not auto-open; no random speech; listen and act on voice commands; small aura + opening sound while listening; fix repeated words; perform real tasks; fixed greeting "Hello, what can I do for you today?".

**Action:**
- ChatPanel no longer auto-shows on wake, transcript, or replies; only tray/right-click "Open chat" opens it. Behaviour/reminder notices use a silent bubble signal (no speech).
- Fixed greeting: `GREETINGS` is now the single line; app speaks it once when TTS is ready.
- Voice engine: wake loop drains queued audio after trigger/capture/speech and waits for a post-TTS cooldown, stopping re-trigger and repeated words; `speak()` skips duplicate lines within 1.5 s; added `on_listening_end` UI reset.
- QML: pulsing aura around the character while listening; removed the Listening/Speaking text plate. App plays a short two-tone chime on listen start; animation idle state now applied correctly.
- Automation: filler cleanup; YouTube/Google search and "play X on youtube"; folders/files; media/volume keys; screenshot; show desktop, lock, copy/paste/undo/save, tabs, scroll; time/date. Updated AI system prompt to know its capabilities and answer briefly for speech.
- 117/117 tests pass. Command routing checked with mocks; QML loaded clean in smoke run. Updated TECHNICAL_DECISIONS.md (TD-021). Committed and pushed to `origin/main`.

---

## Entry 42 — 2026-12-30 (Wake word shows the hidden companion again)

**User Prompt (verbatim):** `so hAVE U CCOMPLETED WHAT  igive and also i want if i press or remove the companion just by if i say hey shubh it should display again .`

**Requirement:** Confirm the earlier six fixes are done; make saying "hey shubh" show the companion again after it is hidden or minimized.

**Action:**
- Connected the listen-start/wake signal to `_show_on_wake()` in `app.py`: restores a minimized window with `showNormal()`, shows a hidden window, and raises/activates it.
- 117/117 tests pass. Updated HANDOFF.md and TECHNICAL_DECISIONS.md (TD-022). Committed and pushed to `origin/main`.
- Noted limit: "Exit companion" quits the app, so wake detection is off after a full exit; "Hide companion" keeps the app listening in the tray.
- Fix: added the missing `listening_ended` signal on `_ResponseBridge` after a live launch crashed in `ChatPanel.__init__`. Relaunched successfully; 117/117 tests pass.

---

## Entry 43 — 2026-12-30 (Voice commands were not working; typed text looked like listening)

**User Prompt (verbatim):** `cmmon man its not working as it should do also its not listening to my voice i noticed when i mm writing something in u its starting automatically not by the voice  1 . ( make it start like alexa when we say hey alexa it started same i need with it but with shubh name ) 2. ( it still not working on my voice commands normally and doing nothing not opening nothing its just like dumb comapnion walking on screen with nothing not even talking back normally just being targetted whwn i type something in u`

**Action:**
- Voice engine: unified wake detection and command capture on one mic stream (second stream caused empty transcripts); require "hey" + name; added base.en command model, command prompt, VAD, repeat cleanup, filler stripping; fixed capture timeout when audio stalls.
- Chat panel: typed messages no longer show the listening state/aura.
- Automation: strip "Hey," / "Let's" prefixes; YouTube aliases; "open up a YouTube".
- Restarted app (one instance), 117/117 tests pass, fake wake-loop check passed. Updated TECHNICAL_DECISIONS.md (TD-023).

---

## Entry 44 — 2026-12-31 (Still not useful: random listening/speaking, voice not recognized, nothing opens)

**User Prompt (verbatim):** `cmmon man its still not usefull and randomly starting its speaking and again and again ita listening is targeteed even when i dont speak and the main problem it still dont recognize the voice when i said that also 1 ( its not opening any apps or folder or anything just saying tell me the path ) 2  . ( its not able to browser anything or do something useful its like an bug roaming over my screen and doingg nothing its not so smart its so idiot and not capable of doing something`

**Action:**
- Wake word: removed the "Hey Shubh." prompt that made Whisper hallucinate the wake phrase on any noise; strict hey + shubh-like matching; removed fuzzy edit-distance fallback; strict STT thresholds.
- Capture: wake window is reused for one-breath commands; if it has only the wake phrase, wait for a fresh sentence; silence is never transcribed; longer cooldown after speech.
- Automation: find installed apps via registry App Paths and Start Menu shortcuts; open folders by simple name; strip spoken tails; bare site/app names run directly; added Brave/browser/note pad aliases.
- AI prompt: no fake "I opened it" claims.
- 119/119 tests pass; fake-mic capture checks pass; routing checks pass. Updated TECHNICAL_DECISIONS.md (TD-024). Real-mic test still pending.

---

## Entry 45 — 2026-12-31 (Still not listening to my voice; lost aura; just roaming)

**User Prompt (verbatim):** `bro its still on the same page not listening my voice or coomand to trigger its listening and it has also lost its aura and other stuff now its doind nothing just roaming what did u even di`

**Action:**
- Diagnosed from logs: after TD-024 the mic produced no wake hits; tiny CPU model missed the voice and was too slow.
- Enabled GPU Whisper on Windows: installed `nvidia-cublas-cu12` + `nvidia-cudnn-cu12`, added their DLL folders to PATH at startup via `_enable_cuda_dlls()`.
- Switched wake and command STT to `base.en` on CUDA/float16 (CPU fallback), wake window 2.0 s, stride 0.35 s, strict matcher kept.
- Verified synthetically: all "Hey Shubh" test phrases detected at ~0.05 s; silence/noise do not wake. Restarted app; log shows base.en CUDA loaded, no false wake. Updated TECHNICAL_DECISIONS.md (TD-025).

---

## Entry 46 — 2026-12-31 (Voice command and aura still not working; clueless)

**User Prompt (verbatim):** `the voice command and its aura is not working man wtf are u doing bro its to clueless`

**Action:**
- Logs after TD-025 showed zero wake transcripts. The wake loop loudness gate (0.018 RMS, raised by room noise) was dropping the user's voice before Whisper.
- Removed the loudness gate for wake detection; only RMS < 0.004 (digital silence) is skipped. Added live transcript logging, a 30 s mic level line, and a no-audio warning.
- Restarted app; log now shows mic level and transcripts. Tests pass. Updated TECHNICAL_DECISIONS.md (TD-026). Real-voice test pending.

---

## Entry 47 — 2026-12-31 (Screen awareness, app opening, clearer wake, follow-up talk, music/YouTube)

**User Prompt (verbatim):** `okey man so the thing its only opening things on whatsapp and also not capable of oenong things like the app and cant see aand tell whats going on my screen 1 . ( it can also see screen and telll whats going on and what i am doing or whta i opened ) 2 . ( as u said to test andopen notepad it cant ) 3 . ( make it accesible my screen to and can tell what i am doing ) 4 . ( its not opening on hey shubh its openng on hey ssup thats also good but make it like mpre clear that it can listen more cleary and trigger ) 5 ( when i ask something its just telling 2 word and saying wanna know more so it must listen than but its not and again i ahve to trigger by saying hey ssup take care of it ) and make it open my all app ans stuff also it can work on that like playing music what i want or open youtube viids`

**Action:**
- Fixed repeated-command failure ("open up the Notepad open the Notepad open Notepad") that broke app opening; fixed "open file manager" being treated as a file search; added more app aliases and desktop-app-first fallback to web for WhatsApp/Spotify.
- Added "play music", "play X on spotify", and cleaner YouTube song/video searches.
- Broadened screen questions ("what am I doing", "what did I open", "what is going on", "what is this"); screen answers now name the active app and window title.
- Added "ssup"/"shuv"/"shoobh" wake variants, repeat cleanup, filler/noise rejection for the wake window, and 5 s follow-up listening after each spoken reply (no wake word needed).
- AI prompt now gives full 2–4 sentence answers and never ends with "want to know more?".
- 126/126 tests pass. Restarted app; log shows follow-up listening captured a real question without the wake word. Updated docs (TD-027).

---

## Entry 48 — 2026-12-31 (No URL speech, any app/folder, open Spotify + play, strict wake)

**User Prompt (verbatim):** `still it has lot of problems like when its opening youtuve or anyting in browser it just need to say opened youtuve its speaking full url thats not good it needs to be for all 1 ( if i say open something it cant open my apps or folder in laptop ) 2 ( if i say open spotify and play this music it cant do that it should do it and play whatever i say ) 3 . its triggering when i say heyy sup and whatever remove all the trigerring one words till now and update to`

**Action:**
- Browser replies now use friendly names ("Opened YouTube.", "Opened Spotify.") and never speak URLs.
- Open targets drop spoken tails ("app in my laptop", "on my PC", "website", "in file explorer"); direct paths, user folders (incl. OneDrive), folder-name lookups, and file search all work from "open X". Replies use names, not full paths.
- "open spotify and play <song>" opens Spotify with the song searched; "open youtube and play <song>" / "play <song>" opens the first YouTube video with autoplay.
- Wake is strict "hey shubh" again: removed sup/ssup/shup/shuv/eh/yo/pay triggers; "hey sup" no longer wakes.
- 131/131 tests pass. Updated docs (TD-028).

---

## Entry 50 — 2026-12-31 (Spotify playback and app/folder close commands)

**User Prompt (verbatim):** `so work on remaning issue becox its not trigering nost of the time while calling him and his so stupid most of the task he cant perform 1 ( if i say open spotify and play this song it just search it cant play pause or even cant close the app its same for every app and folder ) first work all this`

**Requirement:** Improve wake reliability and make app/folder close plus Spotify play/pause controls work.

**Action:**
- Added a conservative one-character wake-name fallback beside a clear "hey/hay/hi/hello" call word, so common Whisper mishearings such as "shove" and "shoob" trigger without restoring loose greetings.
- Added direct Spotify track lookup with public page and Bing fallbacks; direct `spotify:track:<id>` URIs now launch playback when a public track ID is found.
- Added a short Spotify desktop keyboard fallback after `spotify:search:` so a search can attempt to select/play the first result.
- Added media play/pause routing for existing volume/media commands.
- Removed confirmation for explicit close-app commands; `close <app>` now terminates matching processes immediately.
- Added `close folder <name>` and `close <folder> folder` routing for Explorer windows.
- Added focused close and folder tests.
- 134/134 tests pass.

---

## Entry 49 — 2026-12-31 (Comprehensive polish audit and runtime hardening)

**User Prompt (verbatim):** `actually there are lot of flaws for now in this ai comapanion can uread all the code and make it perfect workinh ai comapnion with most polished version`

**Requirement:** Audit the full codebase and make the companion as polished and reliable as practical, without adding unrelated scope.

**Action:**
- Ran the complete 131-test baseline and project headless startup.
- Added Pylance workspace/import and diagnostics review plus live Python probes.
- Verified Ollama chat with `qwen2.5:3b`, live screen capture with `moondream:latest`, automation routing, app-awareness, and the Piper TTS API.
- Fixed window-title change detection in application awareness so the active document/tab title refreshes AI and screen context even when the process remains the same.
- Fixed SQLite memory lifecycle handling so repeated `start()`/`stop()` calls do not create or close the database twice unsafely.
- Updated TTS imports and package usage to the installed `piper_tts` namespace used by `piper-tts 1.9.3`.
- Added two focused regression tests for repeated memory lifecycle calls and title-change app events.
- 133/133 tests pass after the first polish pass.
- Live end-to-end checks passed for Ollama, screen capture, local vision analysis, Piper loading, automation routing, and full app startup.

---

## Entry 51 — 2026-12-31 (Repeated visible failures and PRD re-audit)

**User Prompts (verbatim):**
> open the ai i cant see
>
> bro really this is so stupid ai comaanion plz go through everything again and make it smart its doesnt work how it need to be worked its just like a bug on scrreen
>
> cmmon man u have make him more fool it cant even open up a thing and do something its more useleess now then ever its showing a unexpected error everytime if i ask or do something its stupid
>
> cmmon man do something its more dumber now it cant open anyting or do something again read the prd and instruction and code take urtime and execute it how it should work according to it

**Requirement:** Re-audit the voice/automation path against the PRD, address the recurring visible errors and requests that fail to execute, and keep real-world reliability claims tied to actual verification.

**Action:**
- Re-read the PRD, project instructions, handoff, technical decisions, and prompt history. Confirmed the previous `last_capture_was_followup` runtime crash fix is present and covered by tests.
- Reproduced a concrete playback routing bug: `"play the song"` was reduced to the search query `"the"`. It now asks which song/artist to play; vague requests no longer trigger an unrelated search/autoplay.
- Added a narrow cleanup for the observed Whisper transcript `"YouTube open Spotify"` and wake-match logs with exact transcript and segment scores. Wake thresholds were not changed without a representative live-microphone sample.
- Replaced app process termination with scoped `WM_CLOSE` requests to visible, unowned windows so the app can show its normal save prompt; tests verify non-target and owned windows are not closed.
- A live log exposed the wake-only transcript `"YouTube."` being routed as a bare-site command after `"Hey Shub."`; wake-initiated captures now discard that exact echo, with a regression test.
- 145/145 tests pass and headless startup succeeds; the GUI was restarted with TD-034. A live public lookup for `"Shape of You Ed Sheeran"` returned no Spotify track ID. Real microphone wake quality, actual Spotify playback, and save-prompt behavior remain unverified.

---

## Entry 52 — 2027-01-01T10:34:04+05:30 (Full Root-Cause Audit & Revival)

**User Prompt (verbatim):**
> hey buuddy first of all see the prd and all the documents again we have done a lot of things in other agents but the thing is not working as originally we planned go to roots and every code see and then revveive this stupid ai comapnion whiich is not doing anything

**Action:** Performed full read of PRD, HANDOFF, TECHNICAL_DECISIONS, USER_PROMPTS, every Python/QML source file, runtime `logs/companion.log`, and character preview renders. Identified and fixed the true root causes (see `TD-035`) instead of layering more string-stripping hacks.

---

## Entry 53 — 2027-01-01T11:18:47+05:30 (Live Test Failures: Apps, Spotify Track, Hearing, Search)

**User Prompt (verbatim):**
> cmmon its stupid as hell it cant perform any task in my screen it can only open notepad and spotify it cant open any other app or folder in my laptop its like to stupid also it can open spotify but cant play the song which i say also its hearing is not good manytimes also he is a fool it cant search anyting and telll me

**Action:** Analyzed live `logs/companion.log` (`11:07–11:19`), verified Bing HTML was returning random garbage (GA4/RetroPie/Hindi news) while `ddgs` returns 5/5 real results and real Spotify track IDs (`open.spotify.com/track/...`), verified `Get-StartApps` lists all Windows/Store/PWA apps, and upgraded Whisper STT to `small.en` (CUDA/float16) for Indian-English accuracy. See `TD-036`.

---

## Entry 54 — 2027-01-01 (Keep the Beats Octopus Small, Animated, and Near the Bottom)

**User Prompt (verbatim):**
> bro the charcter is coming live for a sec and then going off automatically also i want its size small not that big and its tenticles moving and it should be alays flating in bottom of screen like almsot bottom talking about the new one that i made wit hother agent

**Requirement:** Continue using the new Beats octopus character; keep it compact, visibly animate its tentacles, and keep it floating near the bottom of the screen.

**Action:** Corrected the child-widget minimum that clipped the 110×130 overlay, strengthened the tentacle sway, and kept the bottom anchor active while listening/speaking. Added focused Qt regressions; all 157 tests pass. A normal GUI run remained visibly anchored at the screen bottom for more than 20 seconds. The user still needs to confirm the visual appearance on their desktop.

---

## Entry 55 — 2027-01-01 (Make Listening and Thinking States Obvious)

**User Prompt (verbatim):**
> ok man everything is perfect but work on this 1 ( like its aura is of same color of its so its not visble ) 2 . (it should have 2 diff voice for like when lisyening command and when it stop listenning then off sort of so a person can know its not listening ) 3 ( imp sometimes if i ask something its taking sometime and then telling but i dont know it willl telll me or not so even whem he is thinking someting or serching do something so i should know ) work proffesionally

**Requirement:** Make the listening aura visible, give distinct start/stop audio cues, and communicate thinking/searching progress on the character.

**Action:** Added color-coded aura/status feedback for listening, thinking, searching, and screen analysis; distinct rising/falling listening tones; and callback deduplication. Progress feedback does not open chat automatically. Added focused regressions; all 161 tests pass. Live microphone/audio and desktop visual acceptance remain pending.

---

## Entry 56 — 2027-01-02 (Improve Wake Recognition and Change the Wake Phrase)

**User Prompt (verbatim):**
> hey i think we need to more work on this comapnion as his listening compatblites are to low or like his waking up one also its doenst listen in one go and when i open terminal i get to know that he is making he shubh to random words as ucan see terminal and search so eitehr we need to mkae it perfect or make it waking sound to normal like cool cox it can identify that easliy without changing what do u say first lets work on this only

**Choice:** `beats` (change the wake phrase to “Hey Beats”).

**Requirement:** Work only on wake activation and one-breath command capture; reduce random wake triggers and keep the command following the wake phrase.

**Action:** Changed the configured phrase to “Hey Beats”, limited matching to the start of the transcript, added a Whisper confidence gate, and updated phrase stripping/tests. Real-microphone acceptance is pending.
