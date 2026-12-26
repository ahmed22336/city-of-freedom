"""blender -b --disable-autoexec -P import_cars.py -- <cache_dir> <out_dir> <id>
Turns downloaded car models into game cars: body + 4 wheels, shared material classes, two LODs."""
import bpy, bmesh, sys, os, re, math, json
import numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--")+1:]; C, OUT, K = A[0], A[1], A[2]; os.makedirs(OUT, exist_ok=True)
SEAT = dict(lada=(.36,-.10,.42), hatch=(.38,-.08,.40), exec=(.40,-.10,.40), muscle=(.38,.28,.36), gt=(.38,-1.25,.40), suv=(.40,-.25,.60), kombi=(.42,-1.42,.86), van=(.45,-1.12,.80), police=(.38,-1.38,.66), super=(.42,-.35,.22), truck=(.42,-.05,.72), pickup=(.38,-.12,.52), concept=(0,-.15,.18), cross=(.40,-.05,.50), rally=(.38,-.05,.38), coupe=(.38,.0,.32), royal=(.42,-.1,.66), spider=(.40,-.2,.22))
src = f"{C}/car/CarConcept.glb" if K == "super" else f"{C}/{'bk2' if os.path.exists(f'{C}/bk2/{K}/model.blend') else 'bk'}/{K}/model.blend"
if K == "super":
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
    for o in list(bpy.data.objects):
        if re.search("License|Emblem", o.name): bpy.data.objects.remove(o)
else: bpy.ops.wm.open_mainfile(filepath=src)
PAL = dict(paint=(.5,.05,.05,0,.28), paint2=(.5,.05,.05,0,.28), glass=(.012,.015,.018,0,.04), lens=(.8,.85,.9,0,.03), chrome=(.78,.79,.8,1,.12), rim=(.42,.43,.45,.9,.3), black=(.02,.02,.022,0,.45),
           rubber=(.022,.022,.024,0,.88), interior=(.10,.085,.07,0,.75), head=(1,1,1,0,.1), tail=(.55,.01,.01,0,.12), amber=(1,.32,.02,0,.2), plate=(.85,.87,.9,0,.4), brake=(.35,.02,.02,.2,.4))
shared = {}
def smat(n):
    if n in shared: return shared[n]
    m = bpy.data.materials.new("cof_"+n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    r, g, bl, me, ro = PAL[n]; b.inputs["Base Color"].default_value = (r, g, bl, 1); b.inputs["Metallic"].default_value = me; b.inputs["Roughness"].default_value = ro
    if n in ("glass", "lens"): b.inputs["Alpha"].default_value = .55 if n == "glass" else .25; m.surface_render_method = 'BLENDED'
    shared[n] = m; return m
def bsdf_of(m):
    st = [m.node_tree] if m and m.node_tree else []; best = None
    while st:
        t = st.pop()
        for n in t.nodes:
            if n.type == 'BSDF_PRINCIPLED': return n
            if n.type in ('BSDF_GLASS','EMISSION','BSDF_GLOSSY','BSDF_DIFFUSE') and not best: best = n
            if n.type == 'GROUP' and n.node_tree: st.append(n.node_tree)
    return best
def tex_of(m):
    r = tex_of_(m)
    if K == "police" and "c" not in r and m and m.node_tree:      # livery sits behind mixed shaders
        im = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and re.search("base|police|sher", n.image.name.lower())]
        if im: r["c"] = im[0]
    return r
def tex_of_(m):
    """images feeding the principled sockets"""
    b = bsdf_of(m); r = {}
    if not b or b.type != 'BSDF_PRINCIPLED': return r
    for s, k in (("Base Color","c"),("Normal","n"),("Roughness","r"),("Metallic","m")):
        st = [l.from_node for l in b.inputs[s].links]; seen = set()
        while st:
            n = st.pop(0)
            if n in seen: continue
            seen.add(n)
            if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] >= 200: r[k] = n.image; break
            for i in n.inputs: st += [l.from_node for l in i.links]
    return r
RULE = [("daylight", "head"), ("rearlights", "tail"), ("^white body metal$", "paint"), ("headlightglass|headlight glass|glass_head|glass_back|^glasses?_?h", "lens"), ("tailight|taillight|brakelight|back_lamp|backlight|backights.red|red light|chrome red|metal-red|back light neon|red glass", "tail"),
 ("signal|orange|indicat", "amber"), ("led tube|emissive|headlights|^headlight$|chrome white|white glass", "head"), ("number|plate", "plate"), ("paint 2", "paint2"), ("paint|body 01", "paint"), ("windshield|wind|window|glass", "glass"),
 ("tire|tyre|rubber wheel", "rubber"), ("caliper|brake", "brake"), ("disk|disc|alloy|rim", "rim"), ("mirror|chrome|metal-gray", "chrome"), ("inter|seat|leather", "interior"), ("plastic|gril|black|carbon|radiator|logo|material.044", "black")]
def classify(m):
    if not m: return "black"
    n = m.name.lower()
    if K == "suv" and "reflective" in n: return "black"
    if K == "gt" and n.startswith("headlight glass"): return "lens"
    for rx, c in RULE:
        if re.search(rx, n): return c
    b = bsdf_of(m)
    if not b: return "black"
    if b.type == 'BSDF_GLASS': return "lens"
    if b.type == 'EMISSION': return "head"
    s = b.inputs.get("Base Color") or b.inputs.get("Color"); c = s.default_value; L = .3*c[0]+.6*c[1]+.1*c[2]
    if b.type == 'BSDF_PRINCIPLED':
        if b.inputs["Transmission Weight"].default_value > .4 or b.inputs["Alpha"].default_value < .7: return "glass" if L < .4 else "lens"
        if b.inputs["Metallic"].default_value > .5 and L > .15: return "chrome" if b.inputs["Roughness"].default_value < .25 else "rim"
    if c[0] > .3 and c[1] < .12: return "tail"
    return "black" if L < .2 else "rim"
TEXTURED = K in ("kombi", "van", "police", "truck"); texm = {}
def conv(m):
    if TEXTURED and m:
        t = tex_of(m); nm = m.name.lower()
        if "c" in t and not re.search("glass|window|light", nm):
            if m.name not in texm:
                q = bpy.data.materials.new("tex_"+re.sub(r"\W+", "_", m.name)); q.use_nodes = True; nt = q.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
                def im(i, nc):
                    x = nt.nodes.new("ShaderNodeTexImage"); x.image = i
                    if nc: i.colorspace_settings.name = "Non-Color"
                    return x.outputs[0]
                nt.links.new(im(t["c"], 0), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .5
                if "n" in t:
                    nn = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(im(t["n"], 1), nn.inputs["Color"]); nt.links.new(nn.outputs[0], b.inputs["Normal"])
                if "r" in t: nt.links.new(im(t["r"], 1), b.inputs["Roughness"])
                if "m" in t: nt.links.new(im(t["m"], 1), b.inputs["Metallic"])
                texm[m.name] = q
            return texm[m.name]
        if "glass" in nm or "window" in nm: return smat("tail" if "red" in nm else "lens" if K == "police" and nm == "glass" else "glass")
        if "light" in nm: return smat("head")
    return smat(classify(m))

# ---- gather geometry
dg0 = bpy.context.evaluated_depsgraph_get(); src_obs = []
base_t = 0
for o in list(bpy.context.scene.objects):
    if o.type not in ('MESH', 'CURVE') or o.hide_render: continue
    if o.type == 'MESH' and any(m.type == 'NODES' for m in o.modifiers) and len(o.data.polygons) == 0: continue
    for m in o.modifiers:
        if m.type == 'SUBSURF': m.levels = 1 if K in ("exec","gt","muscle") and len(o.data.polygons) < 900 else 0; m.render_levels = m.levels
    src_obs.append(o)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); mats = []; mi = {}; log = {}
for o in src_obs:
    ev = o.evaluated_get(dg)
    try: me = ev.to_mesh()
    except RuntimeError: continue
    if not me or not me.polygons: continue
    if K == "suv" and o.name in ("Cylinder.004", "Plane.061"): continue
    MW = o.matrix_world; flip = MW.determinant() < 0
    vs = [bm.verts.new(MW @ v.co) for v in me.vertices]; uv = me.uv_layers.active.data if me.uv_layers.active else None
    sm = [ms.material for ms in o.material_slots] or [None]
    for p in me.polygons:
        m = sm[min(p.material_index, len(sm)-1)]; q = conv(m); log.setdefault(m.name if m else None, q.name)
        if q.name not in mi: mi[q.name] = len(mats); mats.append(q)
        idx = list(p.vertices); li = list(p.loop_indices)
        if flip: idx.reverse(); li.reverse()
        try: f = bm.faces.new([vs[i] for i in idx])
        except ValueError: continue
        f.material_index = mi[q.name]; f.smooth = True
        if uv:
            for l, i in zip(f.loops, li): l[uvl].uv = uv[i].uv
    ev.to_mesh_clear()
print("MATS", K, log, flush=True)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0002)
bm.verts.ensure_lookup_table(); bm.verts.index_update()
# ---- islands -> wheels
lab = [-1]*len(bm.verts); isl = []
for v in bm.verts:
    if lab[v.index] >= 0: continue
    st = [v]; lab[v.index] = len(isl); mem = []
    while st:
        a = st.pop(); mem.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if lab[b.index] < 0: lab[b.index] = len(isl); st.append(b)
    P = np.array([tuple(x.co) for x in mem]); isl.append((mem, P.min(0), P.max(0)))
ty = []
for mem, lo, hi in isl:
    d = hi-lo
    if .52 < d[1] < .85 and abs(d[1]-d[2]) < .05 and .12 < d[0] < .42 and abs((lo[0]+hi[0])/2) > .5: ty.append(((lo+hi)/2, max(d[1], d[2])/2))
corner = {}
ys = sorted(c[1] for c, r in ty)
if len(ty) < 4: print("TYRES?", [(c.round(2), round(r,2)) for c, r in ty])
mid = (ys[0]+ys[-1])/2
if K == "super":
    ty = []
    for o in src_obs:
        if re.search("^Wheel.*Rim$", o.name):
            p = np.array([tuple(o.matrix_world @ Vector(q)) for q in o.bound_box]); lo, hi = p.min(0), p.max(0); ty.append(((lo+hi)/2, .384))
    mid = sum(c[1] for c, r in ty)/len(ty); print("RIMS", [(c.round(2).tolist(), round(r, 3)) for c, r in ty])
for tag, f in (("FL", lambda c: c[1] < mid and c[0] > 0), ("FR", lambda c: c[1] < mid and c[0] < 0), ("RL", lambda c: c[1] > mid and c[0] > 0), ("RR", lambda c: c[1] > mid and c[0] < 0)):
    g = [(c, r) for c, r in ty if f(c)]
    if g: corner[tag] = max(g, key=lambda a: a[1])
if "FL" not in corner and "FR" in corner: pass
for a, b in (("FL","FR"),("FR","FL"),("RL","RR"),("RR","RL")):
    if a not in corner and b in corner: c, r = corner[b]; corner[a] = (np.array([-c[0], c[1], c[2]]), r)
print("WHEELS", K, {k: (c.round(3).tolist(), round(r, 3)) for k, (c, r) in corner.items()}, flush=True)
own = [None]*len(isl)
for i, (mem, lo, hi) in enumerate(isl):
    for tag, (c, r) in corner.items():
        if (lo[0]+hi[0])/2*c[0] > 0 and min(abs(lo[0]), abs(hi[0])) > .42 and max(math.hypot(y-c[1], z-c[2]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])) < r*1.45 \
           and max(math.hypot(v.co.y-c[1], v.co.z-c[2]) for v in mem) < r*1.03: own[i] = tag
if K == "spider":      # stray display geometry far from the car
    ys = [c[1] for c, r in corner.values()]
    for i, (mem, lo, hi) in enumerate(isl):
        if lo[1] < min(ys)-1.15 or hi[1] > max(ys)+1.15: own[i] = "x"
yc = sum(c[1] for c, r in corner.values())/len(corner); z0 = min(c[2]-r for c, r in corner.values()); shift = Vector((0, -yc, -z0))
def tri(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def part(name, keep, origin):
    b = bm.copy(); b.verts.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[v for v in b.verts if not keep(lab[v.index])], context='VERTS')
    for v in b.verts: v.co = v.co+shift-origin
    if name == "body" and K == "lada":     # clean cut lines so a taxi can carry two colours
        pi = mi["cof_paint"]
        for y in (-.80, 1.06):
            g = [f for f in b.faces if f.material_index == pi]; g += list({e for f in g for e in f.edges})+list({v for f in g for v in f.verts})
            bmesh.ops.bisect_plane(b, geom=g, plane_co=(0, y, 0), plane_no=(0, 1, 0), dist=1e-4)
        if "cof_paint2" not in mi: mi["cof_paint2"] = len(mats); mats.append(smat("paint2"))
        for f in b.faces:
            if f.material_index == pi and not (-.80 < f.calc_center_median().y < 1.06): f.material_index = mi["cof_paint2"]
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = origin; return o
sc = bpy.data.scenes.new("out"); bpy.context.window.scene = sc; coll = sc.collection
def dec(o, n):
    t = tri(o)
    if t > n:
        m = o.modifiers.new("d", 'DECIMATE'); m.ratio = n/t; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d")
    for w in (.004, .008, .014):       # loose shells stop the collapse: weld them and go again
        t = tri(o)
        if t < n*1.3: break
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=w); b.to_mesh(o.data); b.free(); t = tri(o)
        if t > n: m = o.modifiers.new("d", 'DECIMATE'); m.ratio = n/t; bpy.ops.object.modifier_apply(modifier="d")
def finish(o, ang=40):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.material_slot_remove_unused(); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
body = part("body", lambda l: own[l] is None, Vector((0, 0, 0))); t0 = tri(body); dec(body, 52000)
low = body.copy(); low.data = body.data.copy(); low.name = "body_lod1"; coll.objects.link(low); dec(low, 7000)
finish(body); finish(low, 60)
info = dict(wheels={}); wt = 0
master = None
for tag, (c, r) in corner.items():
    org = Vector(c.tolist())+shift
    has = any(o == tag for o in own)
    w = part("wheel_"+tag, lambda l, tag=tag: own[l] == tag, org)
    if tri(w) < 200 and master:      # model shipped one side only: mirror
        bpy.data.objects.remove(w); w = master.copy(); w.data = master.data.copy(); w.name = "wheel_"+tag; coll.objects.link(w); w.location = org; w.rotation_euler = (0, 0, math.pi if master["sx"]*org.x < 0 else 0)
    else: dec(w, 5200); finish(w)
    w["sx"] = 1 if org.x > 0 else -1
    if not master: master = w
    wt = tri(w); info["wheels"][tag] = [round(v, 3) for v in org]; info["wr"] = round(r, 3)
P = np.array([tuple(v.co) for v in body.data.vertices])
info.update(W=round(float(np.ptp(P[:,0])), 2), L=round(float(np.ptp(P[:,1])), 2), H=round(float(P[:,2].max()), 2), y0=round(float(P[:,1].min()), 2), y1=round(float(P[:,1].max()), 2))
sx, sy, sz = SEAT[K]; info["seat"] = [sx, round(sy if K in ("truck","pickup","concept","cross","rally","coupe","royal","spider") else sy-yc, 2), round(sz-z0, 2)]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=f"{OUT}/{K}.glb", export_format='GLB', use_selection=True, use_active_scene=True, export_animations=False, export_apply=True, export_image_format='WEBP', export_image_quality=85)
info = json.loads(json.dumps(info, default=float)); json.dump(info, open(f"{OUT}/{K}.json", "w"))
print("CAR", K, "src", t0, "body", tri(body), "lod", tri(low), "wheel", wt, "mats", len(body.material_slots), info, flush=True)
