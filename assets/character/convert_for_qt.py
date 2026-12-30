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
    left_foot = [
        "left_lower_trouser", "left_ankle_cuff", "left_sneaker", "left_sneaker_sole",
        "left_sneaker_toe", "left_sneaker_tongue", "left_sneaker_flash",
        "left_lace_1", "left_lace_2", "left_lace_3",
    ]
    right_foot = [
        "right_lower_trouser", "right_ankle_cuff", "right_sneaker", "right_sneaker_sole",
        "right_sneaker_toe", "right_sneaker_tongue", "right_sneaker_flash",
        "right_lace_1", "right_lace_2", "right_lace_3",
    ]
    groups = {
        "leftLegPivot": {"position": (-0.29, 2.20, 0.0), "parent": None, "models": ["left_upper_trouser"]},
        "leftKneePivot": {"position": (-0.29, 1.32, 0.0), "parent": "leftLegPivot", "models": left_foot},
        "rightLegPivot": {"position": (0.29, 2.20, 0.0), "parent": None, "models": ["right_upper_trouser", "swoosh_main", "swoosh_tail"]},
        "rightKneePivot": {"position": (0.29, 1.32, 0.0), "parent": "rightLegPivot", "models": right_foot},
        "lowerArmPivot": {"position": (0.66, 3.60, 0.0), "parent": None, "models": ["lower_upper_sleeve", "lower_shoulder", "lower_forearm", "lower_cuff", "hand_resting_at_pocket"]},
        "raisedArmPivot": {"position": (-0.66, 3.60, 0.0), "parent": None, "models": ["raised_upper_sleeve", "raised_shoulder", "raised_forearm", "raised_cuff", "waving_palm", "wave_finger_1", "wave_finger_2", "wave_finger_3", "wave_finger_4", "wave_fingertip_1", "wave_fingertip_2", "wave_fingertip_3", "wave_fingertip_4", "wave_thumb", "wave_thumb_tip"]},
        "leftBrowPivot": {"position": (-0.29, 4.94, 0.50), "parent": None, "models": ["eyebrow"]},
        "rightBrowPivot": {"position": (0.29, 4.94, 0.50), "parent": None, "models": ["eyebrow_001"]},
        "leftEyePivot": {"position": (-0.29, 4.67, 0.682), "parent": None, "models": ["visible_eye_behind_lens", "eye_glint"]},
        "rightEyePivot": {"position": (0.29, 4.67, 0.682), "parent": None, "models": ["visible_eye_behind_lens_001", "eye_glint_001"]},
        "seatPivot": {"position": (0.0, 1.45, 0.0), "parent": None, "models": ["seat_cushion", "seat_leg_1", "seat_leg_2", "seat_leg_3", "seat_leg_4"], "visible": False},
    }
    source_blocks: dict[str, tuple[int, int, str, tuple[float, float, float]]] = {}
    for group in groups.values():
        for model_id in group["models"]:
            start, end, block = extract_block(text, model_id)
            match = re.search(r"position: Qt\.vector3d\((-?[0-9.]+), (-?[0-9.]+), (-?[0-9.]+)\)", block)
            if match is None:
                # Balsam omits a zero position (e.g. curves exported as meshes)
                world = (0.0, 0.0, 0.0)
            else:
                world = tuple(float(v) for v in match.groups())
            source_blocks[model_id] = (start, end, block, world)

    def qml_node(group_id: str, indent: int) -> str:
        group = groups[group_id]
        position = group["position"]
        parent_id = group["parent"]
        if parent_id is not None:
            parent_position = groups[parent_id]["position"]
            position = tuple(position[i] - parent_position[i] for i in range(3))
        pad = " " * indent
        inner = " " * (indent + 4)
        children = []
        for model_id in group["models"]:
            _, _, block, world = source_blocks[model_id]
            pivot_world = group["position"]
            local = tuple(world[i] - pivot_world[i] for i in range(3))
            match = re.search(r"position: Qt\.vector3d\((-?[0-9.]+), (-?[0-9.]+), (-?[0-9.]+)\)", block)
            pos_text = "position: Qt.vector3d(" + ", ".join(f"{v:.6g}" for v in local) + ")"
            if match:
                block = block[:match.start()] + pos_text + block[match.end():]
            else:
                block = re.sub(
                    r'(?m)^(\s*)(objectName: "[^"]*"\n)',
                    lambda m: m.group(0) + m.group(1) + pos_text + "\n",
                    block,
                    count=1,
                )
            children.append("\n".join(inner + line[8:] if line.strip() else "" for line in block.splitlines()))
        for child_id, child in groups.items():
            if child["parent"] == group_id:
                children.append(qml_node(child_id, indent + 4))
        return (
            f"{pad}Node {{\n{inner}id: {group_id}\n{inner}objectName: \"{group_id}\"\n"
            f"{inner}position: Qt.vector3d({position[0]}, {position[1]}, {position[2]})\n"
            + (f"{inner}visible: false\n" if group.get("visible") is False else "")
            + "\n".join(children) + f"\n{pad}}}"
        )

    replacements: dict[int, tuple[int, str]] = {}
    consumed = set(source_blocks)
    for group_id, group in groups.items():
        if group["parent"] is not None:
            continue
        descendant_ids = list(group["models"])
        for child_id, child in groups.items():
            if child["parent"] == group_id:
                descendant_ids.extend(child["models"])
        starts = [source_blocks[model_id][0] for model_id in descendant_ids]
        first_model = min(descendant_ids, key=lambda model_id: source_blocks[model_id][0])
        first_start, first_end = source_blocks[first_model][0:2]
        replacements[first_start] = (first_end, qml_node(group_id, 8))
        for model_id in descendant_ids:
            start, end = source_blocks[model_id][0:2]
            if start != first_start:
                replacements[start] = (end, "")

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
        "    property alias seatPivotNode: seatPivot\n"
        "    property alias leftKneePivotNode: leftKneePivot\n"
        "    property alias rightKneePivotNode: rightKneePivot\n"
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
