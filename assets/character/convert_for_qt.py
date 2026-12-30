"""Convert the character GLB into Qt Quick 3D QML/mesh assets with Balsam."""

from __future__ import annotations

import subprocess
import sysconfig
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets" / "character" / "shubh_companion.glb"
DESTINATION = ROOT / "src" / "companion" / "ui" / "character_asset"
BALSAM = Path(sysconfig.get_paths()["purelib"]) / "PySide6" / "balsam.exe"


def main() -> int:
    if not SOURCE.is_file():
        raise SystemExit(f"Character GLB not found: {SOURCE}")
    if not BALSAM.is_file():
        raise SystemExit(f"Qt Balsam is not installed in this Python environment: {BALSAM}")
    DESTINATION.mkdir(parents=True, exist_ok=True)
    # Balsam writes its component and meshes to the current directory.
    subprocess.run([str(BALSAM), str(SOURCE)], cwd=DESTINATION, check=True)
    qml_files = list(DESTINATION.glob("*.qml"))
    meshes = list((DESTINATION / "meshes").glob("*.mesh"))
    if len(qml_files) != 1 or not meshes:
        raise SystemExit(f"Unexpected Balsam output: {len(qml_files)} QML, {len(meshes)} mesh assets")
    print(f"Generated {qml_files[0].relative_to(ROOT)} and {len(meshes)} mesh assets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
