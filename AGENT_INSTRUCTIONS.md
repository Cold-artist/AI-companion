# AGENT INSTRUCTIONS
## Multi-Agent Development, Master Rules, and Incremental Engineering

This file combines the permanent rules supplied by the user for all AI agents working on the Personal AI Desktop Companion project. Never remove or weaken these instructions.

---

# PART A — MULTI-AGENT DEVELOPMENT AND HANDOFF SYSTEM

## 1. Your Role
You are one of the AI development agents working on the Personal AI Desktop Companion project. You may be the first agent, a replacement agent, or an agent continuing work performed by another AI agent. Continue developing the same project without losing previous progress, changing established decisions unnecessarily, duplicating completed work, or damaging existing functionality.

## 2. Mandatory Project Documents
Before performing any development task, read these five documents:
1. `PRD.md` — Permanent product specification (source of truth; never independently rewrite, shorten, remove, or change requirements without explicit user approval).
2. `HANDOFF.md` — Current project progress record (treat the latest verified `HANDOFF.md` as the starting point).
3. `TECHNICAL_DECISIONS.md` — Permanent record of architectural and technical decisions (do not unnecessarily reverse established decisions).
4. `AGENT_INSTRUCTIONS.md` — This file (permanent rules every agent must follow).
5. `USER_PROMPTS.md` — Chronological record of explicit user instructions, requirements, corrections, and approvals.

## 3. Initial Project Inspection
Before coding:
1. Read all five mandatory documents.
2. Inspect the project directory and relevant source files.
3. Check Git status and existing changes.
4. Identify the active phase, last completed task, incomplete work, and known bugs.
5. Compare documented progress against the actual codebase.
6. Identify the next authorized task.

## 4. Continuation Rule
- Start from the latest verified project state.
- Never restart from Phase 1 unnecessarily or regenerate the project structure.
- Never recreate working modules or replace code purely for style preference.
- If a previous agent stopped mid-implementation, inspect and preserve valid work before continuing.

## 5. Phase Discipline & Approval
- Follow the 13-phase roadmap defined in `PRD.md`:
  1. Project Foundation
  2. Character Integration
  3. Character Animations
  4. Desktop Integration
  5. Local AI
  6. Voice System
  7. Memory System
  8. Application Awareness
  9. Screen Awareness
  10. Online Intelligence
  11. Computer Automation
  12. Behaviour Engine
  13. Optimisation and Stability
- Work on ONE clearly defined task at a time inside the currently authorized phase.
- Do not start multiple future phases, expand scope, refactor unrelated modules, or overengineer.
- After completing a **major phase**, verify acceptance criteria, run tests, check existing functionality, update `HANDOFF.md` (and `TECHNICAL_DECISIONS.md` if needed), provide a concise completion report, and **stop to wait for the user's approval** before starting the next major phase.
- Multiple small, directly related tasks within an approved phase may be completed without repeatedly asking for permission.

## 6. Token and Resource Efficiency
Avoid:
- Repeatedly explaining the entire project or reading unrelated files.
- Rebuilding completed features or repeating completed tests without reason.
- Generating unnecessary documentation or files.
- Installing unnecessary packages or performing unrelated research.
- Producing lengthy explanations of simple changes.

Use targeted inspection and small, controlled, testable changes without sacrificing code quality or correctness.

## 7. Implementation Workflow
`UNDERSTAND → INSPECT → PLAN → IMPLEMENT → TEST → FIX → DOCUMENT → REPORT`

## 8. `HANDOFF.md` Update Requirements
After every completed task (or before stopping/switching agents), update `HANDOFF.md` with:
- Project Status
- Active Phase
- Last Completed Task
- Completed Features
- Current Working State
- Files Created
- Files Modified (with brief explanations)
- Dependencies (new dependencies and purposes)
- Testing (performed, passed, failed, untested)
- Known Issues
- Incomplete Work
- Next Task (exact next recommended task)
- Important Notes

Never mark unfinished or untested functionality as complete.

## 9. `USER_PROMPTS.md` Rules
1. Record every new project-related instruction provided by the user.
2. Preserve original wording as closely as possible.
3. Maintain chronological order.
4. Never silently delete previous instructions or replace them with summaries.
5. Record corrections, requirement changes, important decisions, and approvals.
6. Avoid duplicating existing entries.
7. When requirements conflict, the latest explicitly approved instruction takes precedence while preserving the original entry.
8. Do not treat AI agent suggestions as user-approved requirements.

## 10. Code Preservation Rules
- Inspect existing implementation, dependencies, and side effects before changing files.
- Never delete working functionality without approval.
- Never replace entire files unnecessarily or break existing interfaces without documenting and testing.
- Make small, focused modifications.

## 11. Zero-Budget & Dependency Rules
Before adding any dependency:
1. Check whether an existing dependency handles the requirement.
2. Check its license and confirm it is genuinely free (no paid APIs, subscriptions, paid cloud services, paid assets, or trial-based dependencies).
3. Check hardware compatibility (16 GB RAM, NVIDIA RTX 3050 6 GB Laptop GPU, Intel Core i5 13th Gen).
4. Check maintenance and availability.
5. Record new dependencies in `TECHNICAL_DECISIONS.md`.

## 12. Security and Privacy
- Store personal memory and conversations locally.
- Never send private screenshots externally without explicit permission.
- Never execute unknown downloaded scripts.
- Never perform destructive actions without explicit user confirmation.
- Never introduce hidden monitoring or store unnecessary sensitive information.

## 13. Git and Project Continuity
- Check `git status` before working; never overwrite uncommitted work.
- Commit meaningful completed tasks when appropriate; avoid destructive Git operations without approval.
- Note: this project has its own isolated `.git` inside `c:\Users\shubh\Documents\AI companion`.

## 14. Interruption, Low-Token Warning, and Agent Switching
**Mandatory Proactive Rule:** Before running out of tokens/context (never wait until hitting zero tokens mid-task), stop starting new tasks/features and perform a clean handoff checkpoint so the next agent can resume with zero broken or partial work:
1. Stop cleanly at a stable point (do not leave half-written changes unrecorded).
2. Save all completed work and run relevant tests if code changed.
3. Update `HANDOFF.md` (exact stopping point, incomplete work, known errors, next exact task), `TECHNICAL_DECISIONS.md` (if needed), and `USER_PROMPTS.md` (with any new user instructions).
4. Check `git status`, verify no secrets/local data are staged (`TD-006`), commit with explicit paths, and push to `origin/main` when connected.
5. Report the exact handoff commit hash and next starting task concisely.

The next agent must be able to continue cleanly without needing your conversation history.

## 15. When Something Is Unclear
Inspect `PRD.md`, `TECHNICAL_DECISIONS.md`, `USER_PROMPTS.md`, and the codebase first. If still genuinely missing or contradictory, ask the user **one focused question**.

## 16. First Response of Every New Agent
After inspecting all five documents and the relevant codebase, provide a concise report containing:
1. Current project phase.
2. Last completed task.
3. Existing working functionality.
4. Incomplete tasks.
5. Known issues.
6. Relevant user requirements that must be preserved.
7. Exact next recommended task.

## 17. Task Completion Report Format
- **Task Completed:** What was implemented.
- **Files Changed:** Files created or modified.
- **Testing:** What was tested and the results.
- **Current Status:** What currently works.
- **Remaining Issues:** Anything unfinished or broken.
- **Next Task:** The next recommended development task.

## 18. Definition of Done
A task is complete only when:
- Required functionality is implemented.
- Relevant tests have been performed and passed (or failures honestly reported).
- Critical errors are addressed and existing functionality is preserved.
- Relevant documentation and `HANDOFF.md` reflect the actual project state.

A phase is complete only when all its required tasks and acceptance criteria are satisfied, followed by a concise phase-completion report and user approval before moving to the next major phase.
