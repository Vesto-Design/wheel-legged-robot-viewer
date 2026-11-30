import bpy, sys, math, os
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
src, outdir, a0, nfr, size = argv[0], argv[1], float(argv[2]), int(argv[3]), int(argv[4])
yaw0 = float(argv[5]) if len(argv) > 5 else 0.0
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
meshes = [o for o in sc.objects if o.type == 'MESH']
# bounding box in world space
dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
ctr = (mn + mx) / 2
dim = mx - mn
piv = bpy.data.objects.new("piv", None); sc.collection.objects.link(piv)
piv.location = (ctr.x, ctr.y, mn.z)
for o in sc.objects:
    if o.parent is None and o is not piv:
        o.parent = piv
        o.matrix_parent_inverse = piv.matrix_world.inverted()
piv.location = (0, 0, 0)
s = 1.0 / max(dim.x, dim.y, dim.z)
piv.scale = (s, s, s)
h = dim.z * s
# camera
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.data.lens = 60
dist = 3.4
el = math.radians(14)
cam.location = (0, -dist * math.cos(el), h / 2 + dist * math.sin(el))
d = Vector((0, 0, h / 2)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam
def light(name, typ, loc, energy, col, size_=1.0):
    L = bpy.data.lights.new(name, typ); L.energy = energy; L.color = col
    if typ == 'AREA': L.size = size_
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc
    dd = Vector((0, 0, h / 2)) - Vector(loc); o.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
light("key", 'AREA', (-1.6, -2.0, 2.2), 260, (1, 1, 1), 2.0)
light("fill", 'AREA', (2.0, -1.6, 1.0), 90, (0.85, 0.88, 1), 2.0)
light("rim", 'AREA', (0.6, 2.2, 1.8), 320, (0.36, 0.30, 1.0), 1.5)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.35, 0.35, 0.4, 1); bg.inputs[1].default_value = 0.9
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        sc.render.engine = eng; break
    except Exception:
        pass
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = size
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
try:
    sc.view_settings.view_transform = 'Standard'
except Exception:
    pass
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
for i in range(nfr):
    t = i / (nfr - 1)
    t = 0.5 - 0.5 * math.cos(math.pi * t)  # ease in and out
    piv.rotation_euler = (0, 0, math.radians(yaw0 + a0 + 180.0 * t))
    sc.render.filepath = os.path.join(outdir, "f%03d.png" % i)
    bpy.ops.render.render(write_still=True)
print("DONE", dim)
