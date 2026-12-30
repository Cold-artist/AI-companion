# HANDOFF

## Project Status

- Phase 1 — Project Foundation: **complete**.
- Phase 2 — Character Integration: **complete** (editable procedural Blender model, GLB export, native Qt Quick 3D runtime loading).
- Phase 3 — Character Animations: **active**. Several selectable prototype states exist; rigged animation quality and expression coverage remain incomplete.
- Git: `main` is synced with `origin/main` at commit `2263c40` (`Add talking facial expression to character`). Working tree was clean before this handoff edit.

## Last Completed Task

- Investigated how to implement a real limb walk cycle. Qt Quick 3D `RuntimeLoader` loads GLB content but does not expose imported animation playback in its documented API.
- Verified the installed Balsam tool converts the GLB to a QML component with named part-level `Model` objects (683-line QML plus 60 mesh files). The experiment is only in gitignored `data/quick3d_test/`.
- This establishes Balsam-generated QML as the next rig/animation route; no temporary conversion output is tracked.

## Current Implementation

- Blender source: `assets/character/create_character.py`; generated runtime model: `assets/character/shubh_companion.glb`.
- Rendering stack: Blender 5.3.1 exports GLB; PySide6 6.12.1 Qt Quick 3D `RuntimeLoader` loads it in `src/companion/ui/character_scene.qml`.
- `src/companion/character_view.py` creates the QQuickWidget and left-dragging the view moves its host window.
- `src/companion/app.py` embeds the preview and offers Idle, Walking, Sitting, Sleeping, Waking, Listening, Talking in a state selector.
- QML currently animates the whole model (idle sway, walking bob/rock, sleeping/waking transforms); sitting is a compressed whole-model pose. These are prototypes, not a skeletal gait or rigged poses.
- Talking changes the QML mouth mesh. Listening/Talking and other non-idle states show a cue badge.
- The Blender script writes `data/character_preview.png` for local review; `data/` is gitignored and must not be committed.

## Known Limitations

- Character is a low-poly procedural reconstruction with the reference's main hair, glasses, outfit, and waving-pose cues. It is not a detailed sculpt or exact likeness.
- Walking/sitting/sleeping/waking use root transforms; natural limb gait and physically convincing sitting/sleeping are not implemented.
- Facial expression support is currently only a mouth shape change for Talking. Listening does not yet affect the face; no eye/brow expression set exists.
- Full desktop overlay behaviors (transparent window, resizing, tray, startup) belong to Phase 4 and are not implemented. Current drag moves the regular app window.

## Exact Next Task

Continue Phase 3 only. Create a reproducible Balsam conversion step for `assets/character/shubh_companion.glb`, bring the generated QML component and required `.mesh` assets into the app (not `data/`), and group the named leg/arm models under pivot nodes. Then implement and verify a real walk-cycle animation. Preserve the current RuntimeLoader fallback, other animation states, and drag movement until the generated component is proven stable. Do not start Phase 4 until Phase 3 acceptance criteria are complete and the user approves.

## Validation Already Run

- `& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v` — 6 passed.
- Native app `main.py --smoke-test` — exit 0.
- Qt Quick 3D state sequence (walking, sitting, sleeping, waking, listening, talking, idle) — model loaded, no QML errors.
- Talking/Listening facial transition — model loaded, no QML errors.
- Balsam CLI conversion of the GLB — generated a QML component and 60 mesh assets under ignored `data/quick3d_test/`.
- Drag pointer-delta check — host window position updated by expected delta.

## Dependencies and Environment

- Python `.venv`: Python 3.14.0, `PySide6-Essentials==6.12.1`, `PySide6-Addons==6.12.1`, `shiboken6==6.12.1`.
- Blender 5.3.1 installed and verified at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
- Use the project venv: `& '.\.venv\Scripts\python.exe' ...`.
- Public remote: `https://github.com/Cold-artist/AI-companion.git`, branch `main`.
- Before push: inspect status, stage explicit paths (never `git add .`), inspect cached diff and scan for secrets/runtime data. Keep `data/` and `logs/` out of Git.

## Relevant Project Rules

- `PRD.md` is the product source of truth; do not rewrite requirements without approval.
- `AGENT_INSTRUCTIONS.md` requires phase-by-phase work, tests, and a handoff update after each task. Wait for user approval after a major phase before starting the next.
- `USER_PROMPTS.md` contains the chronological user instructions. The user asked to continue the next task, update Git, and leave a usable handoff for another agent.
- `TECHNICAL_DECISIONS.md` contains stack decision `TD-007` (Blender + Qt Quick 3D).
