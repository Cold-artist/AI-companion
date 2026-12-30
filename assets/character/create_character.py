"""Create the first editable low-poly Shubh Companion model with Blender.

Run from the repository root with:
  blender --background --python assets/character/create_character.py

This is a deliberately simple first-pass model, not a final likeness sculpt.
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

SKIN = material("warm skin", (0.72, 0.40, 0.25))
HAIR = material("dark wavy hair", (0.035, 0.025, 0.022))
JACKET = material("charcoal bomber jacket", (0.055, 0.065, 0.075))
HOODIE = material("dark hoodie", (0.12, 0.13, 0.14))
PANTS = material("light grey sweatpants", (0.53, 0.55, 0.56))
SHOES = material("black sneakers", (0.025, 0.03, 0.04))
SOLE = material("white sneaker soles", (0.88, 0.88, 0.84))
GLASSES = material("black sunglasses", (0.008, 0.01, 0.015), 0.22, 0.1)
EYE = material("dark eyes", (0.045, 0.025, 0.018), 0.24)
DETAIL = material("subtle jacket details", (0.20, 0.22, 0.24), 0.5, 0.15)

def uv(name, loc, scale, mat, segments=16, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj

def box(name, loc, scale, mat, bevel=0.12):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("soft rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 5
        obj.modifiers.new("weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def link(name, a, b, radius, mat):
    direction = Vector(b) - Vector(a)
    mid = (Vector(a) + Vector(b)) / 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=direction.length, location=mid)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj

# Feet and relaxed, slightly separated legs.
for side, x in (("left", -0.20), ("right", 0.20)):
    box(f"{side} sneaker sole", (x, -0.03, 0.12), (0.34, 0.64, 0.15), SOLE, 0.07)
    box(f"{side} sneaker", (x, -0.02, 0.23), (0.32, 0.60, 0.22), SHOES, 0.09)
    for lace in range(3):
        box(f"{side} lace {lace+1}", (x, -0.30 + lace * 0.12, 0.34), (0.21, 0.025, 0.018), SOLE, 0.008)
    uv(f"{side} upper trouser", (x, 0, 1.15), (0.20, 0.24, 0.48), PANTS)
    uv(f"{side} lower trouser", (x, 0, 0.43), (0.20, 0.24, 0.48), PANTS)

# Hoodie and jacket torso.
uv("hoodie body", (0, 0, 2.13), (0.53, 0.31, 0.70), HOODIE)
box("puffy bomber jacket body", (0, -0.01, 2.17), (1.08, 0.59, 1.28), JACKET, 0.22)
box("jacket zip", (0, -0.344, 2.15), (0.035, 0.025, 1.05), material("zipper", (0.35, 0.36, 0.37)), 0.01)
box("zip pull", (0, -0.38, 1.69), (0.07, 0.035, 0.13), DETAIL, 0.02)
for side in (-1, 1):
    box("jacket pocket", (side * 0.34, -0.29, 1.91), (0.28, 0.045, 0.31), JACKET, 0.07)
    box("jacket pocket welt", (side * 0.34, -0.32, 2.08), (0.25, 0.025, 0.035), DETAIL, 0.01)
    box("ribbed waist band", (side * 0.18, -0.25, 1.53), (0.32, 0.08, 0.10), DETAIL, 0.025)
    box("ribbed sleeve cuff", (side * 0.72, -0.01, 2.00), (0.25, 0.25, 0.15), DETAIL, 0.045)
uv("hood", (0, 0.20, 2.70), (0.38, 0.25, 0.34), HOODIE)
for side in (-1, 1):
    link("hood drawstring", (side * 0.10, -0.36, 2.57), (side * 0.10, -0.37, 2.25), 0.018, DETAIL)
    uv("hood drawstring tip", (side * 0.10, -0.37, 2.23), (0.025, 0.025, 0.04), DETAIL, 12, 8)
    link("sweatpant drawstring", (side * 0.055, -0.245, 1.60), (side * 0.055, -0.25, 1.42), 0.012, SOLE)

# A simple low stool is only visible in the Sitting state (controlled in QML).
STOOL = material("stool wood", (0.28, 0.18, 0.12), 0.72, 0.0)
box("seat cushion", (0, 0, 1.47), (0.92, 0.62, 0.14), STOOL, 0.08)
for index, (x, y) in enumerate(((-0.34, -0.20), (0.34, -0.20), (-0.34, 0.20), (0.34, 0.20)), start=1):
    box(f"seat leg {index}", (x, y, 0.78), (0.09, 0.09, 1.38), STOOL, 0.025)

# Character's left hand rests at the pants pocket; character's right arm waves
# on the viewer-left, matching the supplied reference pose.
link("lower upper sleeve", (0.48, 0, 2.48), (0.68, 0, 2.13), 0.19, JACKET)
link("lower forearm", (0.68, 0, 2.13), (0.54, -0.13, 1.77), 0.14, JACKET)
uv("hand resting at pocket", (0.47, -0.21, 1.66), (0.13, 0.10, 0.16), SKIN)
link("raised upper sleeve", (-0.48, 0, 2.48), (-0.70, 0, 2.86), 0.19, JACKET)
link("raised forearm", (-0.70, 0, 2.86), (-0.78, -0.01, 3.23), 0.14, SKIN)
uv("waving palm", (-0.78, -0.01, 3.34), (0.16, 0.10, 0.18), SKIN)
for i in range(4):
    x = -0.90 + i * 0.08
    link(f"wave finger {i+1}", (x, -0.01, 3.40), (x - 0.015, -0.01, 3.60 - (i in (0, 3)) * 0.05), 0.035, SKIN)

# Head, swept hair cap/locks, sunglasses, ears, and a simple friendly smile.
uv("neck", (0, 0, 2.86), (0.18, 0.18, 0.20), SKIN)
uv("face", (0, -0.015, 3.20), (0.39, 0.32, 0.46), SKIN, 24, 16)
uv("hair cap", (0, 0.02, 3.48), (0.43, 0.34, 0.30), HAIR, 20, 12)

def hair_wave(name, points, radius=0.065):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 16
    curve.bevel_depth = radius
    curve.bevel_resolution = 4
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for control, position in zip(spline.bezier_points, points):
        control.co = position
        control.handle_left_type = "AUTO"
        control.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(HAIR)
    return obj

# Center-parted, swept locks replace the round fringe blobs with a wave silhouette.
for side in (-1, 1):
    hair_wave("swept center-part lock", [
        (side * 0.015, -0.24, 3.72),
        (side * 0.17, -0.29, 3.70),
        (side * 0.31, -0.28, 3.58),
        (side * 0.43, -0.23, 3.48),
        (side * 0.40, -0.25, 3.37),
    ], 0.07)
    hair_wave("outer wavy hair lock", [
        (side * 0.32, 0.02, 3.55),
        (side * 0.46, 0.01, 3.48),
        (side * 0.49, 0.00, 3.34),
        (side * 0.42, -0.03, 3.25),
        (side * 0.48, -0.02, 3.16),
    ], 0.055)
for side in (-1, 1):
    uv("ear", (side * 0.39, -0.02, 3.19), (0.09, 0.10, 0.14), SKIN)
    box("sunglasses lens", (side * 0.15, -0.315, 3.30), (0.25, 0.055, 0.15), GLASSES, 0.035)
    uv("visible eye behind lens", (side * 0.15, -0.346, 3.30), (0.075, 0.025, 0.055), EYE)
    uv("eye glint", (side * 0.16, -0.369, 3.32), (0.012, 0.008, 0.012), SOLE, 12, 8)
    uv("eyebrow", (side * 0.15, -0.29, 3.46), (0.13, 0.035, 0.045), HAIR)
box("sunglasses bridge", (0, -0.35, 3.30), (0.09, 0.045, 0.045), GLASSES, 0.02)
uv("nose", (0, -0.34, 3.17), (0.075, 0.09, 0.11), SKIN)

# Small, unobtrusive eye-level and studio defaults are not exported as scene clutter.
bpy.ops.object.select_all(action="SELECT")
bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
bpy.ops.export_scene.gltf(filepath=str(OUTPUT), export_format="GLB", use_selection=True, export_apply=True)
print(f"Exported character model: {OUTPUT}")

# Produce a local review render (kept under gitignored data/).
preview_dir = ROOT / "data"
preview_dir.mkdir(exist_ok=True)
bpy.ops.object.camera_add(location=(5.5, -8.5, 4.6))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, 0, 1.85)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 70
bpy.context.scene.camera = camera
for name, loc, energy, size in (
    ("key", (4, -5, 7), 480, 5),
    ("fill", (-4, -3, 4), 180, 4),
    ("rim", (1, 4, 6), 320, 3),
):
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 1.8)) - light.location).to_track_quat("-Z", "Y").to_euler()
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
