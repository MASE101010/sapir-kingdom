"""Look-dev in Blender (Cycles): the hen and the snake on the snowy night. One still.
   python3 explainers/blender/lookdev.py -- out.png [samples] [percent]"""
import bpy, sys, math, random
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:]; OUT = args[0]; SAMPLES = int(args[1]) if len(args) > 1 else 64; PCT = int(args[2]) if len(args) > 2 else 100
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(7)

def M(name, color, rough=.6, sss=0, sheen=0, emit=0, metal=0, alpha=1):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = tuple(((x / 255) ** 2.2) for x in color) + (1,)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.25, .12, .08); b.inputs['Subsurface Scale'].default_value = .25
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .45
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    return m
def ball(loc, scale, mat, parent=None, rot=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=seg, ring_count=seg // 2, rotation=rot); o = bpy.context.object; o.scale = scale if isinstance(scale, tuple) else (scale,) * 3
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat); o.parent = parent; return o
def cone(loc, r, h, mat, parent=None, rot=(0, 0, 0), r2=0):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, location=loc, rotation=rot, vertices=40); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); o.parent = parent; return o
def empty(loc=(0, 0, 0), parent=None):
    bpy.ops.object.empty_add(location=loc); o = bpy.context.object; o.parent = parent; return o

# ---- materials
FEATHER = M('feather', (232, 150, 84), .75, sss=.25, sheen=.6); CREAM = M('cream', (252, 236, 208), .8, sss=.3, sheen=.6); RED = M('red', (226, 52, 52), .45, sss=.4)
BEAK = M('beak', (250, 170, 40), .4, sss=.2); WHITE = M('white', (255, 255, 255), .15); PUPIL = M('pupil', (38, 24, 18), .1); GLINT = M('glint', (255, 255, 255), .2, emit=3)
BLUSH = M('blush', (250, 150, 140), .9, sss=.5); SCARF = M('scarf', (52, 120, 220), .9, sheen=1); SNOW = M('snow', (240, 246, 255), .65, sss=.6)
SNAKE = M('snake', (120, 190, 170), .35, sss=.25); BELLY = M('belly', (238, 226, 170), .45, sss=.25); PINE = M('pine', (30, 92, 74), .8); BARK = M('bark', (92, 62, 44), .9)

# ---- the hen: big head, big eyes, small body. Faces -y (toward the camera), z up.
def hen(loc, rz=0):
    root = empty(loc); root.rotation_euler = (0, 0, rz)
    ball((0, 0, .55), (.5, .52, .5), FEATHER, root); ball((0, -.2, .47), (.36, .3, .36), CREAM, root)                       # body, chest
    for i in (-1, 0, 1): ball((i * .13, .5, .82 + (0 if i else .09)), (.1, .08, .3), FEATHER, root, rot=(.75, 0, i * .3))  # tail
    for s in (-1, 1):
        ball((s * .5, .02, .56), (.12, .3, .34), FEATHER, root, rot=(0, s * -.18, 0))                                       # wings
        bpy.ops.mesh.primitive_cylinder_add(radius=.035, depth=.22, location=(s * .17, -.02, .1)); o = bpy.context.object; o.data.materials.append(BEAK); o.parent = root; bpy.ops.object.shade_smooth()
        for k in (-1, 0, 1): ball((s * .17 + k * .07, -.1, .025), (.035, .1, .03), BEAK, root, rot=(0, 0, -k * .4), seg=16)
    h = empty((0, -.06, 1.22), root); h.rotation_euler = (.25, 0, .12)                                                         # head: looks down at the snake
    ball((0, 0, 0), (.46, .44, .43), FEATHER, h)
    for x, y, z, r in ((0, -.1, .43, .1), (0, .02, .48, .125), (0, .14, .43, .1)): ball((x, y, z), r, RED, h)                 # comb
    cone((0, -.47, -.07), .1, .2, BEAK, h, rot=(math.pi / 2, 0, 0)); ball((0, -.4, -.22), (.055, .05, .09), RED, h)         # beak, wattle
    for s in (-1, 1):
        ball((s * .19, -.36, .06), (.13, .09, .145), WHITE, h); ball((s * .185, -.435, .045), (.085, .04, .1), PUPIL, h)   # big eyes
        ball((s * .185 + .035, -.475, .09), .026, GLINT, h, seg=16); ball((s * .16, -.47, .0), .012, GLINT, h, seg=12)
        ball((s * .32, -.3, -.1), (.08, .05, .06), BLUSH, h)
        ball((s * .19, -.4, .225), (.075, .02, .016), M('brow', (110, 64, 30)), h, rot=(0, s * .35, 0), seg=16)             # worried brows
    bpy.ops.mesh.primitive_torus_add(major_radius=.3, minor_radius=.085, location=(0, -.03, .97)); o = bpy.context.object; o.data.materials.append(SCARF); o.parent = root; bpy.ops.object.shade_smooth()
    ball((.16, -.33, .84), (.07, .06, .17), SCARF, root, rot=(.2, .25, 0))
    return root

# ---- the cobra: coils on the ground, the neck rises in an S, a wide flat hood behind the head
COBRA = M('cobra', (150, 118, 62), .38, sss=.15); HOOD = M('hood', (128, 98, 50), .4, sss=.15); MARK = M('mark', (70, 50, 28), .45); TONGUE = M('tongue', (226, 60, 70), .4)
def cobra(base, face=0.0, rise=1.0, r=.085):
    bx, by = base; pts = []
    for i in range(34):                                   # two and a half coils, the tail thin at the outside
        u = i / 33; a = u * math.pi * 5 + 2.2; rad = .62 - u * .34; pts.append((bx + math.cos(a) * rad, by + math.sin(a) * rad * .9, .09 + u * .1, .3 + .7 * min(1, u * 5)))
    cx, cy = pts[-1][0], pts[-1][1]; fx, fy = math.cos(face), math.sin(face)
    for i in range(1, 15):                                # the neck: up, a lean back, then forward to the head
        v = i / 14; lean = math.sin(v * math.pi) * -.22 + v * .2; pts.append((cx + (bx - cx) * min(1, v * 1.6) + fx * lean, cy + (by - cy) * min(1, v * 1.6) + fy * lean, .19 + v * 1.05 * rise, 1 + .25 * math.sin(v * math.pi)))
    cu = bpy.data.curves.new('cobra', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 10; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 4
    for i, p in enumerate(pts): sp.points[i].co = (p[0], p[1], p[2], 1); sp.points[i].radius = p[3]
    o = bpy.data.objects.new('cobra', cu); S.collection.objects.link(o); o.data.materials.append(COBRA)
    hx, hy, hz = pts[-1][:3]; hd = empty((hx, hy, hz)); hd.rotation_euler = (0, 0, face)              # the head looks along +x of this empty
    ball((-.06, 0, -.3), (.07, .36, .42), HOOD, hd, rot=(0, .12, 0)); ball((-.005, 0, -.3), (.03, .25, .34), BELLY, hd, rot=(0, .12, 0))   # the hood, its pale front
    for sgn in (-1, 1): ball((-.13, sgn * .13, -.24), (.012, .075, .095), MARK, hd, rot=(0, .12, 0), seg=20)                               # the mark on the back of the hood
    for k in range(5): ball((.025, 0, -.52 + k * .1), (.012, .2 - abs(k - 2) * .03, .012), MARK, hd, seg=12)                               # belly bands
    ball((.1, 0, .03), (.24, .17, .13), COBRA, hd); ball((.13, 0, -.035), (.2, .14, .075), BELLY, hd)                                       # skull, jaw
    for sgn in (-1, 1):
        ball((.2, sgn * .115, .085), (.066, .05, .066), M('ceye', (255, 214, 80), .15), hd); ball((.228, sgn * .135, .085), (.03, .016, .05), PUPIL, hd, seg=16)
        ball((.238, sgn * .143, .105), .012, GLINT, hd, seg=10); ball((.31, sgn * .035, .045), .012, MARK, hd, seg=10)                       # glint, nostrils
        ball((.19, sgn * .12, .14), (.085, .05, .018), COBRA, hd, rot=(sgn * .25, .25, 0), seg=16)                                            # a heavy lid: he is weak
    for sgn in (-1, 1): ball((.43, sgn * .02, -.02), (.07, .008, .006), TONGUE, hd, rot=(0, 0, sgn * .25), seg=10)
    ball((.36, 0, -.02), (.05, .01, .007), TONGUE, hd, seg=10)
    return o

# ---- the set
bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object; g.data.materials.append(SNOW)
for x, y, r in ((-1.5, .9, .9), (1.6, 1.4, 1.2), (.2, 2.6, 1.5), (-2.8, 2.2, 1.4), (2.9, 3, 1.5)): ball((x, y, -r * .55), (r, r, r * .7), SNOW)
for x, y, s in ((-1.9, 3.2, 1.25), (1.9, 3.8, 1.5), (-.6, 6, 1.2), (.9, 7.5, 1.8), (-3.6, 7, 1.6), (3.6, 6.5, 1.3)):
    bpy.ops.mesh.primitive_cylinder_add(radius=.12 * s, depth=.5 * s, location=(x, y, .25 * s)); bpy.context.object.data.materials.append(BARK)
    for i in range(3): cone((x, y, (.85 + i * .55) * s), (.75 - i * .18) * s, .95 * s, PINE); cone((x, y, (1.2 + i * .55) * s), (.5 - i * .12) * s, .36 * s, SNOW)
FL = M('flake', (255, 255, 255), .5, emit=1.5)
for i in range(170): ball((random.uniform(-3, 3), random.uniform(-3.5, 6), random.uniform(.1, 5)), random.uniform(.012, .03), FL, seg=8)
ball((-9, 60, 26), 3.2, M('moon', (255, 246, 216), .5, emit=6))
H = hen((-.72, .2, 0), rz=.55)
cobra((.6, -.75), face=-2.35, rise=.85)

# ---- light: a cold moon key, a soft blue fill from the snow, a warm rim that says "there is warmth somewhere"
def area(loc, energy, size, color, target=(0, 0, .7)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = color
    l.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return l
area((-4, -3, 6), 420, 5, (.62, .75, 1)); area((4, -5, 2.5), 70, 6, (.5, .62, 1)); area((2.5, 4, 3.5), 520, 2.5, (1, .76, .5))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
grad = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); ramp = nt.nodes.new('ShaderNodeValToRGB')
mp.inputs['Rotation'].default_value = (0, -math.pi / 2, 0); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], grad.inputs['Vector']); nt.links.new(grad.outputs['Color'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
ramp.color_ramp.elements[0].position = .45; ramp.color_ramp.elements[0].color = (.09, .11, .32, 1); ramp.color_ramp.elements[1].position = .75; ramp.color_ramp.elements[1].color = (.012, .016, .07, 1); bg.inputs['Strength'].default_value = .35

# ---- camera: portrait, a long lens, shallow focus on the hen
bpy.ops.object.camera_add(location=(.7, -10.5, 2.9)); cam = bpy.context.object; S.camera = cam; cam.data.lens = 62; cam.data.sensor_fit = 'VERTICAL'
cam.rotation_euler = (Vector((-.05, -.3, .62)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.shift_y = -.2
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (Vector((-.4, -.3, 1)) - cam.location).length; cam.data.dof.aperture_fstop = 2.4
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('done', OUT)
