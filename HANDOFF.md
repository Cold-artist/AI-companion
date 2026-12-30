# HANDOFF

## Project Status

- Phase 1 — Project Foundation: **complete**.
- Phase 2 — Character Integration: **complete** (editable procedural Blender model, GLB export, native Qt Quick 3D runtime loading).
- Phase 3 — Character Animations: **active**. Several selectable prototype states exist; rigged animation quality and expression coverage remain incomplete.
- Git: previous pushed checkpoint is `d95cf66`; current preview/gait fixes need commit/push.

## Last Completed Task

- Captured the native Walking preview and found the experimental Balsam component rendered a giant flattened brown mesh despite reporting `Ready`.
- Restored the original GLB `RuntimeLoader` as the default visible path (`useBalsamComponent: false`); a native capture shows the complete character. Balsam pivots remain available for diagnosis.
- Fixed the RuntimeLoader Talking mouth overlay scale/visibility so it no longer obscures the character.
- Default RuntimeLoader reports `Ready`/`loaded` with zero QML errors; app smoke test and all 6 existing tests pass.
- Added reproducible leg pivots in `assets/character/convert_for_qt.py`. It groups each trouser leg, sneaker, sole, and laces around a hip pivot while preserving world positions.
- Updated the QML walking cycle to swing the left/right leg pivots in opposition, alongside the existing body shift/rock.
- Added lower-arm and raised-wave-arm pivots; the lower arm swings opposite its leg while the raised wave arm gets a restrained counter-swing.
- Regenerated Balsam QML/mesh assets and verified the component loads as `Ready` with no QML errors during the walking/idle state switch.
- App smoke test exits 0; all 6 existing tests pass.

## Current Implementation

- Blender source: `assets/character/create_character.py`; generated runtime model: `assets/character/shubh_companion.glb`.
- Rendering stack: Blender 5.3.1 exports GLB; `src/companion/ui/character_scene.qml` uses RuntimeLoader by default. Balsam-generated QML/mesh component and limb pivots are an experimental alternate path toggled by `useBalsamComponent`.
- `src/companion/character_view.py` creates the QQuickWidget and left-dragging the view moves its host window.
- `src/companion/app.py` embeds the preview and offers Idle, Walking, Sitting, Sleeping, Waking, Listening, Talking in a state selector.
- Default RuntimeLoader path animates whole-model idle/walking/sitting/sleeping/waking transforms. The experimental Balsam path has leg/arm pivots but currently has a severe visual scale/geometry issue.
- Talking changes the QML mouth mesh. Listening/Talking and other non-idle states show a cue badge.
- The Blender script writes `data/character_preview.png` for local review; `data/` is gitignored and must not be committed.

## Known Limitations

- Character is a low-poly procedural reconstruction with the reference's main hair, glasses, outfit, and waving-pose cues. It is not a detailed sculpt or exact likeness.
- Balsam-generated component is not visually usable yet: native capture showed a giant flattened brown shape. Keep RuntimeLoader default until fixed and confirmed by a screenshot.
- Walking has pivot-driven arm/leg motion; sitting/sleeping/waking still use whole-model transforms and need more natural pose work.
- Facial expression support is currently only a mouth shape change for Talking. Listening does not yet affect the face; no eye/brow expression set exists.
- Full desktop overlay behaviors (transparent window, resizing, tray, startup) belong to Phase 4 and are not implemented. Current drag moves the regular app window.

## Exact Next Task

Continue Phase 3 only. Diagnose the Balsam visual geometry/scale issue by comparing generated mesh bounds with QML transforms, then capture/inspect the native preview before re-enabling pivot-driven gait. Keep RuntimeLoader default until verified. After that, refine gait timing, sitting/sleeping poses, and basic eye/brow expressions. Do not start Phase 4 until Phase 3 acceptance criteria are complete and the user approves.

## Validation Already Run

- `& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v` — 6 passed.
- Native app `main.py --smoke-test` — exit 0.
- Qt Quick 3D state sequence (walking, sitting, sleeping, waking, listening, talking, idle) — model loaded, no QML errors.
- Talking/Listening facial transition — model loaded, no QML errors.
- Balsam CLI conversion of the GLB — generated a QML component and 60 mesh assets under ignored `data/quick3d_test/`.
- Reproducible Balsam-generated component in the app — `Ready`, state cycle valid, no QML errors.
- Reproducible pivot postprocessing — generated component has unique left/right leg pivot IDs; walking state/idle reset QML tested without errors.
- Arm-pivot gait — generated component loads and walking/idle state switch succeeds with no QML errors; app smoke test and all 6 tests pass.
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
