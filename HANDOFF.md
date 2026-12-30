# HANDOFF

## Project Status

- Phase 1 — Project Foundation: **complete**.
- Phase 2 — Character Integration: **complete** (editable procedural Blender model, GLB export, native Qt Quick 3D runtime loading).
- Phase 3 — Character Animations: **active**. Several selectable prototype states exist; rigged animation quality and expression coverage remain incomplete.
- Git: previous checkpoint was `c3c4f61`; this Balsam integration is the current uncommitted task.

## Last Completed Task

- Added reproducible `assets/character/convert_for_qt.py` using the installed Balsam tool.
- Generated and brought the QML component plus 60 mesh assets into `src/companion/ui/character_asset/`.
- Switched the preview to the Balsam-generated component while retaining RuntimeLoader as a selectable fallback.
- Verified native QML component is `Ready`, state cycle completes with zero QML errors, app smoke test exits 0, and all 6 tests pass.

## Current Implementation

- Blender source: `assets/character/create_character.py`; generated runtime model: `assets/character/shubh_companion.glb`.
- Rendering stack: Blender 5.3.1 exports GLB; `assets/character/convert_for_qt.py` uses PySide6 Balsam to generate the tracked QML/mesh component loaded by `src/companion/ui/character_scene.qml`. RuntimeLoader remains as fallback.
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

Continue Phase 3 only. In the Balsam-generated component, group named leg and arm models under pivot nodes, preserving their world transforms. Animate one leg pair as a real gait and verify it in the preview before adding arms/other states. Keep RuntimeLoader fallback, state selector, and drag movement working. Do not start Phase 4 until Phase 3 acceptance criteria are complete and the user approves.

## Validation Already Run

- `& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v` — 6 passed.
- Native app `main.py --smoke-test` — exit 0.
- Qt Quick 3D state sequence (walking, sitting, sleeping, waking, listening, talking, idle) — model loaded, no QML errors.
- Talking/Listening facial transition — model loaded, no QML errors.
- Balsam CLI conversion of the GLB — generated a QML component and 60 mesh assets under ignored `data/quick3d_test/`.
- Reproducible Balsam-generated component in the app — `Ready`, state cycle valid, no QML errors.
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
