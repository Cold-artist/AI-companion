# HANDOFF

## Project Status

- Phase 1 — Project Foundation: **complete**.
- Phase 2 — Character Integration: **complete** (editable procedural Blender model, GLB export, native Qt Quick 3D runtime loading).
- Phase 3 — Character Animations: **active**. Several selectable prototype states exist; rigged animation quality and expression coverage remain incomplete.
- Git: previous pushed checkpoint is `2a601c3`; current visual-validation fixes need commit/push.

## Last Completed Task

- Split each trouser source into upper/lower sections; the Balsam converter now creates nested hip/knee pivots for both legs.
- Sitting bends at the hip and knee (legs forward, lower legs angled down); native capture shows a clearer seated-like pose. Sleeping remains fully framed and Waking returns upright.
- Added a small stool prop that is hidden except in Sitting; native capture shows the character seated over the cushion with feet down.
- Walking now includes small alternating knee flex along with hip/arm pivots.
- App smoke test and all 6 existing tests pass; native pose captures showed `Ready`/loaded and no QML errors.
- Captured native Walking/Talking previews and traced the giant flattened shape to the always-visible oversized QML mouth overlay, not Balsam or mesh scale.
- Fixed mouth overlay visibility and reduced its 3D scale; Balsam is restored as default and full character is visible in both captures.
- Balsam reports `Ready`/`loaded`, zero QML errors; app smoke test and all 6 existing tests pass.
- Tuned the Walking cycle to 320 ms per half-step with 28-degree leg swing, 15-degree lower-arm counter-swing, restrained wave-arm motion, and clearer body weight shift. Native frame captures show alternating leg positions.
- Added reproducible leg pivots in `assets/character/convert_for_qt.py`. It groups each trouser leg, sneaker, sole, and laces around a hip pivot while preserving world positions.
- Updated the QML walking cycle to swing the left/right leg pivots in opposition, alongside the existing body shift/rock.
- Added lower-arm and raised-wave-arm pivots; the lower arm swings opposite its leg while the raised wave arm gets a restrained counter-swing.
- Added Neutral/Happy/Concerned/Curious expression selector; the Balsam converter now groups both eyebrows under pivots and QML adjusts their angles/height.
- Added Sleepy expression; generated eye pivots scale the eyes for Sleepy, Concerned, and Happy while brow pivots provide the primary visible change.
- Added an automatic neutral-idle blink loop (brief eye close/open) that pauses whenever another animation or expression is selected.
- Native expression/state check (`Happy` → `Curious` → Talking) reports `Ready`/`loaded` with zero QML errors.
- Native Sleepy/Curious expression check reports `Ready`/`loaded`, zero QML errors; app smoke test and all 6 tests pass.
- Refined Sitting into a lower, legs-forward/spread pose using existing hip pivots; adjusted Sleeping to stay fully within the preview and verified Waking returns upright.
- Captured native Sitting/Sleeping/Waking previews; QML remained `Ready` with no errors. App smoke test and all 6 tests pass.
- Regenerated Balsam QML/mesh assets and verified the component loads as `Ready` with no QML errors during the walking/idle state switch.
- App smoke test exits 0; all 6 existing tests pass.

## Current Implementation

- Blender source: `assets/character/create_character.py`; generated runtime model: `assets/character/shubh_companion.glb`.
- Rendering stack: Blender 5.3.1 exports GLB; `src/companion/ui/character_scene.qml` uses the Balsam-generated QML/mesh component by default. RuntimeLoader remains an alternate fallback toggled by `useBalsamComponent`.
- `src/companion/character_view.py` creates the QQuickWidget and left-dragging the view moves its host window.
- `src/companion/app.py` embeds the preview and offers Idle, Walking, Sitting, Sleeping, Waking, Listening, Talking states plus Neutral, Happy, Concerned, Curious, Sleepy expressions.
- Balsam default path animates whole-model idle/body/sitting/sleeping/waking transforms and arm/leg pivots for Walking. RuntimeLoader fallback animates whole-model transforms only.
- Talking changes the QML mouth mesh. Listening/Talking and other non-idle states show a cue badge.
- The Blender script writes `data/character_preview.png` for local review; `data/` is gitignored and must not be committed.

## Known Limitations

- Character is a low-poly procedural reconstruction with the reference's main hair, glasses, outfit, and waving-pose cues. It is not a detailed sculpt or exact likeness.
- Continue native screenshot validation when changing 3D transforms; the old mouth overlay briefly obscured the model and is now corrected.
- Walking and Sitting use nested hip/knee pivots; Sitting includes a conditional stool prop. Sleeping/Waking use whole-model transforms. Sitting remains stylized and not a fully rigged chair pose.
- Facial expressions adjust brow angle/height and eye vertical scale for Happy/Concerned/Curious/Sleepy; Talking opens the mouth. Listening has only the visual cue.
- Full desktop overlay behaviors (transparent window, resizing, tray, startup) belong to Phase 4 and are not implemented. Current drag moves the regular app window.

## Exact Next Task

Continue Phase 3 only. Visually refine eye/brow/idle-blink expressions behind the sunglasses, then review whether a more natural wake/sleep pose is needed. Preserve the seated stool only in Sitting, all selectors, RuntimeLoader fallback, and drag movement. Do not start Phase 4 until Phase 3 acceptance criteria are complete and the user approves.

## Validation Already Run

- `& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v` — 6 passed.
- Native app `main.py --smoke-test` — exit 0.
- Qt Quick 3D state sequence (walking, sitting, sleeping, waking, listening, talking, idle) — model loaded, no QML errors.
- Talking/Listening facial transition — model loaded, no QML errors.
- Native Balsam Walking/Talking captures — full character visible, `Ready`/`loaded`, no QML errors; mouth overlay no longer dominates the frame.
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
