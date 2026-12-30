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
3. **Master AI Agent Instructions** (requiring 5 mandatory docs including `USER_PROMPTS.md`, phase approval gates, Git continuity, and first-response status report) — preserved in `AGENT_INSTRUCTIONS.md`.
4. **Incremental Development and Phase-by-Phase Engineering** (13 phases broken into small sequential tasks, test early, maintain working app, zero-budget & hardware validation, approval between major phases) — preserved in `AGENT_INSTRUCTIONS.md`.

**Key Non-Negotiable Constraints Explicitly Stated:**
- Target: Windows 10/11, offline-first, modular, local AI, Python.
- Budget: ₹0 completely free (no paid APIs, subscriptions, paid cloud, paid assets, or trial dependencies).
- Hardware: 16 GB RAM, NVIDIA GTX/RTX 3050 (6 GB VRAM), Intel Core i5 13th Gen.
- Character must be genuinely 3D and faithful to the supplied reference image (not a flat 2D image with fake 3D motion).
- Auto-start with Windows, transparent desktop overlay, voice + wake word + text, local AI + local memory (SQLite) + app/screen awareness + computer automation + autonomous behaviour engine + optional online research with Playwright when internet is available.
- Privacy-first: local storage, no automatic screenshot uploads, visible monitoring status, private app exclusions, explicit confirmations for destructive/external actions.
- Incremental development: one task at a time; wait for user approval between major phases.

---

## Entry 2 — 2026-12-29T14:14:31+05:30 (Phase 1 Approval)

**User Prompt (verbatim):**
> ok start  yes

**Context:** Response to Phase 1 status report and request to proceed with Tasks 1.3–1.9 (and complete Phase 1 foundation).
**Decision:** Approved continuing Phase 1 — Project Foundation. Must stop after Phase 1 completion report and wait for user approval before Phase 2.

---

## Entry 3 — 2026-12-29T15:22:13+05:30 (GitHub Repository Created)

**User Prompt (verbatim):**
> i have created a repo for it

**Attached Screenshot:** GitHub repository `https://github.com/Cold-artist/AI-companion` (Public, default branch `main`, initial commit `0ae3274` with `README.md`).
**Action:** Add `origin` remote, integrate `origin/main` cleanly (preserving `README.md`), and push local `main`.

---

## Entry 4 — 2026-12-29T15:24:55+05:30 (Git Data & Secret Safety + Phase 2 Notice)

**User Prompt (verbatim):**
> yes nake sure that the data should be safe wgile u push the code to git including api and other mojar

**Requirement:** Strictly protect all private/local data, API keys, tokens, credentials, screenshots, recordings, and databases before every Git commit/push (especially since the GitHub repo is Public).
**Action:** Hardened `.gitignore`, audited all tracked files for secrets, and added a pre-push safety checklist rule in `HANDOFF.md` / `TECHNICAL_DECISIONS.md`. Note: Phase 2 tool choice (Blender / rendering engine) still to be confirmed before installing heavy packages.

---

## Entry 5 — 2026-12-29T15:29:22+05:30 (Clean Handoff Requested)

**User Prompt (verbatim):**
> can u do that stuff in 25 tokens plus before leaing the task u also need to update the file so next agent can pull the work from where we left if u can do that in thta much its good or just leave and update it

**Action:** Did NOT start Phase 2 under tight token budget. Updated `HANDOFF.md` and `USER_PROMPTS.md`, verified clean state, committed, and pushed to `origin/main` so the next agent can resume cleanly at Phase 2.

---

## Entry 6 — 2026-12-29T15:32:34+05:30 (Mandatory Low-Token Handoff Rule)

**User Prompt (verbatim):**
> also i also want that make sure to updATE this that every agent need to update that before it goes to zero tokens so it dont create any problems in mid

**Requirement:** Every AI agent must proactively update `HANDOFF.md` (plus `USER_PROMPTS.md` / `TECHNICAL_DECISIONS.md` as needed), verify secret-free state, commit, and push **before** hitting zero tokens/context so work never breaks mid-task.
**Action:** Added mandatory proactive low-token checkpoint rule to `AGENT_INSTRUCTIONS.md` Section 14 and pushed to `origin/main`.

---

## Entry 7 — 2026-12-30 (Proceed with PRD and Agent Instructions)

**User Prompts (verbatim):**
> ok start building
>
> do everything as mention in instrction and prd
>
> ok just start working on it man

**Requirement:** Proceed with implementation according to the PRD and the project agent instructions. Maintain the one-task/one-phase-at-a-time workflow and stop at the required phase approval gates. The user delegated the Phase 2 rendering-stack decision.

---

## Entry 8 — 2026-12-30 (Movable Character)

**User Prompt (verbatim):**
> bro u should know that character is movable not just in same position u getting it and just complete this and move to enext phase according to prd

**Requirement:** The desktop character must be movable rather than fixed. The user explicitly requested implementing this and progressing through the PRD phases in order. Dragging is listed in Phase 4; implement the requested movement behavior without skipping the intervening phase requirements.

---

## Entry 9 — 2026-12-30 (Advance Only When Current Phase Is Complete)

**User Prompt (verbatim):**
> ok if its done move to next phase

**Requirement:** Advance to the next PRD phase only after the current phase is actually complete.

---

## Entry 10 — 2026-12-30 (Complete Phase 2 and Continue)

**User Prompt (verbatim):**
> sure do it and complete it

**Requirement:** Finish the current authorized character integration work and continue to the next PRD phase once Phase 2 is complete.

---

## Entry 11 — 2026-12-30 (Continue Phase 3)

**User Prompt (verbatim):**
> sure go for it buddy

**Requirement:** Continue the authorized Phase 3 animation work.

---

## Entry 12 — 2026-12-30 (Complete Phase 3 Work)

**User Prompt (verbatim):**
> yaa go lets complete it

**Requirement:** Continue and complete the active Phase 3 animation work according to the PRD.

---

## Entry 13 — 2026-12-30 (Continue, Handoff, and GitHub Sync)

**User Prompt (verbatim):**
> with ur remaing token can u do next thing nd also update in git and handoff or u cant

**Requirement:** Complete the next focused Phase 3 task and update both the handoff and GitHub repository.

---

## Entry 14 — 2026-12-30 (Next Phase 3 Task)

**User Prompt (verbatim):**
> ok do next step

**Requirement:** Continue the next focused task in the active PRD phase.

---

## Entry 15 — 2026-12-30 (Prepare Handoff for Another Agent)

**User Prompt (verbatim):**
> now i will be working with diff agent as ur token are finished make sure u updated eberything that other agent work from where u left

**Requirement:** Leave an accurate, self-contained handoff so another agent can resume from the current project state.

---

## Entry 16 — 2026-12-30 (Continue with the Next Step)

**User Prompt (verbatim):**
> hey next go with other step i htink still we have tokens

**Requirement:** Continue the next focused task in the active Phase 3 animation work.

---

## Entry 17 — 2026-12-30 (Proceed with the Next Step)

**User Prompt (verbatim):**
> move to next step

**Requirement:** Continue the next focused Phase 3 task.

---

---

---

---

## Entry 18 — 2026-12-30 (Build the Next Animation Step)

**User Prompt (verbatim):**
> sure buddy lets do it

**Requirement:** Continue the Phase 3 limb-pivot and walk-cycle implementation.

---

## Entry 19 — 2026-12-30 (Continue to the Next Step)

**User Prompt (verbatim):**
> ook next step

**Requirement:** Continue the next focused Phase 3 animation task.

---

## Entry 26 — 2026-12-30 (Continue PRD Phase Order)

**User Prompt (verbatim):**
> noice man just keep going to next one as per our prd

**Requirement:** Continue through the next Phase 3 items in PRD order.

---

## Entry 27 — 2026-12-30 (Sitting Pose)

**User Prompt (verbatim):**
> next

**Requirement:** Continue the next Phase 3 task according to the PRD.

---

## Entry 20 — 2026-12-30 (Continue Phase 3)

**User Prompt (verbatim):**
> go for it man

**Requirement:** Continue the active Phase 3 animation work.

---

## Entry 21 — 2026-12-30 (Continue Gait Refinement)

**User Prompt (verbatim):**
> go for it man

**Requirement:** Continue the authorized Phase 3 gait-refinement task.

---

## Entry 22 — 2026-12-30 (Continue to Expressions)

**User Prompt (verbatim):**
> next step

**Requirement:** Continue the next focused Phase 3 task.

---

## Entry 23 — 2026-12-30 (Pose Refinement)

**User Prompt (verbatim):**
> next step

**Requirement:** Continue the next focused Phase 3 task.

---

## Entry 24 — 2026-12-30 (Eye Expressions)

**User Prompt (verbatim):**
> nice next step

**Requirement:** Continue the next focused Phase 3 task.

---

## Entry 25 — 2026-12-30 (Add Natural Eye Motion)

**User Prompt (verbatim):**
> next step man

**Requirement:** Continue the next focused Phase 3 animation task.

---

## Entry 29 — 2026-12-30 (Continue Phase 4 from handoff)

**User Prompt (verbatim):**
> yeaa sure man start from where the agent left and work proffesionally and as instructed

**Requirement:** Resume Phase 4 from the previous agent's stopping point. Complete the remaining Phase 4 items: system tray, hide/show, corner resize, and Windows auto-start, then update all docs and push.
**Action:** Implemented all four remaining Phase 4 items in `src/companion/app.py`. All 11 tests pass. `HANDOFF.md`, `TECHNICAL_DECISIONS.md`, and `USER_PROMPTS.md` updated. Committed and pushed to `origin/main`.

---

## Entry 32 — 2026-12-30 (Phase 8)

**User Prompt (verbatim):**
> move to next ahse as per prd

**Requirement:** Start and complete Phase 8 — Application Awareness.
**Action:** Built `app_awareness.py` (pywin32 + psutil foreground window detection, 13 app categories, context injection into AI prompts). 51/51 tests pass. Committed and pushed.

**User Prompt (verbatim):**
> aye it should come from hey shubh is it possible to put this insted jarvis and go for next phase

**Requirement:** Replace "hey jarvis" wake word with "hey shubh". Then proceed to Phase 7 (Memory System).
**Action:** Replaced openwakeword-based wake detection with a Whisper-based rolling-window detector listening for "hey shubh". Fuzzy matching handles pronunciation variants. Phrase is config-driven (`voice.wake_phrase`). 33/33 tests pass. Proceeding to Phase 7.

**User Prompt (verbatim):**
> sure man go for it
> move to next phase also install ollama and pick the best one model thatt works everytime and without hiting liits

**Requirement:** Start Phase 5 (Local AI), install Ollama, select the best model for the hardware, then proceed to Phase 6 (Voice System).
**Action:**
- Phase 5 AI brain + chat panel built and tested (commit `c6ce792`).
- Ollama installed (`OllamaSetup.exe`); `qwen2.5:3b` pulled (1.9 GB, RTX 3050 confirmed, end-to-end test passed).
- Phase 6 voice system built: `voice_engine.py` with openwakeword wake-word, faster-whisper STT, piper-tts TTS. Chat panel updated with mic button + TTS toggle. 28/28 tests pass. Committed and pushed.
