"""blender -b -P preview.py -- out.png a.glb b.glb ...   Lines models up and renders them."""
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]; out, fs = a[0], a[1:]
face = "face" in out
bpy.ops.wm.read_factory_settings(use_empty=True)
x = 0
for f in fs:
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if "lod1" in o.name or o.name.startswith("Ico"): o.hide_render = True
    bpy.context.view_layer.update()
    ms = [o for o in new if o.type == 'MESH' and not o.hide_render]
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    lo, hi = min(p.x for p in pts), max(p.x for p in pts)
    for o in new:
        if o.parent is None: o.location.x += x-lo
    x += hi-lo+(.15 if hi-lo < 3 else 1.2)
    top = max(p.z for p in pts); dep = max(p.y for p in pts)-min(p.y for p in pts)
sc = bpy.context.scene
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.55,.62,.75,1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
s = bpy.data.lights.new("s", 'SUN'); s.energy = 3; s.angle = .05; so = bpy.data.objects.new("s", s); so.rotation_euler = (.8, .2, .6); sc.collection.objects.link(so)
bpy.ops.mesh.primitive_plane_add(size=400, location=(0,0,-.005))
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
cam.lens = 50
c = Vector((x/2, 0, top*.5)); dist = max(x*1.45, top*2.4)+dep/2
if face: c = Vector((x/2, 0, top*.93)); dist = x*1.4
d = Vector((.45,-1,.18 if x < 8 else .3)).normalized(); co.location = c+d*dist
if face: co.location = c+Vector((.1,-1,.02))*dist
co.rotation_euler = (c-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); sc.cycles.device = 'GPU'
except Exception as e: print(e)
sc.render.resolution_x, sc.render.resolution_y = 1500, 800; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
