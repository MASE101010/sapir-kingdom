"""The rig's shapes without bpy.ops, which gets slower with every object: same shapes, shared meshes. Import it before anything takes shapes from rig."""
import bpy, bmesh, math
from mathutils import Matrix
import rig
MESH = {}
def mesh(key, mat, build, smooth=True):
    k = (key, mat.name)
    if k not in MESH:
        me = bpy.data.meshes.new(key[0]); bm = bmesh.new(); build(bm); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        MESH[k] = me
    return MESH[k]
def obj(me, loc, rot, scale, parent):
    o = bpy.data.objects.new(me.name, me); o.location = loc; o.rotation_euler = rot; o.scale = scale; return rig.add(o, parent)
def ball(loc, scale, mat, parent=None, rot=(0, 0, 0), seg=40):
    return obj(mesh(('ball', seg), mat, lambda b: bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=max(8, seg // 2), radius=1)), loc, rot, scale if isinstance(scale, tuple) else (scale,) * 3, parent)
def cone(loc, r, h, mat, parent=None, rot=(0, 0, 0), r2=0, scale=(1, 1, 1), v=40):
    return obj(mesh(('cone', round(r, 4), round(r2, 4), round(h, 4), v), mat, lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=v, radius1=r, radius2=r2, depth=h)), loc, rot, scale, parent)
def cyl(loc, r, h, mat, parent=None, rot=(0, 0, 0), v=32, scale=(1, 1, 1)): return cone(loc, r, h, mat, parent, rot, r, scale, v)
def box(loc, size, mat, parent=None, rot=(0, 0, 0), bevel=.03):
    o = obj(mesh(('box',), mat, lambda b: bmesh.ops.create_cube(b, size=1), False), loc, rot, size, parent)
    if bevel: md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3
    return o
def empty(loc=(0, 0, 0), parent=None): o = bpy.data.objects.new('e', None); o.location = loc; return rig.add(o, parent)
for f in (ball, cone, cyl, box, empty): setattr(rig, f.__name__, f)
