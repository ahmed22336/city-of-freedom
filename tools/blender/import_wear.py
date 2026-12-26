"""blender -b --disable-autoexec -P import_wear.py -- <garments_dir> <blenderkit_dir> <out_dir>
Hats, glasses and gear: fits every item on the reference person, exports it relative to its bone, and measures how it has to be moved and stretched for the others (wear.json)."""
import bpy, bmesh, sys, os, re, json, math, glob
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import CAST; from outfits import WEARERS
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
G, BK, OUT = sys.argv[sys.argv.index("--")+1:]; os.makedirs(OUT, exist_ok=True)
# id: (folder, bone, triangles, texture size)
MH = dict(cap=("toigo_maga_hat","Head",3000,256), newsboy=("jujube_newsboy_cap","Head",3000,512), flatcap=("elvs_male_flat_cap1","Head",3000,512), fedora=("elvs_male_trilby_hat","Head",3500,512), beanie=("mindfront_knitted_hat_01","Head",3500,512),
 slouchy=("elvs_slouchy_beanie1","Head",3500,512), patrol=("mindfront_patrol_cap","Head",3000,512), tophat=("elvs_tophat1","Head",3000,512), fishing=("mindfront_fishing_hat_01","Head",3500,512), bucket=("aethelraed_unraed_cloche_hat","Head",3000,512),
 visorcap=("punkduck_sun_visor_sports_visor","Head",2000,256), chef=("elvs_unisex_chef_hat_1","Head",3000,256),
 aviator=("elvs_ladies_sunglass1","Head",3000,256), round=("toigo_round_glasses_leopard","Head",3000,256), modern=("punkduck_glasses_modern_form","Head",3000,256), sport=("punkduck_sport-sunglasses","Head",2500,256), frames=("spamrakuen_tbm_glasses_frames_01","Head",3000,256),
 mask=("joepal_medical_mouth_protection","Head",2500,256), domino=("culturalibre_hero_mask_4","Head",2500,256), headset=("punkduck_wireless_headset","Head",3500,256),
 handbag=("punkduck_handbag01","Spine2",4000,512), purse=("elvs_sling_purse1","Spine2",4500,512), vest=("mindfront_tactical_vest_male","Spine2",7000,1024), vestf=("mindfront_tactical_vest_female","Spine2",7000,1024), guitar=("punkduck_electric_guitar","Spine2",6000,512))
BKI = dict(cowboy=("cow1","Head",5000,512,"fedora"), helmet=("helm","Head",9000,512,"fedora"), phones=("phones2","Head",6000,256,"fedora"), shades=("sun1","Head",5000,256,"modern"), cateye=("sun3","Head",5000,256,"modern"), clear=("gl2","Head",5000,256,"modern"),
 backpack=("bag1","Spine2",7000,512,"vest"), scarf=("scarf","Spine2",3900,1024,"vest"), watch=("watch","LeftForeArm",5000,256,None))
ONLY = os.environ.get("WEAR"); ONLY = set(ONLY.split(",")) if ONLY else None
def human(c):
    macro = TargetService.get_default_macro_info_dict(); afr = 1.0 if "african" in c["skin"] else .15
    macro.update(gender=float(c["g"]), age=c["age"], muscle=c["muscle"], weight=c["weight"], height=c["height"], proportions=.7, cupsize=.45, firmness=.6, race=dict(asian=0.0, caucasian=1-afr, african=afr))
    b = HumanService.create_human(macro_detail_dict=macro, scale=0.1); TargetService.bake_targets(b); r = HumanService.add_builtin_rig(b, "mixamo"); bpy.context.view_layer.update()
    bones = {k.name.replace("mixamorig:", ""): r.matrix_world @ k.head_local for k in r.data.bones}; return b, r, bones
def add(b, n): return HumanService.add_mhclo_asset(sorted(glob.glob(f"{glob.escape(G)}/{n}/*.mhclo"))[0], b, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN")
def pts(o):
    if o.data.shape_keys: pass
    n = len(o.data.vertices); a = np.empty(n*3); o.data.vertices.foreach_get("co", a); a = a.reshape(-1, 3); M = np.array(o.matrix_world); return a @ M[:3, :3].T + M[:3, 3]
def walk(t):
    for n in t.nodes:
        yield n
        if n.type == 'GROUP' and n.node_tree: yield from walk(n.node_tree)
def bsdf(m): return next((n for n in walk(m.node_tree) if n.type == 'BSDF_PRINCIPLED'), None) if m and m.node_tree else None
def img(b, s):
    st = [l.from_node for l in b.inputs[s].links] if b else []; seen = set()
    while st:
        n = st.pop(0)
        if n in seen: continue
        seen.add(n)
        if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] > 60: return n.image
        for i in n.inputs: st += [l.from_node for l in i.links]
def mhimg(n, key):
    for m in sorted(glob.glob(f"{glob.escape(G)}/{n}/*.mhmat")):
        r = re.search(rf"^{key}\s+(.+?)\s*$", open(m, encoding="utf8", errors="ignore").read(), re.M)
        if r and os.path.exists(p := f"{G}/{n}/{os.path.basename(r[1])}"): return bpy.data.images.load(p)
FLAT = dict(cap=([.8,.8,.8], .85, 0), phones=([.02,.02,.022], .5, .1), helmet=([.75,.75,.75], .25, 0), backpack=([.8,.8,.8], .8, 0))
def conv(kid, m, tx, mh=None):
    b = bsdf(m); L = (m.name if m else "").lower(); q = bpy.data.materials.new(f"{kid}_{re.sub(chr(92)+'W+','_',L)}"); q.use_nodes = True; nt = q.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    col, ro, me = [.05]*3, .5, 0
    if b: col = list(b.inputs["Base Color"].default_value)[:3]; ro = b.inputs["Roughness"].default_value; me = b.inputs["Metallic"].default_value
    lens = bool(re.search("glass|lens|lense", L)) and kid in ("shades", "cateye", "clear"); di = nm = None
    if mh: di = mhimg(mh, "diffuseTexture"); nm = mhimg(mh, "normalmapTexture"); ro, me = (.35, .2) if kid in ("aviator","round","modern","sport","frames") else (.85, 0)
    elif not lens: di = img(b, "Base Color"); nm = img(b, "Normal")
    if kid == "watch": di = nm = None
    if kid in FLAT and (mh or re.search("helmet$|fabric_blue|material.001", L)): col, ro, me = FLAT[kid]; di = None
    if kid == "backpack" and "black" in L: col, di = [.03,.03,.03], None
    if "gold" in L: col, ro, me = [.75,.52,.2], .25, 1
    elif kid == "watch" and "metal" in L: col, ro, me = [.62,.62,.64], .25, 1
    elif re.search("black", L) and not di: col = [.015,.015,.017]
    if lens: col, ro = ([.01,.012,.015] if kid != "clear" else [.6,.75,.8]), .05; p.inputs["Alpha"].default_value = .88 if kid != "clear" else .22; q.surface_render_method = 'BLENDED'
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = max(.08, ro); p.inputs["Metallic"].default_value = me
    def tex(i, nc):
        if max(i.size) > tx: f = tx/max(i.size); i.scale(max(1, int(i.size[0]*f)), max(1, int(i.size[1]*f)))
        i.pack(); n = nt.nodes.new("ShaderNodeTexImage"); n.image = i   # packed, or the exporter would take the big original file
        if nc: i.colorspace_settings.name = "Non-Color"
        return n
    if di:
        a = 1.0
        if di.channels == 4: px = np.empty(di.size[0]*di.size[1]*4, "f4"); di.pixels.foreach_get(px); a = float(np.percentile(px[3::4], 2))
        n = tex(di, 0); nt.links.new(n.outputs[0], p.inputs["Base Color"])
        if a < .95: nt.links.new(n.outputs[1], p.inputs["Alpha"]); q.surface_render_method = 'BLENDED'
    if nm: nn = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex(nm, 1).outputs[0], nn.inputs["Color"]); nt.links.new(nn.outputs[0], p.inputs["Normal"])
    print("  MAT", kid, L, [round(x, 2) for x in col], round(ro, 2), round(me, 2), bool(di), bool(nm), "lens" if lens else ""); return q
def merge(kid, obs, T, tx, mh=None):
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); mats = []; made = {}
    for o in obs:
        me = o.data if mh else o.evaluated_get(dg).to_mesh()
        if not me or not me.polygons: continue
        X = T @ o.matrix_world; flip = X.determinant() < 0; vs = [bm.verts.new(X @ v.co) for v in me.vertices]; uv = me.uv_layers.active.data if me.uv_layers.active else None; sm = [s.material for s in o.material_slots] or [None]
        for p in me.polygons:
            m = sm[min(p.material_index, len(sm)-1)]
            if m not in made: made[m] = conv(kid, m, tx, mh); mats.append(made[m])
            ix, li = list(p.vertices), list(p.loop_indices)
            if flip: ix.reverse(); li.reverse()
            try: f = bm.faces.new([vs[i] for i in ix])
            except ValueError: continue
            f.material_index = mats.index(made[m]); f.smooth = True
            if uv:
                for l, i in zip(f.loops, li): l[uvl].uv = uv[i].uv
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new(kid); bm.to_mesh(me); [me.materials.append(m) for m in mats]; return bpy.data.objects.new(kid, me)
def export(o, n):
    sc = bpy.data.scenes.new("out"); bpy.context.window.scene = sc; sc.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; t = sum(len(p.vertices)-2 for p in o.data.polygons)
    for _ in range(3):
        t2 = sum(len(p.vertices)-2 for p in o.data.polygons)
        if t2 > n*1.1: m = o.modifiers.new("d", 'DECIMATE'); m.ratio = n/t2; bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(45)); bpy.ops.export_scene.gltf(filepath=f"{OUT}/{o.name}.glb", export_format='GLB', use_selection=True, use_active_scene=True, export_animations=False, export_apply=True, export_image_format='WEBP', export_image_quality=82)
    bb = [[round(f(v.co[i] for v in o.data.vertices), 3) for i in range(3)] for f in (min, max)]; print("WEAR", o.name, t, sum(len(p.vertices)-2 for p in o.data.polygons), bb, os.path.getsize(f"{OUT}/{o.name}.glb")//1024, "KB", flush=True); bpy.context.window.scene = bpy.data.scenes[0]; bpy.data.scenes.remove(sc)
def yup(s, t): return [round(float(x), 4) for x in (s[0], s[2], s[1], t[0], t[2], -t[1])]   # Blender axes -> game axes
def wrist(bn):
    d = (bn["LeftHand"]-bn["LeftForeArm"]).normalized(); z = (Vector((0, 0, 1)) - d*d.z).normalized(); y = z.cross(d); R = Matrix((d, y, z)).transposed().to_4x4(); return R, bn["LeftHand"]-d*.03-bn["LeftForeArm"]
cast = {c["id"]: c for c in CAST}; out = {}; ref = {}
order = ["m_karim"] + [] if ONLY else ["m_karim"] + [w for w in WEARERS if w != "m_karim"]
for w in order:
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=False); b, r, bn = human(cast[w]); res = {}; obj = {}
    need = [k for k in MH if w == "m_karim" and (not ONLY or k in ONLY) or k in ("fedora", "modern", "vest") or (not ONLY or k in ONLY)]
    for k in need:
        o = add(b, MH[k][0]); o.data.shape_keys and o.shape_key_clear(); P = pts(o) - np.array(bn[MH[k][1]]); obj[k] = o
        if w == "m_karim": ref[k] = P
        A = ref[k]; s = []; t = []
        for i in range(3):
            q = np.polyfit(A[:, i], P[:, i], 1); s.append(q[0]); t.append(q[1])
        res[k] = yup(s, t)
    e = add(b, "../../nope") if False else None
    for k, v in BKI.items():
        if v[4]: res[k] = res[v[4]]
    R, p = wrist(bn); M = Matrix.Translation(p) @ R; C = Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1))); Mg = C @ M @ C.inverted(); res["watch"] = [round(Mg[i][j], 4) for j in range(4) for i in range(4)]
    out[w] = res
    if w == "m_karim":
        for k, (n, bone, tr, tx) in MH.items():
            if ONLY and k not in ONLY: continue
            export(merge(k, [obj[k]], Matrix.Translation(-bn[bone]), tx, n), tr)
        H = bn["Head"]; S2 = bn["Spine2"]; g = ref["modern"] + np.array(H); lo, hi = g.min(0), g.max(0); hat = ref["fedora"] + np.array(H); hc = (hat.min(0)+hat.max(0))/2; vt = ref["vest"] + np.array(S2)
        eye = Vector((0, lo[1]+.012, (lo[2]+hi[2])/2)); print("REF eye", [round(x, 3) for x in eye], "head", [round(x, 3) for x in H], "hat", hat.min(0).round(3), hat.max(0).round(3), "vest", vt.min(0).round(3), vt.max(0).round(3), "glasses", lo.round(3), hi.round(3))
        for k, (n, bone, tr, tx, prox) in BKI.items():
            if ONLY and k not in ONLY: continue
            with bpy.data.libraries.load(f"{BK}/{n}/model.blend") as (src, dst): dst.objects = src.objects
            sc = bpy.context.scene; obs = [o for o in dst.objects if o]
            for o in obs: sc.collection.objects.link(o)
            bpy.context.view_layer.update(); obs = [o for o in obs if o.type in ('MESH', 'CURVE') and not o.hide_render and not (k == "phones" and "logo" in o.name.lower()) and not (k == "helmet" and re.search("net|text|logo|sticker|plane", o.name.lower()))]
            for o in obs:
                for m in o.modifiers:
                    if m.type == 'SUBSURF': m.levels = min(m.levels, 1)
            bpy.context.view_layer.update(); c = np.concatenate([np.array([(o.matrix_world @ Vector(q))[:] for q in o.bound_box]) for o in obs]); a, z = c.min(0), c.max(0); mid = (a+z)/2; TR = Matrix.Translation; SC = lambda s: Matrix.Scale(s, 4)
            if k == "cowboy": T = TR((0, hc[1]+.012, eye.z+.052)) @ SC(1.14) @ TR((-mid[0], .02, 0))
            elif k == "helmet": T = TR((0, eye.y+.085, eye.z)) @ SC(1.16) @ TR((-mid[0], -.012, -.118))
            elif k == "phones": T = TR((0, eye.y+.098, eye.z-.012)) @ SC(1.13) @ Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1))) @ TR((-mid[0], -.07, -mid[2]))
            elif k in ("shades", "cateye", "clear"): s = (hi[0]-lo[0])/(z[0]-a[0]); T = TR((0, lo[1], (lo[2]+hi[2])/2+.002)) @ SC(s) @ TR((-mid[0], -a[1], -mid[2]))
            elif k == "backpack": T = TR((0, vt.max(0)[1]+.035, vt.max(0)[2]-.03)) @ SC(1.0) @ Matrix.Rotation(math.pi, 4, 'Z') @ TR((-mid[0], .02, -z[2]))
            elif k == "scarf": T = TR((0, (vt.min(0)[1]+vt.max(0)[1])/2-.01, vt.max(0)[2]+.075)) @ SC(.92) @ TR((-mid[0], -mid[1]-.03, -z[2]))
            else: T = SC(1.32) @ TR((-mid[0], -mid[1], -mid[2]-.002))
            export(merge(k, obs, (Matrix.Identity(4) if k == "watch" else TR(-(H if bone == "Head" else S2))) @ T, tx), tr)
            for o in obs: bpy.data.objects.remove(o)
    print("FIT", w, len(res), flush=True)
if not ONLY: json.dump(dict(bone={**{k: v[1] for k, v in MH.items()}, **{k: v[1] for k, v in BKI.items()}}, fit=out), open(f"{OUT}/wear.json", "w"), separators=(",", ":"))
