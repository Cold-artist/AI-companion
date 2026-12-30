"""Create the Shubh Companion character model in Blender (v3, reference match).

Run from the repository root with:
  blender --background --python assets/character/create_character.py

Design follows the supplied reference image:
- Chibi proportions with an oversized stylised head and big hair.
- Voluminous wavy near-black hair parted in the middle.
- Thick black rounded sunglasses with dark brown lenses and visible eyes.
- Friendly closed-mouth smile, small nose, thick dark eyebrows.
- Charcoal zip-up bomber jacket over a dark hoodie, ribbed hem, chest patch,
  side pockets, collar lapels.
- Light grey baggy sweatpants with drawstring and white swoosh on the
  character's left thigh.
- Black-and-white low-top chunky sneakers.
- Both arms rest naturally: left hand tucked in pocket, right arm relaxed.
"""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "assets" / "character" / "shubh_companion.glb"

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color, roughness=0.68, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


SKIN = material("warm skin", (0.89, 0.62, 0.46))
BLUSH = material("soft cheek", (0.86, 0.56, 0.42))
HAIR = material("dark wavy hair", (0.028, 0.024, 0.026), 0.48)
JACKET = material("charcoal bomber jacket", (0.048, 0.054, 0.062), 0.58)
JACKET_TRIM = material("jacket cuffs and hem", (0.032, 0.036, 0.042), 0.8)
HOODIE = material("dark hoodie", (0.016, 0.018, 0.020), 0.85)
PANTS = material("light grey sweatpants", (0.63, 0.65, 0.66), 0.85)
CUFF = material("sweatpant cuff", (0.56, 0.58, 0.59), 0.85)
SHOES = material("black sneakers", (0.020, 0.022, 0.026), 0.55)
SOLE = material("white sneaker soles", (0.93, 0.93, 0.90), 0.6)
GLASSES = material("black sunglasses", (0.008, 0.010, 0.014), 0.22, 0.1)
LENS = material("dark brown sunglass lens", (0.055, 0.038, 0.032), 0.08)
EYE = material("dark eyes", (0.020, 0.012, 0.010), 0.18)
MOUTH = material("smile", (0.26, 0.08, 0.07), 0.7)
DETAIL = material("subtle jacket details", (0.20, 0.22, 0.24), 0.45, 0.2)
ZIP = material("zipper", (0.40, 0.41, 0.43), 0.35, 0.5)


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


def box(name, loc, dims, mat, bevel=0.12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("soft rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 4
        obj.modifiers.new("weighted corner normals", "WEIGHTED_NORMAL")
    bpy.ops.object.shade_smooth()
    return obj


def taper(name, a, b, r1, r2, mat, vertices=24):
    """Rounded tapered limb segment from point *a* (radius r1) to *b* (r2)."""
    direction = Vector(b) - Vector(a)
    mid = (Vector(a) + Vector(b)) / 2
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices,
        radius1=r1,
        radius2=r2,
        depth=direction.length,
        location=mid,
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("soft edges", "BEVEL")
    mod.width = min(r1, r2) * 0.35
    mod.segments = 3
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
# Feet and chunky black-and-white sneakers
# ---------------------------------------------------------------------------
for side, x in (("left", -0.32), ("right", 0.32)):
    box(f"{side} sneaker sole", (x, -0.12, 0.13), (0.60, 1.04, 0.22), SOLE, 0.10)
    box(f"{side} sneaker", (x, -0.06, 0.36), (0.52, 0.88, 0.36), SHOES, 0.15)
    uv(f"{side} sneaker toe", (x, -0.46, 0.30), (0.27, 0.26, 0.17), SOLE)
    box(f"{side} sneaker tongue", (x, -0.12, 0.55), (0.22, 0.24, 0.10), SOLE, 0.04)
    for i in range(3):
        box(
            f"{side} lace {i+1}",
            (x, -0.38 + i * 0.14, 0.56 - i * 0.03),
            (0.28, 0.045, 0.035),
            SOLE,
            0.015,
        )
    flash_x = x + (-0.265 if side == "left" else 0.265)
    box(f"{side} sneaker flash", (flash_x, -0.08, 0.33), (0.035, 0.52, 0.22), SOLE, 0.03)

# ---------------------------------------------------------------------------
# Baggy light-grey sweatpants with ankle cuffs, drawstring, white swoosh
# ---------------------------------------------------------------------------
uv("sweatpants hips", (0, 0.0, 2.42), (0.56, 0.40, 0.30), PANTS)
for side, x in (("left", -0.32), ("right", 0.32)):
    taper(f"{side} upper trouser", (x, 0.0, 1.36), (x, 0.0, 2.24), 0.35, 0.40, PANTS)
    taper(f"{side} lower trouser", (x, 0.0, 0.78), (x, 0.0, 1.40), 0.29, 0.35, PANTS)
    uv(f"{side} ankle cuff", (x, 0.0, 0.70), (0.27, 0.29, 0.13), CUFF)
uv("trouser crotch", (0.0, 0.0, 2.25), (0.42, 0.36, 0.28), PANTS)
for side in (-1, 1):
    taper("sweatpant drawstring", (side * 0.09, -0.39, 2.66), (side * 0.09, -0.42, 2.36), 0.020, 0.020, SOLE, 12)
    uv("sweatpant drawstring tip", (side * 0.09, -0.42, 2.32), (0.030, 0.030, 0.05), SOLE, 12, 8)
    uv("sweatpant pocket", (side * 0.47, -0.14, 2.42), (0.16, 0.22, 0.18), PANTS)

# White swoosh on the character's left thigh (viewer right, +X)
curve(
    "swoosh main",
    [
        (0.26, -0.375, 2.20),
        (0.33, -0.395, 2.08),
        (0.42, -0.405, 2.01),
        (0.52, -0.385, 2.03),
        (0.59, -0.35, 2.12),
        (0.52, -0.375, 2.08),
        (0.44, -0.395, 2.09),
        (0.36, -0.375, 2.16),
    ],
    0.036,
    SOLE,
)

# ---------------------------------------------------------------------------
# Hoodie and puffy charcoal bomber jacket
# ---------------------------------------------------------------------------
uv("hoodie body", (0, 0.0, 3.25), (0.58, 0.36, 0.74), HOODIE)
box("bomber jacket body", (0, -0.01, 3.33), (1.36, 0.78, 1.28), JACKET, 0.30)
box("jacket ribbed hem", (0, -0.01, 2.66), (1.26, 0.76, 0.18), JACKET_TRIM, 0.09)
box("jacket zipper", (0, -0.405, 3.33), (0.055, 0.04, 1.04), ZIP, 0.015)
box("jacket zip pull", (0, -0.435, 3.02), (0.09, 0.05, 0.17), DETAIL, 0.025)
box("jacket chest patch", (0.36, -0.405, 3.68), (0.20, 0.03, 0.10), DETAIL, 0.02)
for side in (-1, 1):
    box("jacket pocket", (side * 0.35, -0.36, 2.96), (0.34, 0.06, 0.30), JACKET, 0.09)
    box("jacket pocket welt", (side * 0.35, -0.40, 3.10), (0.32, 0.035, 0.05), DETAIL, 0.015)
    box(
        "jacket collar",
        (side * 0.26, -0.34, 3.98),
        (0.30, 0.16, 0.12),
        JACKET,
        0.05,
        rot=(0, 0, side * 0.28),
    )
uv("hood", (0, 0.32, 4.06), (0.50, 0.32, 0.36), HOODIE)
uv("hoodie collar", (0, -0.32, 3.90), (0.28, 0.15, 0.24), HOODIE)
for side in (-1, 1):
    taper("hood drawstring", (side * 0.11, -0.46, 3.82), (side * 0.11, -0.47, 3.50), 0.018, 0.018, DETAIL, 12)
    uv("hood drawstring tip", (side * 0.11, -0.47, 3.47), (0.026, 0.026, 0.042), DETAIL, 12, 8)

# ---------------------------------------------------------------------------
# Arms resting naturally: left hand in pocket, right arm relaxed at the side
# ---------------------------------------------------------------------------
# Character's left arm (viewer right, +X) - hand tucked into the pocket
taper("left upper sleeve", (0.68, 0.0, 3.58), (0.90, -0.02, 2.96), 0.24, 0.20, JACKET)
uv("left shoulder", (0.68, 0.0, 3.58), (0.25, 0.24, 0.25), JACKET)
taper("left forearm", (0.90, -0.02, 2.96), (0.64, -0.26, 2.60), 0.20, 0.16, JACKET)
uv("left cuff", (0.63, -0.27, 2.58), (0.18, 0.17, 0.10), JACKET_TRIM)
uv("left hand", (0.55, -0.34, 2.50), (0.13, 0.11, 0.15), SKIN)

# Character's right arm (viewer left, -X) - relaxed at the side, no waving
taper("right upper sleeve", (-0.68, 0.0, 3.58), (-0.88, -0.03, 2.98), 0.24, 0.20, JACKET)
uv("right shoulder", (-0.68, 0.0, 3.58), (0.25, 0.24, 0.25), JACKET)
taper("right forearm", (-0.88, -0.03, 2.98), (-0.84, -0.10, 2.36), 0.20, 0.16, JACKET)
uv("right cuff", (-0.84, -0.10, 2.33), (0.18, 0.17, 0.10), JACKET_TRIM)
uv("right hand", (-0.84, -0.12, 2.13), (0.14, 0.12, 0.19), SKIN)
uv("right thumb", (-0.72, -0.16, 2.20), (0.055, 0.065, 0.09), SKIN, 14, 10)

# ---------------------------------------------------------------------------
# Head: oversized stylised head, ears, face, smile, nose
# ---------------------------------------------------------------------------
taper("neck", (0, 0.0, 3.95), (0, 0.0, 4.28), 0.21, 0.22, SKIN)
uv("face", (0, -0.04, 4.72), (0.66, 0.55, 0.60), SKIN, 32, 20)
uv("jaw", (0, -0.10, 4.40), (0.50, 0.43, 0.40), SKIN, 24, 16)
for side in (-1, 1):
    uv("ear", (side * 0.66, -0.02, 4.66), (0.10, 0.12, 0.17), SKIN)

# Friendly closed-mouth smile
curve(
    "smile",
    [
        (-0.20, -0.505, 4.47),
        (-0.10, -0.555, 4.40),
        (0.0, -0.57, 4.385),
        (0.10, -0.555, 4.40),
        (0.20, -0.505, 4.47),
    ],
    0.021,
    MOUTH,
)
uv("nose", (0, -0.60, 4.60), (0.065, 0.08, 0.06), SKIN, 16, 10)

# ---------------------------------------------------------------------------
# Voluminous wavy near-black hair, parted in the middle
# ---------------------------------------------------------------------------
uv("hair cap", (0, 0.06, 5.30), (0.72, 0.62, 0.46), HAIR, 28, 16)
uv("hair back", (0, 0.26, 4.82), (0.66, 0.44, 0.55), HAIR, 28, 16)
uv("hair side left", (-0.60, 0.04, 4.88), (0.22, 0.40, 0.42), HAIR, 18, 12)
uv("hair side right", (0.60, 0.04, 4.88), (0.22, 0.40, 0.42), HAIR, 18, 12)
for side in (-1, 1):
    # Big center-parted wave sweeping across the forehead
    curve("hair wave top", [
        (side * 0.04, -0.30, 5.72),
        (side * 0.26, -0.48, 5.70),
        (side * 0.52, -0.46, 5.52),
        (side * 0.68, -0.34, 5.26),
        (side * 0.72, -0.22, 5.02),
        (side * 0.62, -0.24, 4.82),
    ], 0.140, HAIR)
    curve("hair wave middle", [
        (side * 0.10, -0.46, 5.52),
        (side * 0.32, -0.56, 5.42),
        (side * 0.54, -0.50, 5.24),
        (side * 0.66, -0.36, 5.08),
    ], 0.115, HAIR)
    curve("hair wave fringe", [
        (side * 0.16, -0.50, 5.36),
        (side * 0.34, -0.55, 5.24),
        (side * 0.48, -0.46, 5.14),
    ], 0.085, HAIR)
    # Side curls in front of the ears
    curve("hair curl", [
        (side * 0.62, -0.22, 5.10),
        (side * 0.74, -0.18, 4.88),
        (side * 0.66, -0.24, 4.68),
        (side * 0.74, -0.14, 4.50),
        (side * 0.64, -0.10, 4.36),
    ], 0.095, HAIR)
    # Outer back wave for volume
    curve("hair back wave", [
        (side * 0.34, 0.14, 5.60),
        (side * 0.58, 0.16, 5.40),
        (side * 0.72, 0.18, 5.10),
        (side * 0.70, 0.22, 4.82),
        (side * 0.72, 0.20, 4.55),
    ], 0.120, HAIR)

# ---------------------------------------------------------------------------
# Thick black rounded sunglasses with dark brown lenses and visible eyes
# ---------------------------------------------------------------------------
for side in (-1, 1):
    box("sunglasses frame", (side * 0.30, -0.615, 4.80), (0.64, 0.10, 0.48), GLASSES, 0.16)
    box("sunglasses lens", (side * 0.30, -0.663, 4.80), (0.53, 0.06, 0.37), LENS, 0.13)
    box("sunglasses temple", (side * 0.62, -0.30, 4.82), (0.06, 0.66, 0.10), GLASSES, 0.025)
    uv("visible eye behind lens", (side * 0.30, -0.695, 4.80), (0.105, 0.024, 0.095), EYE, 18, 12)
    uv("eye glint", (side * 0.268, -0.710, 4.84), (0.022, 0.010, 0.023), SOLE, 12, 8)
    uv("eyebrow", (side * 0.30, -0.545, 5.13), (0.22, 0.05, 0.065), HAIR, 18, 10)
box("sunglasses bridge", (0, -0.64, 4.86), (0.16, 0.075, 0.10), GLASSES, 0.035)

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
    ("key", (4, -5, 7), 620, 5),
    ("fill", (-4, -3, 4), 260, 4),
    ("rim", (1, 4, 6), 420, 3),
):
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 3.0)) - light.location).to_track_quat("-Z", "Y").to_euler()
scene = bpy.context.scene
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = engine
        break
    except Exception:
        continue
try:
    scene.view_settings.view_transform = "Standard"
except Exception:
    pass
scene.render.resolution_x = 700
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(preview_dir / "character_preview.png")
scene.world.color = (0.16, 0.17, 0.20)
bpy.ops.render.render(write_still=True)
print(f"Rendered local review image: {scene.render.filepath}")
