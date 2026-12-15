"""
Builds the Titan (a dark gunmetal warship with a split bow and glowing engine pods) in Blender and renders its sprite sheet for Galaxy Raider.

  Preview (a few angles):  blender -b -P tools/make_titan.py -- preview OUT_DIR
  Full sheet:              blender -b -P tools/make_titan.py -- sheet OUT_DIR

The sheet is 12 x 12 frames: 3 bank angles x 48 headings, frame 0 pointing right,
headings going clockwise on screen, same layout as the game's other ships.
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["preview", "."]
MODE, OUT = args[0], os.path.abspath(args[1])
os.makedirs(OUT, exist_ok=True)

FRAME_PX = 224
HEADINGS = 48
BANKS = (-0.5, 0.0, 0.5)
VIEW_TILT = math.radians(32)          # same side-on tilt as the game's other ships

# ------------------------------------------------------------------ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
except Exception:
    pass
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = FRAME_PX
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"

world = bpy.data.worlds.new("space")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.04, 0.09, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6


def material(name, color, metal=0.3, rough=0.45, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color + (1,)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = emit + (1,)
        b.inputs["Emission Strength"].default_value = strength
    return m


HULL = material("armor", (0.30, 0.32, 0.36), 0.65, 0.42)
PLATE = material("plate", (0.40, 0.42, 0.46), 0.55, 0.48)
DARK = material("trim", (0.10, 0.11, 0.13), 0.7, 0.4)
GUN = material("gunmetal", (0.22, 0.24, 0.27), 0.8, 0.32)
GLOW = material("engine", (0.1, 0.9, 1.0), 0.0, 0.3, emit=(0.1, 0.95, 1.0), strength=16)
LIGHTS = material("strips", (0.1, 0.9, 1.0), 0.0, 0.3, emit=(0.15, 0.95, 1.0), strength=8)

ship = bpy.data.objects.new("Titan", None)
scene.collection.objects.link(ship)


def add(obj, mat):
    obj.data.materials.append(mat)
    obj.parent = ship
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def box(name, center, size, mat, bevel=0.03, taper=None, rot=(0, 0, 0)):
    """A bevelled block. taper=(front_scale_y, front_scale_z) narrows its +X end."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
        if taper and v.co.x > 0:
            v.co.y *= taper[0]
            v.co.z *= taper[1]
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = center
    ob.rotation_euler = [math.radians(a) for a in rot]
    scene.collection.objects.link(ob)
    return add(ob, mat)


def cyl(name, center, radius, depth, mat, axis="Z", verts=16, r2=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=radius,
                          radius2=radius if r2 is None else r2, depth=depth)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = center
    if axis == "X":
        ob.rotation_euler = (0, math.radians(90), 0)
    elif axis == "-X":
        ob.rotation_euler = (0, math.radians(-90), 0)
    elif axis == "Y":
        ob.rotation_euler = (math.radians(90), 0, 0)
    scene.collection.objects.link(ob)
    return add(ob, mat)


def ball(name, center, radius, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=10, radius=radius)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = center
    scene.collection.objects.link(ob)
    ob = add(ob, mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


# ------------------------------------------------------------------ the ship
# A heavy gunmetal warship pointing +X: armored body, a split two-prong bow,
# swept wings with glowing engine pods, cyan light strips.

# armored main body (stepped, faceted)
box("body_low", (-0.35, 0, -0.04), (1.55, 0.92, 0.26), HULL, 0.06, taper=(0.62, 0.85))
box("body_mid", (-0.40, 0, 0.17), (1.30, 0.74, 0.22), PLATE, 0.05, taper=(0.6, 0.8))
box("body_top", (-0.50, 0, 0.33), (0.85, 0.46, 0.14), HULL, 0.04, taper=(0.7, 0.8))
box("spine", (-0.30, 0, 0.42), (1.00, 0.10, 0.06), DARK, 0.015)
# armor plates down the flanks with light strips between them
def half_width(x):
    """How far the tapered lower body reaches sideways at a point along its length."""
    t = min(1.0, max(0.0, (x + 1.125) / 1.55))
    return 0.46 * (1 - 0.38 * t)


for side in (-1, 1):
    for i in range(4):
        x = 0.20 - i * 0.36
        box(f"flank_{side}_{i}", (x, side * (half_width(x) + 0.01), 0.06), (0.30, 0.06, 0.22),
            PLATE if i % 2 else HULL, 0.015)
    for i, x in enumerate((0.38, 0.02, -0.34)):
        box(f"strip_{side}_{i}", (x, side * (half_width(x) + 0.04), 0.08), (0.04, 0.02, 0.16), LIGHTS, 0)
    # deck windows
    for i in range(3):
        box(f"window_{side}_{i}", (-0.20 - i * 0.22, side * 0.30, 0.27), (0.14, 0.03, 0.04), LIGHTS, 0)

# neck and forward hull
box("neck", (0.62, 0, 0.02), (0.55, 0.34, 0.22), DARK, 0.03)
box("fore_hull", (1.02, 0, 0.06), (0.60, 0.50, 0.30), HULL, 0.05, taper=(0.8, 0.75))
box("fore_top", (1.00, 0, 0.22), (0.45, 0.34, 0.10), PLATE, 0.03, taper=(0.7, 0.7))
box("bridge_glass", (1.20, 0, 0.21), (0.05, 0.26, 0.05), LIGHTS, 0)

# the split bow: two armored prongs
for side in (-1, 1):
    box(f"prong_{side}", (1.62, side * 0.15, 0.02), (0.80, 0.17, 0.20), HULL, 0.03, taper=(0.35, 0.45))
    box(f"prong_plate_{side}", (1.55, side * 0.15, 0.12), (0.55, 0.11, 0.05), PLATE, 0.015, taper=(0.4, 1.0))
    cyl(f"prong_tip_{side}", (2.05, side * 0.15, 0.02), 0.035, 0.12, DARK, axis="X", verts=10, r2=0.015)
    # ball turrets on the sides of the fore hull, twin guns forward
    ball(f"ball_{side}", (0.92, side * 0.33, 0.04), 0.12, GUN)
    for dz in (-0.03, 0.03):
        cyl(f"ball_gun_{side}{dz}", (1.15, side * 0.36, 0.04 + dz), 0.014, 0.36, DARK, axis="X", verts=8)

# swept wings with engine pods at the tips: each wing runs from the body's flank to its pod
for side in (-1, 1):
    root = Vector((-0.30, side * 0.38, 0.0))
    pod = Vector((-1.12, side * 1.12, 0.0))
    mid = (root + pod) / 2
    span = (pod - root).length + 0.12
    ang = math.degrees(math.atan2(pod.y - root.y, pod.x - root.x))
    box(f"wing_{side}", (mid.x, mid.y, -0.02), (span, 0.34, 0.08), HULL, 0.025,
        taper=(0.75, 0.7), rot=(0, 0, ang))
    box(f"wing_plate_{side}", (mid.x, mid.y, 0.035), (span * 0.7, 0.18, 0.03), PLATE, 0.01, rot=(0, 0, ang))
    box(f"wing_strip_{side}", (mid.x, mid.y, 0.06), (span * 0.5, 0.025, 0.01), LIGHTS, 0, rot=(0, 0, ang))
    cyl(f"pod_{side}", pod, 0.11, 0.50, DARK, axis="X", verts=18)
    box(f"pod_armor_{side}", (pod.x + 0.02, pod.y, 0.08), (0.38, 0.15, 0.05), HULL, 0.015)
    cyl(f"pod_glow_{side}", (pod.x - 0.26, pod.y, 0.0), 0.09, 0.03, GLOW, axis="X", verts=18)
    box(f"pod_light_{side}", (pod.x + 0.21, pod.y, 0.0), (0.05, 0.16, 0.04), LIGHTS, 0)
    # tail fins standing on the rear deck, canted outward
    box(f"fin_{side}", (-0.90, side * 0.24, 0.40), (0.40, 0.05, 0.30), HULL, 0.015,
        taper=(1.0, 0.4), rot=(side * -20, 0, 0))
    box(f"fin_light_{side}", (-1.02, side * 0.28, 0.48), (0.06, 0.06, 0.04), LIGHTS, 0)

# main engines at the back
box("engine_block", (-1.20, 0, 0.06), (0.45, 0.60, 0.32), DARK, 0.04)
for j, y in enumerate((-0.16, 0.16)):
    cyl(f"nozzle_{j}", (-1.45, y, 0.06), 0.11, 0.14, GUN, axis="X", verts=20)
    cyl(f"glow_{j}", (-1.53, y, 0.06), 0.09, 0.03, GLOW, axis="X", verts=20)

# small deck turrets on top
for i, (x, y) in enumerate(((-0.25, -0.12), (-0.25, 0.12), (-0.62, 0.0))):
    box(f"deck_turret_{i}", (x, y, 0.47), (0.12, 0.09, 0.06), GUN, 0.012)
    cyl(f"deck_gun_{i}", (x + 0.11, y, 0.48), 0.01, 0.16, DARK, axis="X", verts=6)

# centre the model and size it
ship.scale = (0.95, 0.95, 0.95)

# ------------------------------------------------------------------ lights + camera
def sun(name, rot, energy, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "SUN")
    d.energy = energy
    d.color = color
    d.angle = math.radians(4)
    o = bpy.data.objects.new(name, d)
    o.rotation_euler = [math.radians(a) for a in rot]
    scene.collection.objects.link(o)


sun("key", (40, -20, -35), 5.5)                       # from the upper left
sun("fill", (60, 30, 150), 1.0, (0.6, 0.75, 1.0))     # cool blue fill
sun("rim", (-70, 0, 0), 2.4, (0.6, 0.9, 1.0))        # rim light from behind

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 3.9
cam = bpy.data.objects.new("cam", cam_data)
d = 20
cam.location = (0, -d * math.sin(VIEW_TILT), d * math.cos(VIEW_TILT))
cam.rotation_euler = (VIEW_TILT, 0, 0)
scene.collection.objects.link(cam)
scene.camera = cam


def pose(heading_index, bank):
    yaw = -heading_index * 2 * math.pi / HEADINGS      # clockwise on screen
    ship.rotation_mode = "XYZ"
    ship.rotation_euler = (bank, 0, yaw)


def render(path):
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


if MODE == "preview":
    for name, h, b in (("up", 36, 0.0), ("right", 0, 0.0), ("diag", 42, 0.0), ("bank", 36, 0.5)):
        pose(h, b)
        render(os.path.join(OUT, f"titan_{name}.png"))
    # a bigger hero shot to show the details
    scene.render.resolution_x, scene.render.resolution_y = 900, 600
    cam_data.ortho_scale = 4.6
    pose(43, 0.15)
    render(os.path.join(OUT, "titan_hero.png"))
else:
    frames_dir = os.path.join(OUT, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    for bi, b in enumerate(BANKS):
        for h in range(HEADINGS):
            pose(h, b)
            render(os.path.join(frames_dir, f"f_{bi * HEADINGS + h:03d}.png"))
    print("FRAMES DONE")
