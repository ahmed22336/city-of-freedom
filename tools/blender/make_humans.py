"""blender -b -P make_humans.py -- <atlas_dir> <out_dir> [ids] [garments_dir]   Builds the cast with MPFB and exports GLBs.
With a garments_dir: <out_dir>/<id>__<outfit>.glb for every outfit in outfits.py, geometry only (the game paints the texture)."""
import bpy, sys, os, math, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import CAST, SLOTS, SIZE
A = sys.argv[sys.argv.index("--")+1:]
ATL, OUT = A[0], A[1]; ONLY = set(A[2].split(",")) if len(A) > 2 else None; GAR = A[3] if len(A) > 3 else None
import glob, outfits
os.makedirs(OUT, exist_ok=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
D = LocationService.get_user_data()

def apply_mods(o, kinds):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        if m.type in kinds:
            try: bpy.ops.object.modifier_apply(modifier=m.name)
            except RuntimeError as e: print("skip", o.name, m.name, e); o.modifiers.remove(m)
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def decimate(o, target):
    t = tris(o)
    if t <= target: return
    m = o.modifiers.new("dec", 'DECIMATE'); m.ratio = target/t
    bpy.context.view_layer.objects.active = o
    while o.modifiers[0].name != m.name: bpy.ops.object.modifier_move_up(modifier=m.name)
    bpy.ops.object.modifier_apply(modifier=m.name)
def remap(o, slot, rect=None):
    x, y, w, h = rect or SLOTS[slot]; uv = o.data.uv_layers[0]
    while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    uv.name = "UVMap"
    for l in uv.data:
        u, v = l.uv
        u = min(max(u, 0.002), .998); v = min(max(v, 0.002), .998)
        l.uv = ((x+u*w)/SIZE, 1-(y+(1-v)*h)/SIZE)
def police_cap(head_top, rig):
    import bmesh
    bm = bmesh.new(); prof = [(.087,-.03),(.09,.022),(.118,.05),(.114,.064),(.055,.072),(0.001,.074)]
    N = 20; rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r*math.cos(2*math.pi*i/N), r*1.14*math.sin(2*math.pi*i/N), z)) for i in range(N)])
    for a, b in zip(rings, rings[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i+1)%N], b[(i+1)%N], b[i]))
    pk = []
    for r, dz in ((.088,-.026),(.142,-.052)):
        pk.append([bm.verts.new((r*math.sin(t), -r*1.12*math.cos(t) , dz-.006*math.cos(t))) for t in [(-1.05+2.1*k/8) for k in range(9)]])
    for i in range(8): bm.faces.new((pk[0][i], pk[0][i+1], pk[1][i+1], pk[1][i]))
    me = bpy.data.meshes.new("cap"); bm.to_mesh(me); bm.free()
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        band = p.index < N
        for li in p.loop_indices: uv.data[li].uv = (.5, .03 if band and uv.data[li].uv is not None and me.vertices[me.loops[li].vertex_index].co.z < 0 else .7)
        p.use_smooth = True
    o = bpy.data.objects.new("cap", me); bpy.context.collection.objects.link(o)
    o.location = head_top
    vg = o.vertex_groups.new(name="mixamorig:Head"); vg.add(range(len(me.vertices)), 1.0, 'REPLACE')
    return o

def textures(c, nt, bsdf):
    img = nt.nodes.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(f"{ATL}/{c['id']}.png")
    nt.links.new(img.outputs[0], bsdf.inputs["Base Color"]); nt.links.new(img.outputs[1], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = .72; bsdf.inputs["Metallic"].default_value = 0
    nm = nt.nodes.new("ShaderNodeTexImage"); nm.image = bpy.data.images.load(f"{ATL}/{c['id']}_n.png"); nm.image.colorspace_settings.name = "Non-Color"
    nn = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nm.outputs[0], nn.inputs["Color"]); nt.links.new(nn.outputs[0], bsdf.inputs["Normal"])

def build(c, oid=None, fit=None):
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=False)
    macro = TargetService.get_default_macro_info_dict()
    afr = 1.0 if "african" in c["skin"] else .15
    macro.update(gender=float(c["g"]), age=c["age"], muscle=c["muscle"], weight=c["weight"], height=c["height"], proportions=.7, cupsize=.45, firmness=.6,
                 race=dict(asian=0.0, caucasian=1-afr, african=afr))
    body = HumanService.create_human(macro_detail_dict=macro, scale=0.1)
    TargetService.bake_targets(body)
    rig = HumanService.add_builtin_rig(body, "mixamo")
    parts = {}
    def add(slot, path, typ):
        parts[slot] = HumanService.add_mhclo_asset(path, body, asset_type=typ, subdiv_levels=0, material_type="MAKESKIN")
    where = {}
    if fit:
        mh = lambda n: next(iter(sorted(glob.glob(f"{glob.escape(GAR)}/{n}/*.mhclo"))))
        for i, (n, r) in enumerate(zip(fit[0], outfits.rects(len(fit[0])))): add(f"cloth{i}", mh(n), "Clothes"); where[f"cloth{i}"] = r
        add("shoes", mh(fit[1]), "Clothes")
    else:
        add("cloth", f"{D}/clothes/{c['cloth']}/{c['cloth']}.mhclo", "Clothes")
        add("shoes", f"{D}/clothes/{c['shoes']}/{c['shoes']}.mhclo", "Clothes")
    if fit and c.get("hat"): c = {**c, "hat": None}
    if not c.get("hat"): add("hair", f"{D}/hair/{c['hair']}/{c['hair']}.mhclo", "Hair")
    else: add("hat", f"{D}/clothes/{c['hat']}/{c['hat']}.mhclo", "Clothes")
    add("eyes", f"{D}/eyes/low-poly/low-poly.mhclo", "Eyes")
    add("brow", f"{D}/eyebrows/{c['brow']}/{c['brow']}.mhclo", "Eyebrows")
    parts["skin"] = body
    budget = dict(skin=9500, cloth=8500, shoes=1800, hair=5200, eyes=400, brow=200, hat=1500, cloth0=9000 if len(where) == 1 else 5200, cloth1=4200)
    objs = []
    for slot, o in parts.items():
        if o.data.shape_keys: o.shape_key_clear() if hasattr(o, "shape_key_clear") else None
        apply_mods(o, {'MASK', 'SUBSURF'})
        if slot == "skin":   # drop helper geometry that survived the masks
            g = o.vertex_groups.get("body")
            if g:
                import bmesh
                bm = bmesh.new(); bm.from_mesh(o.data); dl = bm.verts.layers.deform.verify()
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if g.index not in v[dl]], context='VERTS'); bm.to_mesh(o.data); bm.free()
        decimate(o, budget[slot]); remap(o, slot, where.get(slot)); objs.append(o)
    if c.get("cap"):
        top = max((body.matrix_world @ v.co).z for v in body.data.vertices)
        hv = [body.matrix_world @ v.co for v in body.data.vertices if (body.matrix_world @ v.co).z > top-.1]
        cy = (min(v.y for v in hv)+max(v.y for v in hv))/2
        cap = police_cap((0, cy, top-.062), rig); remap(cap, "solid")
        m = cap.modifiers.new("Armature", 'ARMATURE'); m.object = rig; objs.append(cap)
    # single material

    mat = bpy.data.materials.new(c["id"]); mat.use_nodes = True
    nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if not fit: textures(c, nt, bsdf)
    bones = {b.name for b in rig.data.bones}
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(mat)
        for p in o.data.polygons: p.material_index = 0; p.use_smooth = True
        for g in list(o.vertex_groups):
            if g.name not in bones: o.vertex_groups.remove(g)
        for a in list(o.data.attributes):
            if a.name.startswith("bid") : o.data.attributes.remove(a)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    body.name = "lod0"
    for m in list(body.modifiers): body.modifiers.remove(m)
    lod = body.copy(); lod.data = body.data.copy(); lod.name = "lod1"; bpy.context.collection.objects.link(lod)
    decimate(lod, 3200)
    for o in (body, lod):
        m = o.modifiers.new("Armature", 'ARMATURE'); m.object = rig; o.parent = rig
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
        bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    rig.name = c["id"]
    for b in rig.data.bones: b.name = b.name.replace("mixamorig:", "")
    info = (c["id"], tris(body), tris(lod), len(rig.data.bones), round(max(v.co.z for v in body.data.vertices), 2))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{c['id']}{'__'+oid if oid else ''}.glb", export_format='GLB', use_selection=True, export_apply=False, export_animations=False,
        export_image_format='WEBP', export_image_quality=82, export_skins=True, export_morph=False, export_yup=True, export_tangents=False)
    if c["id"] in ("m_karim",) and not fit: bpy.ops.wm.save_as_mainfile(filepath=f"{ATL}/{c['id']}.blend")
    print("DONE", oid or "", *info, flush=True)

for c in CAST:
    if ONLY and c["id"] not in ONLY: continue
    todo = [(k, v) for k, v in (outfits.M if c["g"] else outfits.F).items()] if GAR else [(None, None)]
    for k, v in todo:
        if GAR and os.environ.get("OUTFIT") and k not in os.environ["OUTFIT"].split(","): continue
        try: build(c, k, v)
        except Exception: traceback.print_exc(); print("FAIL", c["id"], k, flush=True)
