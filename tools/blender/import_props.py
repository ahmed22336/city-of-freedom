"""blender -b -P import_props.py -- <models_dir> <out_dir> <shard> <shards>"""
import bpy, sys, os, glob
A = sys.argv[sys.argv.index("--")+1:]; SRC, OUT, S, N = A[0], A[1], int(A[2]), int(A[3]); os.makedirs(OUT, exist_ok=True)
BUD = dict(island_tree_01=14000, island_tree_02=14000, jacaranda_tree=16000, tree_small_02=14000, shrub_01=2500, covered_car=5000, GothicBed_01=7000, outdoor_table_chair_set_01=6000, CoffeeCart_01=7000)
for d in sorted(os.listdir(SRC))[S::N]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.gltf(filepath=f"{SRC}/{d}/{d}.gltf")
    except Exception as e: print("FAIL", d, e); continue
    ms = [o for o in bpy.data.objects if o.type == 'MESH']; t = lambda: sum(len(p.vertices)-2 for o in ms for p in o.data.polygons)
    t0 = t(); b = BUD.get(d, 3500); names = [(o.name, round(o.dimensions.x,2), round(o.dimensions.y,2), round(o.dimensions.z,2), [round(v,2) for v in o.location]) for o in ms]
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.make_single_user(object=True, obdata=True)
    if t0 > b:
        for o in ms:
            m = o.modifiers.new("d", 'DECIMATE'); m.ratio = max(b/t0, .002); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d")
    for i in bpy.data.images:
        if i.size[0] > 512: i.scale(512, 512)
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{d}.glb", export_format='GLB', export_image_format='WEBP', export_image_quality=80, export_animations=False)
    print("PROP", d, t0, t(), names[:6], len(names), flush=True)
