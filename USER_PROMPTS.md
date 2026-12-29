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
