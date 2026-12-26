"""blender -b --disable-autoexec -P look.py -- <model.blend> <out.png>   Lists and pictures a downloaded model before import."""
import bpy, sys, math
from mathutils import Vector
A = sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); sc = bpy.context.scene
obs = [o for o in sc.objects if o.type in ('MESH','CURVE') and not o.hide_render]; dg = bpy.context.evaluated_depsgraph_get(); T = 0; lo = Vector((1e9,)*3); hi = -lo; rows = []
for o in obs:
    e = o.evaluated_get(dg)
    try: me = e.to_mesh()
    except RuntimeError: continue
    if not me or not me.vertices: continue
    t = sum(len(p.vertices)-2 for p in me.polygons); T += t; vs = [o.matrix_world @ Vector(c) for c in o.bound_box]; a = Vector([min(v[i] for v in vs) for i in range(3)]); b = Vector([max(v[i] for v in vs) for i in range(3)])
    lo = Vector([min(lo[i], a[i]) for i in range(3)]); hi = Vector([max(hi[i], b[i]) for i in range(3)]); rows.append((t, o.name, [round(x,2) for x in a], [round(x,2) for x in b], [m.material.name if m.material else None for m in o.material_slots][:6]))
print("@@", A[0].split("/")[-2], "tris", T, "box", [round(x,2) for x in lo], [round(x,2) for x in hi], "n", len(rows))
for r in sorted(rows, reverse=True)[:14]: print("@@  ", *r)
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); d = (hi-lo).length; m = (lo+hi)/2; v = Vector((1,-1.2,.6)).normalized(); co.location = m+v*d*1.5; co.rotation_euler = (-v).to_track_quat('-Z','Y').to_euler(); c.type = 'ORTHO'; c.ortho_scale = d*.85; c.clip_end = d*5; sc.camera = co
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'; sc.render.resolution_x = 480; sc.render.resolution_y = 360; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = A[1]; bpy.ops.render.render(write_still=True)
