"""blender -b --disable-autoexec -P import_craft.py -- <cache_dir> <out_dir> <id>   Aircraft, boats, weapons and props: one mesh per moving part, front = -Y, compact textures."""
import bpy, bmesh, sys, os, re, json, math
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--")+1:]; C, OUT, K = A; os.makedirs(OUT, exist_ok=True)
R = lambda *r: Matrix([list(x)+[0] for x in r]+[[0,0,0,1]]); I = Matrix.Identity(4)
# rotation, scale, triangle budgets (near, far), texture size, objects to leave out, objects that spin, origin
CFG = dict(cessna=(I, 1, 34000, 5000, 1024, "$^", "^engine$", None), airliner=(Matrix.Rotation(math.pi/2, 4, 'Z'), .52, 36000, 5000, 1024, "Text|logo", "$^", None), jetski=(I, 1, 24000, 3500, 512, "Logo|logo|decal|path635", "$^", None),
 motorboat=(I, 1, 9000, 2500, 512, "$^", "$^", None), launch=(Matrix.Rotation(-math.pi/2, 4, 'Z'), 1, 9000, 4000, 1024, "$^", "$^", None), cone=(I, .8, 700, 300, 256, "$^", "$^", None),
 w_pistol=(R((0,0,1),(0,-1,0),(1,0,0)), .8, 3900, 900, 512, "$^", "$^", 0), w_revolver=(R((0,0,1),(1,0,0),(0,1,0)), .9, 5000, 900, 512, "$^", "$^", 0), w_smg=(I, 1, 6000, 1200, 512, "Sight|Silent", "$^", 0), w_rifle=(I, 1, 7000, 1200, 512, "cylinder", "$^", 0),
 w_shotgun=(I, .95, 7000, 1200, 512, "$^", "$^", 0), w_sniper=(I, 1, 7000, 1200, 512, "bullet", "$^", 0))
ROT, SC, N0, N1, TX, OMIT, SPIN, ORG = CFG[K]; bpy.ops.wm.open_mainfile(filepath=f"{C}/bk2/{K}/model.blend"); M = Matrix.Scale(SC, 4) @ ROT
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
def ramp(b):
    st = [l.from_node for l in b.inputs["Base Color"].links]; seen = set()
    while st:
        n = st.pop(0)
        if n in seen: continue
        seen.add(n)
        if n.type == 'VALTORGB': e = n.color_ramp.elements; return [sum(x.color[i] for x in e)/len(e) for i in range(3)]
        if n.type == 'RGB': return list(n.outputs[0].default_value)[:3]
        for i in n.inputs: st += [l.from_node for l in i.links]
made = {}
def conv(m):
    k = m.name if m else "none"
    if k in made: return made[k]
    b = bsdf(m); q = bpy.data.materials.new("c_"+re.sub(r"\W+", "_", k)); q.use_nodes = True; nt = q.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = k.lower()
    col = [.05,.05,.055]; ro, me = .45, .2
    if b: col = ramp(b) or list(b.inputs["Base Color"].default_value)[:3]; ro = b.inputs["Roughness"].default_value; me = b.inputs["Metallic"].default_value
    if K[:2] == "w_":
        if "wood" in L: col, ro, me = [.16,.065,.025], .5, 0
        elif "metal" in L or "trigger" in L or "releaser" in L: col, ro, me = ([.32,.32,.33] if "white" in L or K == "w_revolver" else [.035,.036,.04]), .32, .85
        elif "emission" in L or "aim" in L: col = [.5,.05,.02]
    if K == "motorboat": col, ro, me = [.86,.88,.9], .3, 0
    if K == "cessna" and "material.003" in L: col, ro, me = [.88,.89,.9], .3, .05
    if "glass" in L or "window" in L: col, ro, me = [.02,.03,.04], .05, .1
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = max(.08, ro); p.inputs["Metallic"].default_value = me
    def tx(s, nc):
        i = img(b, s)
        if not i: return None
        if max(i.size) > TX: f = TX/max(i.size); i.scale(int(i.size[0]*f), int(i.size[1]*f))
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = i
        if nc: i.colorspace_settings.name = "Non-Color"
        return n.outputs[0]
    if not ("glass" in L):
        c = tx("Base Color", 0)
        if c: nt.links.new(c, p.inputs["Base Color"])
        r = tx("Roughness", 1)
        if r and c: nt.links.new(r, p.inputs["Roughness"])
        n = tx("Normal", 1)
        if n: nn = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n, nn.inputs["Color"]); nt.links.new(nn.outputs[0], p.inputs["Normal"])
    print("MAT", k, [round(x,3) for x in col], round(ro,2), bool(img(b,"Base Color")) if b else None); made[k] = q; return q
obs = [o for o in bpy.context.scene.objects if o.type in ('MESH','CURVE') and not o.hide_render and not re.search(OMIT, o.name)]
for o in obs:
    for m in o.modifiers:
        if m.type == 'SUBSURF': m.levels = min(m.levels, 1)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); parts = {}
for o in obs:
    try: me = o.evaluated_get(dg).to_mesh()
    except RuntimeError: continue
    if not me or not me.polygons: continue
    key = "spin" if re.search(SPIN, o.name) else "body"; bm, mats, uvl = parts.setdefault(key, (bmesh.new(), [], None)); uvl = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    T = M @ o.matrix_world; flip = T.determinant() < 0; vs = [bm.verts.new(T @ v.co) for v in me.vertices]; uv = me.uv_layers.active.data if me.uv_layers.active else None; sm = [s.material for s in o.material_slots] or [None]
    for p in me.polygons:
        q = conv(sm[min(p.material_index, len(sm)-1)])
        if q not in mats: mats.append(q)
        ix, li = list(p.vertices), list(p.loop_indices)
        if flip: ix.reverse(); li.reverse()
        try: f = bm.faces.new([vs[i] for i in ix])
        except ValueError: continue
        f.material_index = mats.index(q); f.smooth = True
        if uv:
            for l, i in zip(f.loops, li): l[uvl].uv = uv[i].uv
sc = bpy.data.scenes.new("out"); bpy.context.window.scene = sc; info = {}
def tri(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def fin(o, n):
    t = tri(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if t > n: m = o.modifiers.new("d", 'DECIMATE'); m.ratio = n/t; bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
allv = [v.co for bm, _, _ in parts.values() for v in bm.verts]; lo = Vector([min(v[i] for v in allv) for i in range(3)]); hi = Vector([max(v[i] for v in allv) for i in range(3)])
sh = Vector((-(lo.x+hi.x)/2, -(lo.y+hi.y)/2, -lo.z)); info["size"] = [round(hi[i]-lo[i], 3) for i in range(3)]
for k, (bm, mats, _) in parts.items():
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0001 if K[:2] == "w_" else .001)
    for v in bm.verts: v.co += sh
    org = Vector((0,0,0))
    if k == "spin":
        P = [v.co for v in bm.verts]; org = Vector([(min(p[i] for p in P)+max(p[i] for p in P))/2 for i in range(3)]); info["spin"] = [round(x, 3) for x in org]
        for v in bm.verts: v.co -= org
    me = bpy.data.meshes.new(k); bm.to_mesh(me)
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(k, me); sc.collection.objects.link(o); o.location = org
    if k == "body": l = o.copy(); l.data = me.copy(); l.name = "body_lod1"; sc.collection.objects.link(l); fin(l, N1)
    fin(o, N0 if k == "body" else 1500); info[k] = tri(o)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f"{OUT}/{K}.glb", export_format='GLB', use_selection=True, use_active_scene=True, export_animations=False, export_apply=True, export_image_format='WEBP', export_image_quality=85)
json.dump(info, open(f"{OUT}/{K}.json", "w")); print("CRAFT", K, info, os.path.getsize(f"{OUT}/{K}.glb")//1024, "KB", flush=True)
