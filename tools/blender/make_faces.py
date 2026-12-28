"""blender -b -P make_faces.py -- <out_dir> [ids]
For every body: how the face is sculpted and how it moves. The game applies this to any mesh of that body, whatever it wears.
<id>.bin: n head points, each x y z | sculpt | blink open smile ooh frown brow (int16, 1/20000 m).  <id>_mask.png: R stubble, G scalp under the hair, B lips."""
import bpy, sys, os, glob, traceback, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import CAST
from mathutils.kdtree import KDTree
A = sys.argv[sys.argv.index("--")+1:]; OUT = A[0]; ONLY = set(A[1].split(",")) if len(A) > 1 else None; os.makedirs(OUT, exist_ok=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
import bl_ext.user_default.mpfb as mp
T = os.path.join(os.path.dirname(mp.__file__), "data", "targets"); D = LocationService.get_user_data()
def both(n, w): return {n.replace("#", "l"): w, n.replace("#", "r"): w}
S = dict(
 m_karim={"head/head-rectangular": .35, "chin/chin-width-incr": .35, "chin/chin-prominent-incr": .3, "nose/nose-scale-horiz-decr": .25, "nose/nose-hump-incr": .25, **both("cheek/#-cheek-bones-incr", .55), **both("eyes/#-eye-scale-incr", .18), "mouth/mouth-lowerlip-volume-incr": .3},
 m_tarek={"head/head-oval": .5, "chin/chin-triangle": .3, "nose/nose-greek-incr": .3, **both("cheek/#-cheek-volume-decr", .5), "mouth/mouth-scale-horiz-incr": .25, "eyebrows/eyebrows-angle-down": .3},
 m_hassan={"head/head-round": .6, "nose/nose-volume-incr": .6, "nose/nose-width2-incr": .4, "chin/chin-jaw-drop-incr": .4, **both("eyes/#-eye-bag-incr", .5), "mouth/mouth-laugh-lines-in": .5},
 m_basha={"head/head-square": .6, "nose/nose-hump-incr": .5, "nose/nose-point-down": .4, "chin/chin-cleft-incr": .6, **both("cheek/#-cheek-volume-incr", .4), "mouth/mouth-scale-horiz-incr": .3},
 m_haj={"nose/nose-scale-vert-incr": .5, "nose/nose-hump-incr": .5, **both("eyes/#-eye-bag-incr", .7), **both("cheek/#-cheek-inner-decr", .5), "chin/chin-prominent-incr": .3},
 m_nubi={"head/head-diamond": .4, **both("cheek/#-cheek-bones-incr", .7), "chin/chin-width-incr": .3, "mouth/mouth-lowerlip-volume-incr": .3, "nose/nose-width3-decr": .2},
 m_sayed={"head/head-fat-incr": .4, "head/head-round": .5, "nose/nose-point-up": .3, "nose/nose-volume-incr": .4, "chin/chin-height-decr": .3},
 m_shady={"head/head-invertedtriangular": .5, "nose/nose-scale-depth-incr": .5, "nose/nose-point-width-decr": .4, **both("cheek/#-cheek-bones-incr", .6), **both("cheek/#-cheek-volume-decr", .6), "eyebrows/eyebrows-angle-down": .5},
 m_police={"head/head-square": .5, "chin/chin-width-incr": .5, "chin/chin-prominent-incr": .4, "nose/nose-width1-incr": .3},
 f_nour={"head/head-oval": .4, "mouth/mouth-lowerlip-volume-incr": .5, "mouth/mouth-upperlip-volume-incr": .45, "nose/nose-scale-horiz-decr": .35, "nose/nose-point-up": .25, **both("cheek/#-cheek-bones-incr", .5), **both("eyes/#-eye-scale-incr", .35), **both("eyes/#-eye-corner2-up", .35)},
 f_mona={"head/head-diamond": .35, "mouth/mouth-scale-horiz-incr": .25, "mouth/mouth-lowerlip-volume-incr": .35, **both("cheek/#-cheek-bones-incr", .6), "nose/nose-greek-incr": .25, **both("eyes/#-eye-scale-incr", .2)},
 f_heba={"head/head-round": .35, "mouth/mouth-lowerlip-volume-incr": .3, **both("cheek/#-cheek-volume-incr", .4), **both("eyes/#-eye-scale-incr", .3), "nose/nose-scale-vert-decr": .25},
 f_tant={**both("eyes/#-eye-bag-incr", .5), "mouth/mouth-laugh-lines-in": .4, "nose/nose-point-down": .3, "head/head-fat-incr": .3},
 f_dina={"head/head-invertedtriangular": .35, "chin/chin-width-decr": .3, "mouth/mouth-upperlip-volume-incr": .4, "mouth/mouth-lowerlip-volume-incr": .45, "nose/nose-width2-decr": .35, **both("cheek/#-cheek-bones-incr", .6), **both("eyes/#-eye-scale-incr", .3), **both("eyes/#-eye-corner2-up", .4)},
)
def E(r, *k): return {f"expression/units/{r}/{n}": w for n, w in k}
def EX(r): return [E(r, ("eye-left-closure", 1), ("eye-right-closure", 1)), E(r, ("mouth-open", .62)), E(r, ("mouth-corner-puller", .85), ("eye-left-slit", .25), ("eye-right-slit", .25)), E(r, ("mouth-pursing", .55), ("mouth-protusion", .5), ("mouth-open", .15)), E(r, ("eyebrows-left-down", .9), ("eyebrows-right-down", .9), ("mouth-depression", .5)), E(r, ("eyebrows-left-up", .9), ("eyebrows-right-up", .9), ("eye-left-opened-up", .4), ("eye-right-opened-up", .4))]
def world(o): return np.array([o.matrix_world @ v.co for v in o.data.vertices])
def shape(body, base, ts):
    n0 = len(body.data.shape_keys.key_blocks) if body.data.shape_keys else 0
    for k, w in ts.items():
        p = f"{T}/{k}.target.gz"
        if not os.path.exists(p): print("missing", k); continue
        TargetService.load_target(body, p, weight=w, name=k.split("/")[-1])
    if not body.data.shape_keys: return np.zeros_like(base)
    K = body.data.shape_keys; b = np.empty(len(base)*3); K.key_blocks[0].data.foreach_get("co", b); d = np.zeros_like(b)
    for k in K.key_blocks[1:]: a = np.empty_like(b); k.data.foreach_get("co", a); d += (a-b)*k.value
    body.shape_key_clear(); R = np.array(body.matrix_world.to_3x3()); return d.reshape(-1, 3) @ R.T
def raster(uv, tri, val, n=512):
    I = np.zeros((n, n, val.shape[1])); P = np.c_[uv[:, 0]*n, (1-uv[:, 1])*n]
    for a, b, c in tri:
        p = P[[a, b, c]]; x0, y0 = np.floor(p.min(0)).astype(int)-1; x1, y1 = np.ceil(p.max(0)).astype(int)+1; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, n-1), min(y1, n-1)
        if x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5); d = (p[1, 1]-p[2, 1])*(p[0, 0]-p[2, 0])+(p[2, 0]-p[1, 0])*(p[0, 1]-p[2, 1])
        if abs(d) < 1e-9: continue
        u = ((p[1, 1]-p[2, 1])*(X-p[2, 0])+(p[2, 0]-p[1, 0])*(Y-p[2, 1]))/d; v = ((p[2, 1]-p[0, 1])*(X-p[2, 0])+(p[0, 0]-p[2, 0])*(Y-p[2, 1]))/d; w = 1-u-v; m = (u > -.15) & (v > -.15) & (w > -.15)
        I[y0:y1+1, x0:x1+1][m] = (u[..., None]*val[a]+v[..., None]*val[b]+w[..., None]*val[c])[m]
    return np.clip(I, 0, 1)
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def one(c):
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=False); macro = TargetService.get_default_macro_info_dict(); af = "african" in c["skin"]; afr = 1.0 if af else .15
    macro.update(gender=float(c["g"]), age=c["age"], muscle=c["muscle"], weight=c["weight"], height=c["height"], proportions=.7, cupsize=.45, firmness=.6, race=dict(asian=0.0, caucasian=1-afr, african=afr))
    body = HumanService.create_human(macro_detail_dict=macro, scale=0.1); TargetService.bake_targets(body); rig = HumanService.add_builtin_rig(body, "mixamo"); bpy.context.view_layer.update(); P = world(body)
    g = body.vertex_groups["body"].index; inb = np.array([any(e.group == g for e in v.groups) for v in body.data.vertices]); hb = rig.data.bones["mixamorig:Head"]; hz = (rig.matrix_world @ hb.head_local).z
    sc = shape(body, P, S.get(c["id"], {})); ex = [shape(body, P, e) for e in EX("african" if af else "caucasian")]
    fade = ss(hz-.05, hz+.03, P[:, 2]); sc *= fade[:, None]; ex = [e*fade[:, None] for e in ex]
    hd = np.full(len(P), 9.); hair = c.get("hair")
    if hair:
        h = HumanService.add_mhclo_asset(f"{D}/hair/{hair}/{hair}.mhclo", body, asset_type="Hair", subdiv_levels=0, material_type="MAKESKIN"); H = world(h); kd = KDTree(len(H)); [kd.insert(v, i) for i, v in enumerate(H)]; kd.balance()
        for i in np.where(P[:, 2] > hz-.05)[0]: hd[i] = kd.find(P[i])[2]
    mo = np.linalg.norm(ex[1], axis=1); mp_ = np.linalg.norm(ex[3], axis=1); front = P[:, 1].min(); top = P[inb][:, 2].max(); lipz = P[np.argmax(np.where(inb, mp_, 0)), 2]; lips = ss(.55, .85, mp_/mp_[inb].max()) * (P[:, 1] < front+.05)
    jaw = ss(.12, .42, mo/mo[inb].max()); mous = (np.abs(P[:, 0]) < .032) * ss(.032, .016, np.abs(P[:, 2]-lipz-.012)) * (P[:, 1] < front+.045); side = ss(.02, -.01, P[:, 2]-lipz-.01) * ss(hz-.0, hz+.03, P[:, 2]) * (P[:, 1] < front+.12)
    beard = np.clip(np.maximum(np.maximum(jaw, mous), side*.8) - lips*1.6, 0, 1) * ss(lipz-.1, lipz-.055, P[:, 2]); scalp = ss(.014, .004, hd) * ss(lipz+.05, lipz+.085, P[:, 2]+np.maximum(0, P[:, 1]-front-.06)*1.1) * np.maximum(ss(.122, .145, P[:, 2]-lipz), ss(.095, .122, P[:, 1]-front) * ss(-.005, .03, P[:, 2]-lipz))
    me = body.data; uv = np.zeros((len(P), 2)); ul = me.uv_layers[0].data; tri = []
    vi, uvs, val = [], [], np.c_[beard, scalp, lips]; key = {}
    for p in me.polygons:
        if not all(inb[v] for v in p.vertices) or max(P[v, 2] for v in p.vertices) < hz-.05: continue
        q = []
        for l in p.loop_indices: k = (me.loops[l].vertex_index, round(ul[l].uv[0], 5), round(ul[l].uv[1], 5)); (k in key) or key.setdefault(k, len(key)); q.append(key[k])
        tri += [(q[0], q[i], q[i+1]) for i in range(1, len(q)-1)]
    K = list(key); I = raster(np.array([[k[1], k[2]] for k in K]), tri, np.array([val[k[0]] for k in K])); im = bpy.data.images.new("m", 512, 512); im.colorspace_settings.name = "Non-Color"; px = np.ones((512, 512, 4), np.float32); px[..., :3] = I[::-1]; im.pixels.foreach_set(px.ravel()); im.filepath_raw = f"{OUT}/{c['id']}_mask.png"; im.file_format = "PNG"; im.save()
    # eyebrows, printed into the skin: every brow triangle is dropped onto the body and drawn in the skin's own layout
    bn = c["brow"]; bo = HumanService.add_mhclo_asset(f"{D}/eyebrows/{bn}/{bn}.mhclo", body, asset_type="Eyebrows", subdiv_levels=0, material_type="MAKESKIN"); tp = next((p for p in sorted(glob.glob(f"{D}/eyebrows/{bn}/*.png")) if "norm" not in p.lower()), None); tx = bpy.data.images.load(tp); tw, th = tx.size; tpx = np.empty(tw*th*4, np.float32); tx.pixels.foreach_get(tpx); al = tpx.reshape(th, tw, 4)[..., 3]
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform as bt
    from mathutils import Vector
    fv = [(tuple(p.vertices), tuple(p.loop_indices)) for p in me.polygons if all(inb[v] for v in p.vertices) and min(P[v, 2] for v in p.vertices) > hz-.02]; tl = [((v[0], v[i], v[i+1]), (l[0], l[i], l[i+1])) for v, l in fv for i in range(1, len(v)-1)]; bv = BVHTree.FromPolygons([Vector(q) for q in P], [t[0] for t in tl])
    def drop(co): q, _, i, _ = bv.find_nearest(Vector(co)); v, l = tl[i]; r = bt(q, *[Vector(P[k]) for k in v], *[Vector((*ul[k].uv, 0)) for k in l]); return (r[0], r[1])
    BW = world(bo); bm = bo.data; bl = bm.uv_layers[0].data; bu, bt2, bval = [], [], []
    for q in bm.polygons:
        s = len(bu); bu += [drop(BW[v]) for v in q.vertices]; bval += [tuple(bl[l].uv) for l in q.loop_indices]; bt2 += [(s, s+i, s+i+1) for i in range(1, len(q.vertices)-1)]
    G = raster(np.array(bu), bt2, np.c_[np.array(bval), np.ones(len(bval))], 1024); br = al[np.clip((G[..., 1]*th).astype(int), 0, th-1), np.clip((G[..., 0]*tw).astype(int), 0, tw-1)] * (G[..., 2] > .5)
    im = bpy.data.images.new("b", 1024, 1024); im.colorspace_settings.name = "Non-Color"; px = np.ones((1024, 1024, 4), np.float32); px[..., :3] = br[::-1, :, None]; im.pixels.foreach_set(px.ravel()); im.filepath_raw = f"{OUT}/{c['id']}_brow.png"; im.file_format = "PNG"; im.save()
    use = np.where(inb & (P[:, 2] > hz-.05))[0]; y = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]; rows = np.hstack([y(a[use]) for a in (P, sc, *ex)]); np.clip(np.round(rows*20000 if False else np.hstack([rows[:, :3]*10000, rows[:, 3:]*200000])), -32767, 32767).astype("<i2").tofile(f"{OUT}/{c['id']}.bin")
    print("DONE", c["id"], len(use), "sculpt mm", round(np.linalg.norm(sc, axis=1).max()*1000, 1), "expr mm", [round(np.linalg.norm(e, axis=1).max()*1000, 1) for e in ex], "head", round(hz, 3), "lip", round(lipz, 3), "top", round(top, 3), flush=True)
for c in CAST:
    if ONLY and c["id"] not in ONLY: continue
    try: one(c)
    except Exception: traceback.print_exc(); print("FAIL", c["id"], flush=True)
