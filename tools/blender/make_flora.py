# Trees and bushes. Trunks and branches come from the Sapling Tree Gen extension; crowns are leaf cards lit like a soft ball.
# blender -b --factory-startup -P make_flora.py -- <plants.webp> <out.glb> <preview.png>
import bpy, sys, math, random, addon_utils
from mathutils import Vector, noise
tex, out, prev = sys.argv[sys.argv.index('--') + 1:][:3]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
addon_utils.enable('bl_ext.blender_org.sapling_tree_gen')
def lin(h): return tuple(((int(h[i:i+2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)) + (1,)
def material(name, image):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'
    if image:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex, check_existing=True); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(a.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color']); g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .45; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Alpha'])
    else: nt.links.new(a.outputs[0], b.inputs['Base Color'])
    return m
BARK, CARD = material('bark', 0), material('card', 1); R = random.Random(3)
class T:
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.c = []; s.n = []; s.m = []
    def quad(s, pts, uv, cols, ns):
        i = len(s.v); s.v += [tuple(p) for p in pts]; s.uv += uv; s.c += cols; s.n += [tuple(n) for n in ns]; s.f.append(tuple(range(i, i + len(pts)))); s.m.append(1)
    def wood(s, me, col, zt=1):
        i = len(s.v)
        for v in me.vertices: k = .75 + .5 * noise.noise(v.co * 3); s.v.append(tuple(v.co)); s.uv.append((0, 0)); s.c.append((col[0] * k, col[1] * k, col[2] * k, 1)); s.n.append(tuple(v.normal))
        for p in me.polygons: s.f.append(tuple(i + q for q in p.vertices)); s.m.append(0)
    def build(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.materials.append(BARK); me.materials.append(CARD); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(s.c): a.data[i].color = c
        u = me.uv_layers.new(name='UVMap')
        for p, m in zip(me.polygons, s.m): p.material_index = m; p.use_smooth = True
        for l in me.loops: u.data[l.index].uv = s.uv[l.vertex_index]
        me.normals_split_custom_set_from_vertices(s.n); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.calc_loop_triangles(); print('TREE', name, len(me.loop_triangles), [round(q, 1) for q in o.dimensions], flush=True); return o
CELL = lambda i, x0=0, x1=1, y0=0, y1=1: [((i % 2 + u) * .5, 1 - (i // 2 + 1 - v) * .5) for u, v in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
def crown_card(t, p, size, c, lo, hi, tint, dark):
    n = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .7))).normalized(); u = n.orthogonal().normalized(); a = R.random() * 6.28; v = n.cross(u); u, v = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a); q = [p + (u * i + v * j) * size / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; cs = []; ns = []
    for k in q:
        f = max(0, min(1, (k.z - lo) / (hi - lo))); e = min(1, (k - c).length / ((hi - lo) * .55)); s = dark + (1 - dark) * (.55 * f + .45 * e); cs.append((tint[0] * s, tint[1] * s, tint[2] * s, 1)); d = k - c; d.z += (hi - lo) * .22; ns.append(d.normalized())
    t.quad(q, CELL(0), cs, ns)
def broad(name, seed, H, base, shape, cards, size, tint, bark, ratio=.018, split=.2):
    before = set(bpy.data.objects); bpy.ops.curve.tree_add(do_update=True, seed=seed, bevel=True, bevelRes=0, resU=1, levels=3, scale=H, scaleV=0, baseSize=base, shape=shape, ratio=ratio, ratioPower=1.25, branches=(0, 22, 7, 0), length=(1, .42, .55, .4), curveRes=(6, 4, 2, 1), segSplits=(split, .1, 0, 0), splitAngle=(22, 18, 0, 0), downAngle=(90, 58, 46, 45), curve=(0, -30, -20, 0), curveV=(30, 60, 60, 0), rootFlare=1.35, showLeaves=False, prune=False)
    new = [o for o in bpy.data.objects if o not in before]; cu = next(o for o in new if o.type == 'CURVES'); tr = next(o for o in new if o.type == 'MESH'); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(tr.evaluated_get(bpy.context.evaluated_depsgraph_get())); pts = []
    for sp in cu.data.curves:
        P = [Vector(b.position) for b in sp.points]
        if len(P) < 2: continue
        if P[-1].z > H * base * .9: pts += [P[-1], P[len(P) // 2]] if len(P) > 2 else [P[-1]]
    for o in new: bpy.data.objects.remove(o)
    tmp = bpy.data.objects.new('tmp', me); bpy.context.collection.objects.link(tmp); d = tmp.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, 620 / max(1, len(me.polygons) * 2)); bpy.context.view_layer.update(); lo_me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp)
    t = T(); t.wood(lo_me, lin(bark)); R.shuffle(pts); pts = pts[:cards]
    while len(pts) < cards: q = R.choice(pts); pts.append(q + Vector((R.gauss(0, .5), R.gauss(0, .5), R.gauss(0, .4))) * size * .5)
    lo, hi = min(p.z for p in pts) - size * .4, max(p.z for p in pts) + size * .4; c = sum(pts, Vector()) / len(pts)
    for p in pts: crown_card(t, p, size * R.uniform(.8, 1.25), c, lo, hi, [x * R.uniform(.86, 1.14) for x in tint], .3)
    return t.build(name)
def conifer(name, H, rad, tiers, per, bare, tint, droop):
    t = T(); n = 7; rings = 6; ve = []; fa = []
    for k in range(rings + 1): f = k / rings; r = H * .0125 * (1 - f) ** .8 + .02; ve += [(math.cos(a) * r * (1.5 if k == 0 else 1), math.sin(a) * r * (1.5 if k == 0 else 1), H * .97 * f - (.4 if k == 0 else 0)) for a in [j / n * math.tau for j in range(n)]]
    for k in range(rings):
        for j in range(n): fa.append((k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j))
    me = bpy.data.meshes.new('w'); me.from_pydata(ve, [], fa); me.update(); t.wood(me, lin('#4d3a2b')); off = 0
    for k in range(tiers):
        f = k / (tiers - 1); z = H * (bare + (1 - bare) * f ** .93 * .97); r = rad * (1 - f) ** .8 + rad * .1; m = max(4, round(per * (1 - f * .45))); off += 1.1
        for j in range(m):
            a = off + (j + R.uniform(-.25, .25)) / m * math.tau; L = r * R.uniform(.82, 1.12); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); W = L * .74; dz = -L * droop * R.uniform(.75, 1.2) + L * .25 * f; b = Vector((0, 0, z)); mid = b + d * L * .52 + Vector((0, 0, dz * .3 + L * .07)); tip = b + d * L + Vector((0, 0, dz)); sag = Vector((0, 0, -L * .36)); tn = [x * R.uniform(.82, 1.12) for x in tint]; col = lambda e: tuple(x * (.3 + .7 * e) * (.72 + .28 * f) for x in tn) + (1,)
            up = lambda e: (d * (.35 + .6 * e) + Vector((0, 0, .75))).normalized(); sd = lambda e, q: (up(e) + s * q * .5).normalized(); g = lambda i, j: ((.5 + i) * .5, 1 - (1 - j) * .5); U = lambda i, j: (((1 + i) * .5), .5 + j * .5)
            for q in (-1, 1): # each branch is folded along its stem like a roof
                pts = [b, b + s * q * W * .5 + sag * .4, mid + s * q * W * .5 + sag, mid]; pts2 = [mid, mid + s * q * W * .5 + sag, tip + s * q * W * .5 + sag, tip]; e0, e1, e2 = .05, .55, 1
                if q < 0: pts.reverse(); pts2.reverse()
                u1 = [U(.5, 0), U(.5 + q * .5, 0), U(.5 + q * .5, .52), U(.5, .52)]; u2 = [U(.5, .52), U(.5 + q * .5, .52), U(.5 + q * .5, 1), U(.5, 1)]; c1 = [col(e0), col(e0 + .15), col(e1), col(e1 * .9)]; c2 = [col(e1 * .9), col(e1), col(e2), col(e2)]; n1 = [up(0), sd(0, q), sd(.5, q), up(.5)]; n2 = [up(.5), sd(.5, q), sd(1, q), up(1)]
                if q < 0: [x.reverse() for x in (u1, u2, c1, c2, n1, n2)]
                t.quad(pts, u1, c1, n1); t.quad(pts2, u2, c2, n2)
    top = Vector((0, 0, H * .93))
    for a in (0, 1.57): s = Vector((math.cos(a), math.sin(a), 0)) * H * .035; t.quad([top - s, top + s, top + s + Vector((0, 0, H * .09)), top - s + Vector((0, 0, H * .09))], [((1 + u) * .5, .5 + v * .5) for u, v in ((.2, .3), (.8, .3), (.8, 1), (.2, 1))], [tuple(tint) + (1,)] * 4, [(0, 0, 1)] * 4)
    return t.build(name)
def bush(name, r, h, cards, size, tint):
    t = T(); c = Vector((0, 0, h * .3))
    for k in range(cards): a = R.random() * 6.28; e = R.random() ** .5; p = Vector((math.cos(a) * r * e, math.sin(a) * r * e, h * (.2 + .75 * (1 - e * e) * R.uniform(.7, 1)))); crown_card(t, p, size * R.uniform(.8, 1.2), c, 0, h * 1.1, [x * R.uniform(.88, 1.12) for x in tint], .32)
    return t.build(name)
obs = [broad('oak', 4, 8.2, .28, '4', 135, 2.7, (.78, .84, .66), '#5b4a3a', .026, .3), broad('maple', 9, 10.5, .32, '1', 145, 2.6, (.92, .98, .7), '#6a5846', .02, .15), broad('birch', 15, 9.5, .3, '7', 120, 1.9, (1.1, 1.12, .72), '#cfc9ba', .012, .1), broad('autumn', 21, 8.8, .3, '4', 130, 2.5, (1.75, .82, .38), '#5a4636', .02, .2),
 conifer('pine_a', 14, 3.3, 21, 9, .17, (1.0, 1.12, .92), .78), conifer('pine_b', 18, 3.0, 25, 9, .18, (.84, 1.04, .98), .7), bush('bush', 1.0, 1.35, 34, 1.15, (.82, .92, .62))]
for i, o in enumerate(obs): o.location.x = i * 8 - 24
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); cam.location = (0, -62, 8.5); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.lens = 34; sc.camera = cam; sc.render.resolution_x = 1500; sc.render.resolution_y = 520; sc.render.filepath = prev; bpy.ops.render.render(write_still=True)
for o in obs: o.location.x = 0
bpy.ops.object.select_all(action='DESELECT')
for o in obs: o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
for m in (CARD,): # the page loads the picture itself, so the file stays small
    for n in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']: m.node_tree.nodes.remove(n)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, use_selection=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_attributes=False)
