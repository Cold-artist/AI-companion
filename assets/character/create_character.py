"""Create the Shubh Companion character model in Blender (v2, chibi likeness).

Run from the repository root with:
  blender --background --python assets/character/create_character.py

Design follows the supplied reference image:
- Chibi proportions with an oversized stylised head.
- Voluminous wavy dark hair parted in the middle.
- Thick black rectangular sunglasses with dark lenses and visible eyes.
- Friendly smile, small nose, dark eyebrows.
- Charcoal zip-up bomber jacket over a dark hoodie, ribbed hem and cuffs,
  chest patch, side pockets.
- Light grey baggy sweatpants with drawstring and white swoosh on the left thigh.
- Black-and-white low-top sneakers.
- Right hand (viewer left) raised in a wave; left hand in pocket.
"""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "assets" / "character" / "shubh_companion.glb"

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color, roughness=0.72, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


SKIN = material("warm skin", (0.86, 0.60, 0.44))
BLUSH = material("soft cheek", (0.80, 0.52, 0.40))
HAIR = material("dark wavy hair", (0.035, 0.028, 0.026))
JACKET = material("charcoal bomber jacket", (0.050, 0.056, 0.064))
HOODIE = material("dark hoodie", (0.020, 0.022, 0.024))
PANTS = material("light grey sweatpants", (0.62, 0.64, 0.65))
CUFF = material("sweatpant cuff", (0.55, 0.57, 0.58))
SHOES = material("black sneakers", (0.020, 0.022, 0.026))
SOLE = material("white sneaker soles", (0.93, 0.93, 0.90))
GLASSES = material("black sunglasses", (0.006, 0.008, 0.012), 0.18, 0.1)
LENS = material("dark sunglass lens", (0.032, 0.024, 0.020), 0.12)
EYE = material("dark eyes", (0.030, 0.018, 0.012), 0.2)
MOUTH = material("smile", (0.28, 0.09, 0.08))
DETAIL = material("subtle jacket details", (0.22, 0.24, 0.26), 0.5, 0.15)
ZIP = material("zipper", (0.45, 0.46, 0.47), 0.35, 0.5)
STOOL = material("stool wood", (0.28, 0.18, 0.12), 0.72, 0.0)


def uv(name, loc, scale, mat, segments=20, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, ring_count=rings, location=loc
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def box(name, loc, scale, mat, bevel=0.12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("soft rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 4
        obj.modifiers.new("weighted corner normals", "WEIGHTED_NORMAL")
    return obj


def link(name, a, b, radius, mat):
    direction = Vector(b) - Vector(a)
    mid = (Vector(a) + Vector(b)) / 2
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, radius=radius, depth=direction.length, location=mid
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def curve(name, points, radius, mat, resolution=16, bevel_res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = resolution
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    spline = cu.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for control, position in zip(spline.bezier_points, points):
        control.co = position
        control.handle_left_type = "AUTO"
        control.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# Feet and sneakers (black panels, white toe box, white soles and laces)
# ---------------------------------------------------------------------------
for side, x in (("left", -0.29), ("right", 0.29)):
    box(f"{side} sneaker sole", (x, -0.10, 0.13), (0.54, 0.98, 0.22), SOLE, 0.09)
    box(f"{side} sneaker", (x, -0.05, 0.35), (0.50, 0.88, 0.38), SHOES, 0.14)
    uv(f"{side} sneaker toe", (x, -0.45, 0.28), (0.25, 0.24, 0.16), SOLE)
    box(f"{side} sneaker tongue", (x, -0.08, 0.53), (0.21, 0.22, 0.09), SOLE, 0.035)
    for i in range(3):
        box(
            f"{side} lace {i+1}",
            (x, -0.34 + i * 0.15, 0.54 - i * 0.03),
            (0.26, 0.04, 0.03),
            SOLE,
            0.014,
        )
    # White side panel flash
    box(f"{side} sneaker flash", (x + (0.255 if side == "right" else -0.255), -0.12, 0.32), (0.03, 0.46, 0.18), SOLE, 0.02)

# ---------------------------------------------------------------------------
# Baggy light-grey sweatpants with ankle cuffs, drawstring, white swoosh
# ---------------------------------------------------------------------------
uv("sweatpants hips", (0, 0, 2.38), (0.54, 0.37, 0.30), PANTS)
for side, x in (("left", -0.29), ("right", 0.29)):
    uv(f"{side} upper trouser", (x, 0, 1.60), (0.37, 0.41, 0.74), PANTS)
    uv(f"{side} lower trouser", (x, 0, 0.88), (0.35, 0.39, 0.56), PANTS)
    uv(f"{side} ankle cuff", (x, 0, 0.57), (0.27, 0.29, 0.15), CUFF)
for side in (-1, 1):
    link("sweatpant drawstring", (side * 0.07, -0.38, 2.42), (side * 0.07, -0.40, 2.15), 0.019, SOLE)
    uv("sweatpant drawstring tip", (side * 0.07, -0.40, 2.12), (0.028, 0.028, 0.045), SOLE, 12, 8)
    uv("sweatpant pocket", (side * 0.43, -0.16, 2.20), (0.16, 0.20, 0.16), PANTS)

# White swoosh on the character's left thigh (viewer right, +X)
curve(
    "swoosh main",
    [
        (0.20, -0.365, 2.12),
        (0.30, -0.385, 1.99),
        (0.42, -0.375, 1.94),
        (0.50, -0.34, 2.03),
        (0.47, -0.33, 2.10),
        (0.40, -0.365, 2.04),
    ],
    0.036,
    SOLE,
)
curve(
    "swoosh tail",
    [
        (0.50, -0.34, 2.03),
        (0.54, -0.31, 2.10),
        (0.50, -0.30, 2.16),
    ],
    0.030,
    SOLE,
)

# ---------------------------------------------------------------------------
# Hoodie and puffy charcoal bomber jacket
# ---------------------------------------------------------------------------
uv("hoodie body", (0, 0, 3.05), (0.57, 0.34, 0.72), HOODIE)
box("bomber jacket body", (0, -0.01, 3.03), (1.30, 0.74, 1.44), JACKET, 0.26)
box("jacket ribbed hem", (0, -0.01, 2.42), (1.22, 0.72, 0.16), JACKET, 0.07)
box("jacket zipper", (0, -0.385, 3.08), (0.05, 0.035, 1.18), ZIP, 0.015)
box("jacket zip pull", (0, -0.415, 2.86), (0.09, 0.045, 0.16), DETAIL, 0.025)
box("jacket chest patch", (0.33, -0.385, 3.44), (0.18, 0.025, 0.10), DETAIL, 0.02)
for side in (-1, 1):
    box("jacket pocket", (side * 0.33, -0.35, 2.80), (0.32, 0.055, 0.28), JACKET, 0.08)
    box("jacket pocket welt", (side * 0.33, -0.385, 2.93), (0.30, 0.03, 0.045), DETAIL, 0.015)
    box("jacket collar", (side * 0.30, -0.32, 3.76), (0.34, 0.20, 0.16), JACKET, 0.06, rot=(0, 0, side * 0.22))
# Hood folded behind the neck, with the dark hoodie showing at the collar
uv("hood", (0, 0.30, 3.82), (0.48, 0.30, 0.34), HOODIE)
uv("hoodie collar", (0, -0.30, 3.66), (0.26, 0.14, 0.22), HOODIE)
for side in (-1, 1):
    link("hood drawstring", (side * 0.11, -0.44, 3.56), (side * 0.11, -0.45, 3.24), 0.018, DETAIL)
    uv("hood drawstring tip", (side * 0.11, -0.45, 3.21), (0.026, 0.026, 0.042), DETAIL, 12, 8)

# ---------------------------------------------------------------------------
# Arms: right arm (viewer left) waves; left arm rests in pocket
# ---------------------------------------------------------------------------
# Viewer-right arm (character's left) tucked into pocket
link("lower upper sleeve", (0.66, 0, 3.60), (0.90, -0.02, 3.05), 0.21, JACKET)
uv("lower shoulder", (0.66, 0, 3.60), (0.24, 0.23, 0.24), JACKET)
link("lower forearm", (0.90, -0.02, 3.05), (0.62, -0.14, 2.72), 0.155, JACKET)
box("lower cuff", (0.61, -0.15, 2.71), (0.26, 0.26, 0.12), DETAIL, 0.05, rot=(0.35, 0, -0.35))
uv("hand resting at pocket", (0.52, -0.30, 2.54), (0.13, 0.10, 0.16), SKIN)

# Viewer-left arm (character's right) raised waving
link("raised upper sleeve", (-0.66, 0, 3.60), (-1.02, -0.06, 3.44), 0.21, JACKET)
uv("raised shoulder", (-0.66, 0, 3.60), (0.24, 0.23, 0.24), JACKET)
link("raised forearm", (-1.02, -0.06, 3.44), (-1.10, -0.10, 3.96), 0.155, JACKET)
box("raised cuff", (-1.10, -0.10, 3.98), (0.27, 0.27, 0.13), DETAIL, 0.05)
uv("waving palm", (-1.11, -0.12, 4.16), (0.17, 0.11, 0.21), SKIN)
# Four spread fingers and a thumb, palm facing the viewer
finger_x = [-1.25, -1.16, -1.07, -0.98]
finger_top = [4.52, 4.60, 4.58, 4.44]
for i, (fx, top) in enumerate(zip(finger_x, finger_top), start=1):
    link(f"wave finger {i}", (fx, -0.12, 4.26), (fx + (fx + 1.11) * 0.15, -0.12, top), 0.042, SKIN)
    uv(f"wave fingertip {i}", (fx + (fx + 1.11) * 0.15, -0.12, top), (0.048, 0.042, 0.055), SKIN, 12, 8)
link("wave thumb", (-1.22, -0.13, 4.08), (-1.37, -0.14, 4.22), 0.048, SKIN)
uv("wave thumb tip", (-1.38, -0.14, 4.24), (0.055, 0.048, 0.06), SKIN, 12, 8)

# ---------------------------------------------------------------------------
# Head: oversized stylised head, ears, face, smile, nose
# ---------------------------------------------------------------------------
uv("neck", (0, 0, 3.92), (0.22, 0.22, 0.22), SKIN)
uv("face", (0, -0.04, 4.58), (0.64, 0.54, 0.62), SKIN, 28, 18)
uv("jaw", (0, -0.10, 4.28), (0.50, 0.42, 0.42), SKIN, 24, 16)
for side in (-1, 1):
    uv("ear", (side * 0.64, -0.02, 4.50), (0.11, 0.12, 0.17), SKIN)
    uv("cheek", (side * 0.37, -0.47, 4.36), (0.10, 0.045, 0.065), BLUSH, 12, 8)

# Friendly closed-mouth smile
curve(
    "smile",
    [
        (-0.19, -0.48, 4.33),
        (-0.09, -0.525, 4.265),
        (0.0, -0.54, 4.245),
        (0.09, -0.525, 4.265),
        (0.19, -0.48, 4.33),
    ],
    0.019,
    MOUTH,
)
uv("nose", (0, -0.57, 4.45), (0.065, 0.08, 0.06), SKIN, 16, 10)

# ---------------------------------------------------------------------------
# Voluminous wavy dark hair, parted in the middle
# ---------------------------------------------------------------------------
uv("hair cap", (0, 0.08, 5.05), (0.68, 0.60, 0.48), HAIR, 24, 14)
uv("hair back", (0, 0.28, 4.66), (0.62, 0.42, 0.48), HAIR, 24, 14)
uv("hair side left", (-0.56, 0.02, 4.72), (0.24, 0.38, 0.42), HAIR, 16, 10)
uv("hair side right", (0.56, 0.02, 4.72), (0.24, 0.38, 0.42), HAIR, 16, 10)
for side in (-1, 1):
    # Big center-parted wave sweeping across the forehead
    curve("hair wave top", [
        (side * 0.08, -0.38, 5.54),
        (side * 0.24, -0.52, 5.56),
        (side * 0.46, -0.48, 5.42),
        (side * 0.64, -0.34, 5.18),
        (side * 0.66, -0.26, 4.98),
    ], 0.145, HAIR)
    curve("hair wave middle", [
        (side * 0.10, -0.42, 5.38),
        (side * 0.26, -0.52, 5.30),
        (side * 0.50, -0.46, 5.14),
        (side * 0.68, -0.28, 4.98),
        (side * 0.72, -0.18, 4.80),
    ], 0.125, HAIR)
    curve("hair wave fringe", [
        (side * 0.16, -0.44, 5.24),
        (side * 0.30, -0.52, 5.14),
        (side * 0.48, -0.42, 5.02),
    ], 0.095, HAIR)
    # Side curls in front of the ears
    curve("hair curl", [
        (side * 0.56, -0.24, 5.06),
        (side * 0.70, -0.22, 4.86),
        (side * 0.62, -0.26, 4.66),
        (side * 0.72, -0.18, 4.50),
        (side * 0.62, -0.12, 4.38),
    ], 0.10, HAIR)
    # Outer back wave for volume
    curve("hair back wave", [
        (side * 0.30, 0.12, 5.44),
        (side * 0.56, 0.14, 5.26),
        (side * 0.70, 0.16, 5.00),
        (side * 0.68, 0.20, 4.74),
        (side * 0.74, 0.20, 4.52),
    ], 0.12, HAIR)

# ---------------------------------------------------------------------------
# Thick black rectangular sunglasses with dark lenses and visible eyes
# ---------------------------------------------------------------------------
for side in (-1, 1):
    # Frames sit in front of the face; lenses are slightly inset in the frames
    box("sunglasses frame", (side * 0.29, -0.605, 4.67), (0.56, 0.09, 0.36), GLASSES, 0.09)
    box("sunglasses lens", (side * 0.29, -0.648, 4.67), (0.46, 0.055, 0.27), LENS, 0.075)
    # Temple arms to the ears
    box("sunglasses temple", (side * 0.57, -0.30, 4.68), (0.055, 0.62, 0.09), GLASSES, 0.02)
    # Eyes and glints drawn on the lens surface
    uv("visible eye behind lens", (side * 0.29, -0.682, 4.67), (0.085, 0.02, 0.075), EYE, 16, 10)
    uv("eye glint", (side * 0.265, -0.696, 4.70), (0.018, 0.010, 0.019), SOLE, 12, 8)
    uv("eyebrow", (side * 0.29, -0.50, 4.94), (0.19, 0.05, 0.06), HAIR, 16, 10)
box("sunglasses bridge", (0, -0.625, 4.69), (0.16, 0.07, 0.09), GLASSES, 0.03)

# ---------------------------------------------------------------------------
# Simple low stool, visible only in the Sitting state (controlled in QML)
# ---------------------------------------------------------------------------
box("seat cushion", (0, 0, 1.45), (0.95, 0.68, 0.15), STOOL, 0.08)
for index, (x, y) in enumerate(
    ((-0.34, -0.22), (0.34, -0.22), (-0.34, 0.22), (0.34, 0.22)), start=1
):
    box(f"seat leg {index}", (x, y, 0.72), (0.10, 0.10, 1.30), STOOL, 0.03)

# ---------------------------------------------------------------------------
# Export GLB + local preview render
# ---------------------------------------------------------------------------
bpy.ops.object.select_all(action="SELECT")
bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
bpy.ops.export_scene.gltf(
    filepath=str(OUTPUT), export_format="GLB", use_selection=True, export_apply=True
)
print(f"Exported character model: {OUTPUT}")

preview_dir = ROOT / "data"
preview_dir.mkdir(exist_ok=True)
bpy.ops.object.camera_add(location=(4.8, -9.5, 4.2))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, 0, 3.0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 62
bpy.context.scene.camera = camera
for name, loc, energy, size in (
    ("key", (4, -5, 7), 520, 5),
    ("fill", (-4, -3, 4), 200, 4),
    ("rim", (1, 4, 6), 340, 3),
):
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 3.0)) - light.location).to_track_quat("-Z", "Y").to_euler()
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 700
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(preview_dir / "character_preview.png")
scene.world.color = (0.12, 0.14, 0.18)
bpy.ops.render.render(write_still=True)
print(f"Rendered local review image: {scene.render.filepath}")
