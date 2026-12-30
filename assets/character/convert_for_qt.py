"""Convert the character GLB into Qt Quick 3D QML/mesh assets with Balsam."""

from __future__ import annotations

import subprocess
import sysconfig
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets" / "character" / "shubh_companion.glb"
DESTINATION = ROOT / "src" / "companion" / "ui" / "character_asset"
BALSAM = Path(sysconfig.get_paths()["purelib"]) / "PySide6" / "balsam.exe"


def extract_block(text: str, model_id: str) -> tuple[int, int, str]:
    match = re.search(r"(?m)^        Model \{\n            id: " + re.escape(model_id) + r"\n", text)
    if match is None:
        raise RuntimeError(f"Balsam output is missing model id {model_id!r}")
    start = match.start()
    opening = text.index("{", match.start())
    depth = 0
    for index in range(opening, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return start, index + 1, text[start:index + 1]
    raise RuntimeError(f"Unbalanced QML block for {model_id!r}")


def attach_leg_pivots(qml_path: Path) -> None:
    text = qml_path.read_text(encoding="utf-8")
    pivot_defs = {
        "leftLegPivot": (-0.2, 1.50, 0.0),
        "rightLegPivot": (0.2, 1.50, 0.0),
        "lowerArmPivot": (0.48, 2.48, 0.0),
        "raisedArmPivot": (-0.48, 2.48, 0.0),
        "leftBrowPivot": (-0.15, 3.46, 0.29),
        "rightBrowPivot": (0.15, 3.46, 0.29),
        "leftEyePivot": (-0.15, 3.30, 0.35),
        "rightEyePivot": (0.15, 3.30, 0.35),
    }
    groups = {
        "leftLegPivot": ["left_trouser_leg", "left_sneaker", "left_sneaker_sole", "left_lace_1", "left_lace_2", "left_lace_3"],
        "rightLegPivot": ["right_trouser_leg", "right_sneaker", "right_sneaker_sole", "right_lace_1", "right_lace_2", "right_lace_3"],
        "lowerArmPivot": ["lower_upper_sleeve", "lower_forearm", "hand_resting_at_pocket"],
        "raisedArmPivot": ["raised_upper_sleeve", "raised_forearm", "waving_palm", "wave_finger_1", "wave_finger_2", "wave_finger_3", "wave_finger_4"],
        "leftBrowPivot": ["eyebrow"],
        "rightBrowPivot": ["eyebrow_001"],
        "leftEyePivot": ["visible_eye_behind_lens", "eye_glint"],
        "rightEyePivot": ["visible_eye_behind_lens_001", "eye_glint_001"],
    }
    replacements: dict[int, tuple[int, str]] = {}
    for pivot_id, model_ids in groups.items():
        pivot = pivot_defs[pivot_id]
        children = []
        for model_id in model_ids:
            start, end, block = extract_block(text, model_id)
            position_match = re.search(
                r"position: Qt\.vector3d\((-?[0-9.]+), (-?[0-9.]+), (-?[0-9.]+)\)", block
            )
            if position_match is None:
                raise RuntimeError(f"Balsam model {model_id!r} has no position")
            world = tuple(float(value) for value in position_match.groups())
            local = tuple(world[i] - pivot[i] for i in range(3))
            block = block[:position_match.start()] + (
                "position: Qt.vector3d(" + ", ".join(f"{value:.6g}" for value in local) + ")"
            ) + block[position_match.end():]
            children.append("\n".join("    " + line for line in block.splitlines()))
            replacements[start] = (end, "")
        node = (
            "        Node {\n"
            f"            id: {pivot_id}\n"
            f"            objectName: \"{pivot_id}\"\n"
            f"            position: Qt.vector3d({pivot[0]}, {pivot[1]}, {pivot[2]})\n"
            + "\n".join(children)
            + "\n        }"
        )
        # Put each pivot where its first model was; remove all of its former siblings.
        first_start, first_end, _ = extract_block(text, model_ids[0])
        replacements[first_start] = (first_end, node)

    for start in sorted(replacements, reverse=True):
        end, replacement = replacements[start]
        text = text[:start] + replacement + text[end:]
    root_marker = '    objectName: "Root"\n'
    aliases = (
        "    property alias leftLegPivotNode: leftLegPivot\n"
        "    property alias rightLegPivotNode: rightLegPivot\n"
        "    property alias lowerArmPivotNode: lowerArmPivot\n"
        "    property alias raisedArmPivotNode: raisedArmPivot\n"
        "    property alias leftBrowPivotNode: leftBrowPivot\n"
        "    property alias rightBrowPivotNode: rightBrowPivot\n"
        "    property alias leftEyePivotNode: leftEyePivot\n"
        "    property alias rightEyePivotNode: rightEyePivot\n"
    )
    if root_marker not in text:
        raise RuntimeError("Unexpected Balsam root layout")
    text = text.replace(root_marker, root_marker + aliases, 1)
    qml_path.write_text(text, encoding="utf-8")


def main() -> int:
    if not SOURCE.is_file():
        raise SystemExit(f"Character GLB not found: {SOURCE}")
    if not BALSAM.is_file():
        raise SystemExit(f"Qt Balsam is not installed in this Python environment: {BALSAM}")
    DESTINATION.mkdir(parents=True, exist_ok=True)
    for old_qml in DESTINATION.glob("*.qml"):
        old_qml.unlink()
    mesh_dir = DESTINATION / "meshes"
    if mesh_dir.exists():
        for old_mesh in mesh_dir.glob("*.mesh"):
            old_mesh.unlink()
    # Balsam writes its component and meshes to the current directory.
    subprocess.run([str(BALSAM), str(SOURCE)], cwd=DESTINATION, check=True)
    qml_files = list(DESTINATION.glob("*.qml"))
    meshes = list((DESTINATION / "meshes").glob("*.mesh"))
    if len(qml_files) != 1 or not meshes:
        raise SystemExit(f"Unexpected Balsam output: {len(qml_files)} QML, {len(meshes)} mesh assets")
    attach_leg_pivots(qml_files[0])
    print(f"Generated {qml_files[0].relative_to(ROOT)} and {len(meshes)} mesh assets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
