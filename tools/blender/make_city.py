"""blender -b -P make_city.py -- <out_dir> [buildings|bake|props]
Uses the City_pro add-on: its building generators make the catalogue, its facade / road / paving shaders are baked to
game textures (albedo, normal+roughness, night-window emission)."""
import bpy, sys, os, math, random, json
A = sys.argv[sys.argv.index("--")+1:]
OUT, WHAT = A[0], (A[1] if len(A) > 1 else "all")
os.makedirs(OUT, exist_ok=True)
P = "bl_ext.user_default.city_pro"
import importlib
geo, bld, hou, mid, sky, shd, gen = (importlib.import_module(f"{P}.{m}") for m in ("geometry", "buildings", "houses", "midrise", "skyscraper", "shaders", "generator"))
MB = geo.MB

# id, builder, material set, width, depth, arg (floors or metres), seed
CAT = [
 ("villa_a", hou.build_house2, "hut", 13, 11, 2, 3), ("villa_b", hou.build_house2, "hut", 15, 12, 2, 8), ("villa_c", hou.build_house2, "hut", 12, 12, 2, 21),
 ("med_a", bld.build_med, "med", 16, 13, 3, 4), ("med_b", bld.build_med, "med", 18, 14, 4, 11),
 ("old_a", geo.build_old, "old", 14, 13, 4, 2), ("old_b", geo.build_old, "old", 16, 13, 5, 7),
 ("terrace_a", geo.build_terrace, "res", 18, 11, 3, 5),
 ("apt_a", geo.build_apartment, "apt", 18, 15, 5, 3), ("apt_b", geo.build_apartment, "apt", 20, 16, 7, 9), ("apt_c", geo.build_apartment, "apt", 16, 15, 6, 14),
 ("mid_a", mid.build_midrise, "mid", 32, 15, 9, 2), ("mid_b", mid.build_midrise, "mid", 30, 16, 12, 6),
 ("tower_a", geo.build_tower, "com", 28, 26, 16, 5),
 ("sky_a", sky.build_skyscraper, "com", 30, 30, 110, 2), ("sky_b", sky.build_skyscraper, "com", 32, 30, 150, 5), ("sky_c", sky.build_skyscraper, "com", 30, 32, 95, 9),
 ("fac_a", geo.build_factory, "ind", 34, 26, 2, 4), ("fac_b", geo.build_factory, "ind", 30, 24, 1, 12),
]
SLOTNAME = dict(res=["House", "RoofTiles", "RoofFlat"], old=["OldTown", "RoofTiles", "RoofFlat"], apt=["Apartment", "RoofFlat"],
 hut=["House2Plaster", "RoofTiles", "RoofFlat", "House2Stone", "House2Accent"], med=["Mediterranean", "RoofTiles", "RoofFlat"],
 com=["GlassTower", "Podium", "RoofFlat"], mid=["MidriseConcrete", "RoofFlat", "GlassTower", "MidriseTimber"], ind=["Industrial", "RoofFlat", "Tank"],
 trees=["Bark", "Leaves", "Needles"], lamps=["LampPole", "LampHead"])

def mesh_obj(name, mb, setname):
    """MB -> object. Faces flagged v=-50 (no windows) go to a '<facade>_plain' material so the game can texture them as bare wall."""
    names = SLOTNAME[setname]; mats = []; idx = {}
    def mid_(n):
        if n not in idx:
            m = bpy.data.materials.get(n) or bpy.data.materials.new(n); idx[n] = len(mats); mats.append(m)
        return idx[n]
    me = bpy.data.meshes.new(name); me.from_pydata(mb.v, [], mb.f)
    mi = []; uvs = []
    for f, m, uv in zip(mb.f, mb.m, mb.uv):
        n = names[m]; plain = uv[0][1] < -40
        if plain and n not in ("RoofFlat", "RoofTiles", "Tank", "LampPole", "LampHead", "Bark", "Leaves", "Needles"): n += "_plain"
        mi.append(mid_(n))
        if plain:   # world-scale box mapping in metres
            a, b, c = (mb.v[f[k]] for k in (0, 1, 2))
            u_ = [b[i]-a[i] for i in range(3)]; v_ = [c[i]-a[i] for i in range(3)]
            nx, ny, nz = abs(u_[1]*v_[2]-u_[2]*v_[1]), abs(u_[2]*v_[0]-u_[0]*v_[2]), abs(u_[0]*v_[1]-u_[1]*v_[0])
            for i in f:
                x, y, z = mb.v[i]
                uvs += [x, y] if nz >= nx and nz >= ny else ([y, z] if nx > ny else [x, z])
        else:
            for u, v in uv: uvs += [u, v]
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", mi)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uvs)
    smooth = setname == "trees"
    me.polygons.foreach_set("use_smooth", [smooth]*len(mb.f)); me.update(); me.validate()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return o

def export(path):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_materials='EXPORT', export_animations=False, export_apply=True)

def buildings():
    bpy.ops.wm.read_homefile(use_empty=True)
    meta = {}
    for bid, fn, st, w, d, arg, seed in CAT:
        mb = MB(); rng = random.Random(seed)
        top = fn(mb, -w/2, -d/2, w/2, d/2, -.3, 0.0, arg, rng, 0.5)
        o = mesh_obj(bid, mb, st)
        xs = [v[0] for v in mb.v]; ys = [v[1] for v in mb.v]
        meta[bid] = dict(w=w, d=d, h=round(max(v[2] for v in mb.v), 1), x0=round(min(xs), 2), x1=round(max(xs), 2), y0=round(min(ys), 2), y1=round(max(ys), 2), tris=sum(len(f)-2 for f in mb.f))
        print("BLD", bid, meta[bid], flush=True)
    export(f"{OUT}/buildings.glb"); json.dump(meta, open(f"{OUT}/buildings.json", "w"), indent=1)

def nature():
    bpy.ops.wm.read_homefile(use_empty=True)
    for i, (fn, h) in enumerate(((geo.tree_decid, 7.5), (geo.tree_decid, 9), (geo.tree_conifer, 10))):
        mb = MB(); fn(mb, 0, 0, 0, h, random.Random(i+3), 0, .5); mesh_obj(f"tree_{i}", mb, "trees")
    lamp, glow = MB(), MB(); geo.add_lamp(lamp, glow, 0, 0, 0, 0.0); mesh_obj("lamp", lamp, "lamps")
    export(f"{OUT}/nature.glb")

BAKES = [  # material, uv span x,y (cells / metres), pixels, kind
 *[(n, 8, 8, 1024, "facade") for n in ("House", "OldTown", "Apartment", "House2Plaster", "House2Stone", "Mediterranean", "GlassTower", "Podium", "MidriseConcrete", "MidriseTimber", "Industrial")],
 ("RoofTiles", 6, 6, 512, "uv"), ("RoofFlat", 12, 12, 512, "obj"), ("Road", 10, 10, 1024, "obj"), ("RoadPlain", 10, 10, 1024, "obj"),
 ("Sidewalk", 8, 8, 1024, "obj"), ("Plaza", 8, 8, 1024, "obj"), ("Concrete", 8, 8, 512, "obj"), ("Lawn", 16, 16, 1024, "obj"), ("Leaves", 2, 2, 256, "obj"), ("Bark", 2, 2, 256, "obj")]

def bake(which):
    bpy.ops.wm.read_homefile(use_empty=True)
    sc = bpy.context.scene; p = sc.gen_city
    M = shd.build_materials(sc, p, 0.0, 800.0, 1e7)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = False
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); sc.cycles.device = 'GPU'
    except Exception as e: print("cpu", e)
    os.makedirs(f"{OUT}/tex", exist_ok=True)
    for name, sx, sy, px, kind in BAKES[which::2]:
        mat = bpy.data.materials.get("GENCITY_"+name)
        if not mat: print("NOMAT", name); continue
        # bake plane: 0..1 UV for the image, second UV + bid + object coords drive the shader
        me = bpy.data.meshes.new(name); S = (sx, sy)
        me.from_pydata([(0, 0, 0), (S[0], 0, 0), (S[0], S[1], 0), (0, S[1], 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UVMap"); b = me.uv_layers.new(name="bake")
        off = 100 if kind == "facade" and name != "x" else 0    # u offset 100 = no front door in every tile
        for i, (x, y) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = (off+x*sx, y*sy); b.data[i].uv = (x, y)
        me.uv_layers.active_index = 1; me.uv_layers["UVMap"].active_render = True
        at = me.attributes.new("bid", 'FLOAT', 'POINT'); at.data.foreach_set("value", [.5]*4 if name != "House" else [.08]*4)
        me.materials.append(mat); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        nt = mat.node_tree; node = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = node
        def run(kind_, suffix, night, cs, **kw):
            img = bpy.data.images.new(name+suffix, px, px, float_buffer=False); img.colorspace_settings.name = cs; node.image = img
            for m in bpy.data.materials:
                pass
            p.night = night; sc.update_tag(); bpy.context.view_layer.update()
            sc.render.bake.margin = 0
            bpy.ops.object.bake(type=kind_, uv_layer="bake", **kw)
            img.filepath_raw = f"{OUT}/tex/{name}{suffix}.png"; img.file_format = 'PNG'; img.save()
        # glass is metallic in the tower shader, which would bake black diffuse: zero it for the albedo pass
        saved = []
        for n in nt.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                s = n.inputs["Metallic"]; lk = s.links[0].from_socket if s.links else None
                if lk: nt.links.remove(s.links[0]); saved.append((s, lk))
                s.default_value = 0
        run('DIFFUSE', "", 0.0, "sRGB", pass_filter={'COLOR'})
        for s, lk in saved: nt.links.new(lk, s)
        run('NORMAL', "_n", 0.0, "Non-Color")
        run('ROUGHNESS', "_r", 0.0, "Non-Color")
        if kind == "facade": run('EMIT', "_e", 1.0, "sRGB")
        bpy.data.objects.remove(o); print("BAKED", name, flush=True)

if WHAT == "buildings": buildings(); nature()
elif WHAT.startswith("bake"): bake(int(WHAT[4:] or 0))
