"""Builds and renders the dugout plate for the All Nine landing page.

Run headless (after python3 make_sign.py, which draws the headline masks):
  /Applications/Blender.app/Contents/MacOS/Blender -b -P build_dugout.py -- [--scale 0.25] [--samples 64] [--only wide|tall]

Writes dugout-wide.jpg (3:2) and dugout-tall.jpg (2:3) plus regions.json (where the painted headline and the
lamp sit in each plate, as fractions of the plate) into OUT.
"""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    return type(default)(argv[argv.index(name) + 1]) if name in argv else default
FONT = arg("--font", "marker")       # which make_sign.py mask is painted on the wall
SCALE = arg("--scale", 1.0)
SAMPLES = arg("--samples", 256)
ONLY = arg("--only", "")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = arg("--out", os.path.join(HERE, "out"))
os.makedirs(OUT, exist_ok=True)
random.seed(9)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection

NAVY = (0.012, 0.04, 0.2, 1)          # #122555
# Where the headline is painted on the block wall (the page sets it as live text): centre x, bottom z,
# top z, and the width, which is narrower in the tall plate because a phone only shows its middle.
SIGN = {"cx": 0.0, "z0": 0.95, "z1": 2.2, "w": {"wide": 4.7, "tall": 2.55}}
LAMP = {"x": 0.0, "y": -1.0, "z": 2.5, "len": 2.4}


# ---------- helpers ----------
def mat(name, color=(0.8, 0.8, 0.8, 1), rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m, b


def box(name, lo, hi, material, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    lo, hi = Vector(lo), Vector(hi)
    for v in bm.verts:
        v.co = Vector(((v.co.x + .5) * (hi.x - lo.x) + lo.x,
                       (v.co.y + .5) * (hi.y - lo.y) + lo.y,
                       (v.co.z + .5) * (hi.z - lo.z) + lo.z))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def lathe(name, profile, material, loc, rot=(0, 0, 0), segs=32):
    """profile: list of (radius, height). Spun around Z."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for r, h in profile:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs),
                                    r * math.sin(2 * math.pi * i / segs), h)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            bm.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    bm.faces.new(reversed(rings[0])); bm.faces.new(rings[-1])
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.rotation_euler = loc, rot
    col.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def pipe(name, a, b, radius, material):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = radius, 3
    sp = cu.splines.new("POLY")
    sp.points.add(1)
    sp.points[0].co, sp.points[1].co = (*a, 1), (*b, 1)
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    ob.data.materials.append(material)
    return ob


# ---------- materials ----------
def wall_material():
    m, b = mat("PaintedBlock", rough=0.55)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(sep.outputs["X"], comb.inputs["X"]); L.new(sep.outputs["Z"], comb.inputs["Y"])
    brick = N.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.006
    brick.inputs["Mortar Smooth"].default_value = 0.6
    brick.inputs["Brick Width"].default_value = 0.4
    brick.inputs["Row Height"].default_value = 0.2
    L.new(comb.outputs[0], brick.inputs["Vector"])
    # paint: off-white above, navy wainscot below, with grime
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.3
    noise.inputs["Detail"].default_value = 8
    L.new(geo.outputs["Position"], noise.inputs["Vector"])
    band = N.new("ShaderNodeMath"); band.operation = "LESS_THAN"; band.inputs[1].default_value = 0.72
    L.new(sep.outputs["Z"], band.inputs[0])
    paint = N.new("ShaderNodeMix"); paint.data_type = "RGBA"
    paint.inputs[6].default_value = (0.62, 0.61, 0.57, 1)
    paint.inputs[7].default_value = NAVY
    L.new(band.outputs[0], paint.inputs[0])
    grime = N.new("ShaderNodeMix"); grime.data_type = "RGBA"; grime.blend_type = "MULTIPLY"
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[0].color = (0.55, 0.52, 0.47, 1)
    ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(noise.outputs["Fac"], ramp.inputs[0])
    grime.inputs[0].default_value = 1.0
    # the headline, painted on the blocks: a mask from make_sign.py laid over the SIGN rectangle.
    # The paint is thin in the mortar joints and chipped where the block is rough, like the real thing.
    su = N.new("ShaderNodeMath"); su.operation = "MULTIPLY_ADD"; su.name = "SignU"
    sv = N.new("ShaderNodeMath"); sv.operation = "MULTIPLY_ADD"; sv.name = "SignV"
    L.new(sep.outputs["X"], su.inputs[0]); L.new(sep.outputs["Z"], sv.inputs[0])
    suv = N.new("ShaderNodeCombineXYZ"); L.new(su.outputs[0], suv.inputs["X"]); L.new(sv.outputs[0], suv.inputs["Y"])
    sign = N.new("ShaderNodeTexImage"); sign.name = "Sign"; sign.extension = "CLIP"
    L.new(suv.outputs[0], sign.inputs["Vector"])
    chips = N.new("ShaderNodeTexNoise"); chips.inputs["Scale"].default_value = 55; chips.inputs["Detail"].default_value = 6
    L.new(geo.outputs["Position"], chips.inputs["Vector"])
    chipr = N.new("ShaderNodeValToRGB")
    chipr.color_ramp.elements[0].position = 0.30; chipr.color_ramp.elements[0].color = (0.25, 0.25, 0.25, 1)
    chipr.color_ramp.elements[1].position = 0.42; chipr.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(chips.outputs["Fac"], chipr.inputs[0])
    joint = N.new("ShaderNodeMath"); joint.operation = "MULTIPLY_ADD"       # 1 on the block face, 0.45 in a joint
    L.new(brick.outputs["Fac"], joint.inputs[0]); joint.inputs[1].default_value = -0.55; joint.inputs[2].default_value = 1.0
    cover = N.new("ShaderNodeMath"); cover.operation = "MULTIPLY"
    L.new(sign.outputs["Color"], cover.inputs[0]); L.new(chipr.outputs[0], cover.inputs[1])
    cover2 = N.new("ShaderNodeMath"); cover2.operation = "MULTIPLY"
    L.new(cover.outputs[0], cover2.inputs[0]); L.new(joint.outputs[0], cover2.inputs[1])
    cover3 = N.new("ShaderNodeMath"); cover3.operation = "MULTIPLY"; cover3.inputs[1].default_value = 0.93
    L.new(cover2.outputs[0], cover3.inputs[0])
    lettered = N.new("ShaderNodeMix"); lettered.data_type = "RGBA"
    lettered.inputs[7].default_value = (0.010, 0.030, 0.15, 1)
    L.new(cover3.outputs[0], lettered.inputs[0]); L.new(paint.outputs[2], lettered.inputs[6])
    L.new(lettered.outputs[2], grime.inputs[6]); L.new(ramp.outputs[0], grime.inputs[7])
    L.new(grime.outputs[2], b.inputs["Base Color"])
    # bump: mortar grooves + block pores
    pores = N.new("ShaderNodeTexNoise"); pores.inputs["Scale"].default_value = 180
    L.new(geo.outputs["Position"], pores.inputs["Vector"])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(brick.outputs["Fac"], inv.inputs[1])
    addh = N.new("ShaderNodeMath"); addh.operation = "MULTIPLY_ADD"
    L.new(pores.outputs["Fac"], addh.inputs[0]); addh.inputs[1].default_value = 0.12
    L.new(inv.outputs[0], addh.inputs[2])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.012
    L.new(addh.outputs[0], bump.inputs["Height"])
    L.new(bump.outputs[0], b.inputs["Normal"])
    return m


def noisy(name, c1, c2, scale, rough, bump=0.3, bscale=60):
    m, b = mat(name, rough=rough)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    geo = N.new("ShaderNodeNewGeometry")
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 10
    L.new(geo.outputs["Position"], n.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = c1
    ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = c2
    L.new(n.outputs["Fac"], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs["Base Color"])
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = bscale; n2.inputs["Detail"].default_value = 6
    L.new(geo.outputs["Position"], n2.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.01
    L.new(n2.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m


def wood_material():
    m, b = mat("BenchWood", rough=0.5)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    geo = N.new("ShaderNodeNewGeometry")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.6, 14, 14)
    L.new(geo.outputs["Position"], mp.inputs["Vector"])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3; n.inputs["Detail"].default_value = 8
    L.new(mp.outputs[0], n.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[0].color = (0.11, 0.055, 0.025, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.30, 0.17, 0.08, 1)
    L.new(n.outputs["Fac"], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.004
    L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m


M_WALL = wall_material()
M_FLOOR = noisy("Concrete", (0.10, 0.10, 0.095, 1), (0.22, 0.215, 0.20, 1), 2.0, 0.75)
M_DIRT = noisy("Infield", (0.12, 0.055, 0.03, 1), (0.22, 0.11, 0.06, 1), 5.0, 0.95, bump=0.8, bscale=25)
M_WOOD = wood_material()
M_DARK, _ = mat("DarkSteel", (0.012, 0.014, 0.016, 1), 0.45, 0.6)
M_GALV, _ = mat("Galvanised", (0.35, 0.36, 0.37, 1), 0.4, 0.9)
M_ROOF, _ = mat("Roof", (0.02, 0.022, 0.025, 1), 0.8)
M_ASH, _ = mat("Ash", (0.55, 0.38, 0.20, 1), 0.35)
M_BLACKBAT, _ = mat("BlackBat", (0.01, 0.01, 0.012, 1), 0.25)
M_NAVYBAT, _ = mat("NavyBat", NAVY, 0.25)
M_HOUSING, _ = mat("LampHousing", (0.3, 0.3, 0.3, 1), 0.5, 0.5)
M_TUBE, tb = mat("Tube")
tb.inputs["Emission Color"].default_value = (0.86, 0.95, 1.0, 1)
tb.inputs["Emission Strength"].default_value = 14.0

# ---------- architecture ----------
box("Wall", (-9, 0, 0), (9, 0.2, 2.75), M_WALL)
box("Floor", (-9, -2.6, -0.2), (9, 0, 0), M_FLOOR)
box("Field", (-14, -16, -0.2), (14, -2.6, -0.005), M_DIRT)
box("Ceiling", (-9, -2.8, 2.75), (9, 0.2, 2.9), M_ROOF)
box("Fascia", (-9, -2.9, 2.5), (9, -2.7, 3.5), M_ROOF)
box("PostR", (2.95, -2.82, 0), (3.11, -2.66, 2.5), M_DARK)

# fluorescent fixture
l = LAMP
box("LampHousing", (l["x"] - l["len"] / 2 - 0.05, l["y"] - 0.12, l["z"] + 0.03),
    (l["x"] + l["len"] / 2 + 0.05, l["y"] + 0.12, l["z"] + 0.10), M_HOUSING)
box("LampTube", (l["x"] - l["len"] / 2, l["y"] - 0.07, l["z"]),
    (l["x"] + l["len"] / 2, l["y"] + 0.07, l["z"] + 0.03), M_TUBE)
for sx in (-0.8, 0.8):
    pipe("LampRod", (l["x"] + sx, l["y"], l["z"] + 0.1), (l["x"] + sx, l["y"], 2.75), 0.006, M_DARK)
ld = bpy.data.lights.new("LampLight", "AREA")
ld.shape, ld.size, ld.size_y = "RECTANGLE", l["len"], 0.14
ld.energy, ld.color = 125, (0.86, 0.95, 1.0)
lo = bpy.data.objects.new("LampLight", ld)
lo.location = (l["x"], l["y"], l["z"] - 0.02)
col.objects.link(lo)

# far field light: rakes fence and post shadows across the wall, like a light tower in left field
sd = bpy.data.lights.new("FieldLight", "SPOT")
sd.energy, sd.color, sd.spot_size, sd.shadow_soft_size = 3800, (1.0, 0.82, 0.62), math.radians(30), 0.03
so = bpy.data.objects.new("FieldLight", sd)
so.location = (-13, -15, 3.4)
col.objects.link(so)
so.rotation_euler = (Vector((1.5, 0, 1.2)) - so.location).to_track_quat("-Z", "Y").to_euler()

# ---------- bench ----------
BX0, BX1 = -0.7, 2.5
for i, y in enumerate((-0.62, -0.5, -0.38)):
    box(f"Seat{i}", (BX0, y, 0.43), (BX1, y + 0.105, 0.47), M_WOOD, 0.004)
for i, x in enumerate((BX0 + 0.25, (BX0 + BX1) / 2, BX1 - 0.25)):
    box(f"LegF{i}", (x, -0.6, 0), (x + 0.04, -0.56, 0.43), M_DARK)
    box(f"LegB{i}", (x, -0.33, 0), (x + 0.04, -0.29, 0.43), M_DARK)
    box(f"LegT{i}", (x, -0.6, 0.39), (x + 0.04, -0.29, 0.43), M_DARK)

# ---------- props ----------
# The baseball is the one from the Paint app: the detailed two-seam ball saved by
# abs-command-tracker/scripts/logo_ball.py (an empty "Ball" with the leather and the thread, radius 1).
PAINT_BALL = os.path.expanduser("~/projects/abs-command-tracker/design/logo/ball/twoseam.blend")
with bpy.data.libraries.load(PAINT_BALL) as (src, dst):
    dst.objects = [n for n in src.objects if n in ("Ball", "Leather", "Thread")]
BALL_PARTS = {o.name.split(".")[0]: o for o in dst.objects}
BALL_R = 0.0365

def ball(loc, rot):
    root = bpy.data.objects.new("Ball", None)
    root.location, root.scale, root.rotation_euler = loc, (BALL_R,) * 3, rot
    col.objects.link(root)
    for part in ("Leather", "Thread"):
        ob = bpy.data.objects.new(part, BALL_PARTS[part].data)      # shares the mesh, so three balls cost one
        for m in BALL_PARTS[part].modifiers:
            nm = ob.modifiers.new(m.name, m.type)
            for prop in m.bl_rna.properties:
                if not prop.is_readonly and prop.identifier not in ("name", "type"):
                    try: setattr(nm, prop.identifier, getattr(m, prop.identifier))
                    except Exception: pass
        ob.parent = root
        col.objects.link(ob)

for (x, y), rot in (((0.35, -0.5), (0.4, 0.2, 1.1)), ((0.47, -0.43), (-1.0, 0.7, 2.6)), ((1.3, -0.55), (2.1, -0.4, 0.3))):
    ball((x, y, 0.47 + BALL_R), rot)

# bats leaning on the wall
BAT = [(0.024, 0.0), (0.025, 0.012), (0.012, 0.03), (0.0125, 0.28), (0.016, 0.42), (0.027, 0.58),
       (0.0325, 0.70), (0.0325, 0.82), (0.028, 0.855), (0.012, 0.865)]
for i, (x, m) in enumerate(((-2.3, M_ASH), (-2.14, M_BLACKBAT), (-2.0, M_ASH), (-1.83, M_NAVYBAT), (-1.68, M_ASH))):
    lean = math.radians(13 + random.uniform(-3, 3))
    # barrel down, knob against the wall
    lathe(f"Bat{i}", [(r, 0.865 - h) for r, h in reversed(BAT)], m,
          (x, -0.035 - math.sin(lean) * 0.865, 0.0), (-lean, 0, random.uniform(-0.05, 0.05)))

# ---------- chain link (mid-ground, left) ----------
def chain_link(x0, x1, z0, z1, y, pitch=0.075):
    cu = bpy.data.curves.new("ChainLink", "CURVE")
    cu.dimensions = "3D"; cu.bevel_depth = 0.0019; cu.bevel_resolution = 1
    w, h = x1 - x0, z1 - z0
    k = -h
    while k < w:
        for sgn in (1, -1):
            # line: x = k + t, z = t (sgn 1)  or  x = k + h - t ... clipped to the panel
            pts = []
            for t in (0.0, h):
                x = k + (t if sgn == 1 else h - t)
                pts.append((x, t))
            (xa, za), (xb, zb) = pts
            # clip in x
            if xa == xb: continue
            def at(xc):
                f = (xc - xa) / (xb - xa)
                return (xc, za + f * (zb - za))
            if min(xa, xb) > w or max(xa, xb) < 0: continue
            if xa < 0: xa, za = at(0)
            if xb < 0: xb, zb = at(0)
            if xa > w: xa, za = at(w)
            if xb > w: xb, zb = at(w)
            sp = cu.splines.new("POLY"); sp.points.add(1)
            off = 0.004 * sgn
            sp.points[0].co = (x0 + xa, y + off, z0 + za, 1)
            sp.points[1].co = (x0 + xb, y + off, z0 + zb, 1)
        k += pitch
    ob = bpy.data.objects.new("ChainLink", cu); col.objects.link(ob)
    ob.data.materials.append(M_GALV)

FX0, FX1, FY = -9.0, -1.75, -2.74
chain_link(FX0, FX1, 0.06, 2.2, FY)
pipe("FenceTop", (FX0, FY, 2.2), (FX1, FY, 2.2), 0.022, M_DARK)
pipe("FenceBot", (FX0, FY, 0.06), (FX1, FY, 0.06), 0.022, M_DARK)
for x in (FX1, FX1 - 2.4, FX1 - 4.8):
    pipe("FencePost", (x, FY, 0), (x, FY, 2.5), 0.03, M_DARK)

# ---------- air ----------
vol = box("Air", (-9, -2.7, 0), (9, 0, 2.75), M_ROOF)
vm = bpy.data.materials.new("Haze"); vm.use_nodes = True
vm.node_tree.nodes.clear()
vo = vm.node_tree.nodes.new("ShaderNodeOutputMaterial")
vs = vm.node_tree.nodes.new("ShaderNodeVolumeScatter")
vs.inputs["Density"].default_value = 0.006
vm.node_tree.links.new(vs.outputs[0], vo.inputs["Volume"])
vol.data.materials.clear(); vol.data.materials.append(vm)

world = bpy.data.worlds.new("Night"); scene.world = world; world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.02, 0.035, 0.07, 1)
bg.inputs["Strength"].default_value = 0.05

# ---------- cameras ----------
def camera(name, lens, loc, shift_y=0.0):
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.sensor_width, cd.sensor_fit = lens, 36, "HORIZONTAL"
    cd.shift_y = shift_y
    cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, -loc[1], 1.8
    ob = bpy.data.objects.new(name, cd)
    ob.location, ob.rotation_euler = loc, (math.radians(90), 0, 0)
    col.objects.link(ob)
    return ob

CAMS = {
    "wide": (camera("CamWide", 50, (0.15, -9.5, 1.5), shift_y=-0.093), 3072, 2048),
    "tall": (camera("CamTall", 86, (0.0, -9.5, 1.5), shift_y=-0.30), 1728, 2592),
}

# near foreground, far out of focus: the backstop post and rail the photographer is shooting past
for name, (cam, _, _) in CAMS.items():
    cx, cy, cz = cam.location
    half = 9.5 * 18 / cam.data.lens      # half the wall width in view
    for side in (-1, 1):
        d = 0.75
        x = cx + side * half * (d / 9.5) * (0.93 if side > 0 else 1.03)
        p = pipe(f"Near{name}{side}", (x, cy + d, cz - 2), (x, cy + d, cz + 2), (0.035 if side > 0 else 0.02) * (0.55 if name == "tall" else 1), M_DARK)
        p.hide_render = True
        p["cam"] = name

# ---------- render ----------
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices: dev.use = True
    scene.cycles.device = "GPU"
except Exception as e:
    print("GPU unavailable:", e)
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.volume_bounces = 1
scene.cycles.max_bounces = 6
scene.view_settings.view_transform = "AgX"
try: scene.view_settings.look = "AgX - Medium High Contrast"
except TypeError: pass
scene.view_settings.exposure = 0.0
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90

regions = {}
for name, (cam, w, h) in CAMS.items():
    if ONLY and name != ONLY: continue
    scene.camera = cam
    bpy.context.view_layer.update()
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = int(SCALE * 100)
    for ob in col.objects:
        if "cam" in ob: ob.hide_render = ob["cam"] != name
    def uv(p):
        v = world_to_camera_view(scene, cam, Vector(p))
        return [round(v.x, 5), round(1 - v.y, 5)]
    regions[name] = {
        "aspect": [w, h],
        "sign": uv((SIGN["cx"] - SIGN["w"][name] / 2, 0, SIGN["z1"]))
                + uv((SIGN["cx"] + SIGN["w"][name] / 2, 0, SIGN["z0"])),      # left, top, right, bottom
        "lamp": uv((l["x"] - l["len"] / 2, l["y"], l["z"] + 0.1)) + uv((l["x"] + l["len"] / 2, l["y"], l["z"])),
    }
    # lay this plate's paint mask over its SIGN rectangle
    wn = M_WALL.node_tree.nodes
    sw, sh = SIGN["w"][name], SIGN["z1"] - SIGN["z0"]
    wn["SignU"].inputs[1].default_value, wn["SignU"].inputs[2].default_value = 1 / sw, -(SIGN["cx"] - sw / 2) / sw
    wn["SignV"].inputs[1].default_value, wn["SignV"].inputs[2].default_value = 1 / sh, -SIGN["z0"] / sh
    wn["Sign"].image = bpy.data.images.load(os.path.join(HERE, "sign", f"{FONT}-{name}.png"))
    wn["Sign"].image.colorspace_settings.name = "Non-Color"
    scene.render.filepath = os.path.join(OUT, f"dugout-{name}.jpg")
    bpy.ops.render.render(write_still=True)

if not ONLY:
    json.dump(regions, open(os.path.join(OUT, "regions.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "dugout.blend"))
print("REGIONS", json.dumps(regions))
