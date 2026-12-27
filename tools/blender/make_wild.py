# Trees, rocks and farm buildings for the inland states. blender -b --factory-startup -P make_wild.py -- <out.glb> <preview.png>
import bpy, sys, math, random
from mathutils import Vector, noise
out, prev = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def lin(h): return tuple(((int(h[i:i+2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)) + (1,)
mats = {}
def mat(two):
    k = 'leaf' if two else 'solid'
    if k not in mats:
        m = bpy.data.materials.new(k); m.use_nodes = True; m.use_backface_culling = not two; n = m.node_tree.nodes; a = n.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .9; m.node_tree.links.new(a.outputs['Color'], b.inputs['Base Color']); mats[k] = m
    return mats[k]
class M:
    def __init__(s): s.v = []; s.f = []; s.c = []; s.t = []
    def tri(s, pts, col, two=False):
        i = len(s.v); s.v += [tuple(p) for p in pts]; s.f.append(tuple(range(i, i + len(pts)))); s.c += (col if isinstance(col, list) else [col] * len(pts)); s.t.append(two)
    def tube(s, path, col, n=8, cap=True):
        rings = []
        for k, (p, r) in enumerate(path):
            d = (Vector(path[min(k + 1, len(path) - 1)][0]) - Vector(path[max(0, k - 1)][0])).normalized(); u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); w = u.cross(d)
            rings.append([Vector(p) + (u * math.cos(a) + w * math.sin(a)) * r for a in [j / n * math.tau for j in range(n)]])
        for a, b in zip(rings, rings[1:]):
            for j in range(n): s.tri([a[j], b[j], b[(j + 1) % n], a[(j + 1) % n]], col)
        if cap: s.tri(rings[-1][::-1], col)
    def box(s, x0, y0, z0, x1, y1, z1, col):
        p = lambda a, b, c: (x1 if a else x0, y1 if b else y0, z1 if c else z0)
        for q in [[(0,0,0),(1,0,0),(1,0,1),(0,0,1)], [(1,1,0),(0,1,0),(0,1,1),(1,1,1)], [(1,0,0),(1,1,0),(1,1,1),(1,0,1)], [(0,1,0),(0,0,0),(0,0,1),(0,1,1)], [(0,0,1),(1,0,1),(1,1,1),(0,1,1)]]: s.tri([p(*c) for c in q], col)
    def build(s, name, smooth=False):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); two = any(s.t); me.materials.append(mat(False))
        if two: me.materials.append(mat(True))
        for p, t in zip(me.polygons, s.t): p.material_index = 1 if t else 0; p.use_smooth = smooth
        a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(s.c): a.data[i].color = c
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def mul(c, k): return (c[0] * k, c[1] * k, c[2] * k, 1)
R = random.Random(5)
def pine(name, H, rad, tiers, green, bare):
    m = M(); bark = lin('#5a4331'); m.tube([((0, 0, -.6), .34), ((0, 0, H * .5), .2), ((.05, 0, H * .97), .03)], bark, 7)
    for t in range(tiers):
        f = t / (tiers - 1); z = H * (bare + (1 - bare) * f * .97); r = rad * (1 - f) ** .85 + .18; n = max(5, int(11 - 5 * f)); off = R.random() * 7
        for k in range(n):
            a = off + k / n * math.tau + R.uniform(-.16, .16); L = r * R.uniform(.82, 1.12); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); w = L * .36; dr = -.34 - .16 * (1 - f)
            base = Vector((0, 0, z)); mid = base + d * L * .55 + Vector((0, 0, L * dr * .35)); tip = base + d * L + Vector((0, 0, L * dr)); g = mul(green, R.uniform(.8, 1.2)); dk = mul(g, .34)
            for e in (1, -1): # folded branch with a ragged edge
                q = [base + s * e * w * .1, mid + s * e * w + Vector((0, 0, -w * .38)), mid + d * L * .1 + s * e * w * .55 + Vector((0, 0, -w * .1)), base + d * L * .82 + s * e * w * .62 + Vector((0, 0, L * dr * .9 - w * .2)), tip]
                m.tri([base, q[1], q[2]], [dk, g, g], True); m.tri([base, q[2], tip], [dk, g, mul(g, 1.35)], True); m.tri([q[2], q[3], tip], [g, mul(g, 1.2), mul(g, 1.35)], True)
    return m.build(name)
pine('pine_a', 13.5, 2.9, 16, lin("#4c6b3c"), .13); pine("pine_b", 17, 2.5, 18, lin('#3f5f42'), .24)
def cactus():
    m = M(); g = lin('#5f7d46')
    def limb(pts, n=12):
        rings = []
        for k, (p, r) in enumerate(pts): rings.append([(p[0] + math.cos(j / n * math.tau) * r * (1 if j % 2 else .8), p[1] + math.sin(j / n * math.tau) * r * (1 if j % 2 else .8), p[2]) for j in range(n)])
        for a, b in zip(rings, rings[1:]):
            for j in range(n): c = mul(g, 1.15 if j % 2 else .7); e = mul(g, .7 if j % 2 else 1.15); m.tri([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]], [c, e, e, c])
        m.tri(rings[-1], g)
    limb([((0, 0, -.4), .3), ((0, 0, 1.5), .34), ((0, 0, 4), .33), ((0, 0, 5.1), .28), ((0, 0, 5.45), .1)])
    for s, z, h in ((1, 1.9, 2.2), (-1, 2.6, 1.7)):
        m.tube([((0, 0, z), .19), ((s * .7, 0, z + .05), .2), ((s * .98, 0, z + .3), .2)], mul(g, .9), 9, False); limb([((s * 1, 0, z + .22), .2), ((s * 1.02, 0, z + h * .8), .21), ((s * 1.02, 0, z + h), .17), ((s * 1.02, 0, z + h + .18), .05)])
    return m.build('cactus')
cactus()
def rock(name, cols, sx, sy, sz, layers):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); me = bpy.data.meshes.new(name)
    for v in bm.verts:
        p = v.co.copy(); q = p + noise.noise_vector(p * 1.3 + Vector((sx, 3, sz))) * .42 + noise.noise_vector(p * 3.1) * .13; z = q.z
        if layers: z = round(z * 5) / 5 * .7 + z * .3; w = 1.16 - .2 * z + (.09 if int(round(q.z * 5)) % 2 else -.05); q.x *= w; q.y *= w
        v.co = Vector((q.x * sx, q.y * sy, (z + .55) * sz))
    bm.to_mesh(me); bm.free(); me.materials.append(mat(False)); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices): k = int((v.co.z / sz + 1) * 5.5) % len(cols) if layers else 0; a.data[i].color = mul(lin(cols[k]), .82 + .35 * noise.noise(v.co * 1.7) + .15)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
rock('redrock', ['#a9552f', '#c47644', '#8c4226', '#d08a57'], 2.1, 1.7, 2, True); rock('boulder', ['#7d7f7a'], 1.5, 1.25, 1.1, False)
def sage():
    m = M()
    for k in range(34):
        a = R.random() * math.tau; e = R.uniform(.35, 1.35); L = R.uniform(.45, .85); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s = Vector((-math.sin(a), math.cos(a), 0)) * .09; c = mul(lin('#8a9268'), R.uniform(.7, 1.2)); m.tri([-s * .4, s * .4, d * L * .7 + s, d * L, d * L * .7 - s], [mul(c, .4), mul(c, .4), c, mul(c, 1.2), c], True)
    m.build('sage')
sage()
def barn():
    m = M(); red = lin('#8e2a20'); wh = lin('#e9e4d8'); rf = lin('#5c6166'); W, D, H = 6, 9, 5
    prof = [(-W, 0), (-W, H), (-W * .68, H + 2.7), (0, H + 4.1), (W * .68, H + 2.7), (W, H), (W, 0)]
    for y, s in ((-D, 1), (D, -1)): m.tri([(x, y, z) for x, z in (prof[::-1] if s < 0 else prof)][::-1], red)
    for s in (-1, 1): m.tri([(s * W, -D * s, 0), (s * W, D * s, 0), (s * W, D * s, H), (s * W, -D * s, H)], red)
    e = [(-W - .45, H - .35), (-W * .68, H + 2.85), (0, H + 4.3), (W * .68, H + 2.85), (W + .45, H - .35)]
    for (a, b), (c, d) in zip(e, e[1:]): m.tri([(a, -D - .5, b), (c, -D - .5, d), (c, D + .5, d), (a, D + .5, b)][::-1], rf); m.tri([(a, -D - .5, b - .12), (c, -D - .5, d - .12), (c, D + .5, d - .12), (a, D + .5, b - .12)], rf)
    for y, s in ((-D - .05, -1), (D + .05, 1)): # doors with white frames and a cross
        q = lambda x0, z0, x1, z1, c, o=0: m.box(x0, min(y, y + s * (.05 + o)), z0, x1, max(y, y + s * (.05 + o)), z1, c)
        q(-2.4, 0, 2.4, 3.9, mul(red, .75)); q(-2.6, 3.8, 2.6, 4.1, wh, .05); q(-2.6, 0, -2.3, 4, wh, .05); q(2.3, 0, 2.6, 4, wh, .05); q(-.12, 0, .12, 4, wh, .05); q(-1, 5.9, 1, 7.7, lin('#1c1512'), .02); q(-1.15, 7.6, 1.15, 7.85, wh, .06); q(-1.15, 5.75, 1.15, 6, wh, .06)
        for sx in (-1, 1): a, b = sx * .2, sx * 2.25; yy = y + s * .12; pts = [(a, yy, .15), (a, yy, .5), (b, yy, 3.75), (b, yy, 3.4)]; m.tri(pts, wh, True)
    for s in (-1, 1):
        for y in (-5.5, 0, 5.5): m.box(min(s * W, s * (W + .07)), y - .7, 2, max(s * W, s * (W + .07)), y + .7, 3.3, wh); m.box(min(s * W, s * (W + .1)), y - .55, 2.15, max(s * W, s * (W + .1)), y + .55, 3.15, lin('#20262b'))
    m.build('barn')
barn()
def silo():
    m = M(); n = 18
    for x, h, r in ((0, 13, 2.4), (5.4, 10.5, 2.1)):
        for k in range(int(h / 1.1)): z = k * 1.1; c = mul(lin('#b4b9bb'), 1 if k % 2 else .84); m.tube([((x, 0, z), r), ((x, 0, z + 1.1), r)], c, n, False)
        z = int(h / 1.1) * 1.1; m.tube([((x, 0, z), r + .12), ((x, 0, z + .9), r * .72), ((x, 0, z + 1.5), .25)], lin('#8b9296'), n)
        m.box(x - .3, -r - .28, 0, x + .3, -r, z, lin('#6d7478'))
    m.build('silo')
silo()
def lattice(m, b, t, H, c, w=.09, legs=4):
    for i in range(4):
        a0, a1 = [math.pi / 4 + (i + j) * math.pi / 2 for j in (0, 1)]; P = lambda a, f: Vector((math.cos(a), math.sin(a), 0)) * (b + (t - b) * f) + Vector((0, 0, H * f)); m.tube([(P(a0, 0), w), (P(a0, 1), w)], c, 4, False)
        for k in range(legs): f, g = k / legs, (k + 1) / legs; m.tube([(P(a0, f), w * .5), (P(a1, g), w * .5)], c, 3, False); m.tube([(P(a0, g), w * .5), (P(a1, g), w * .5)], c, 3, False)
def windpump():
    m = M(); c = lin('#8d9296'); lattice(m, 1.6, .3, 9.5, c); m.tube([((0, .9, 9.9), .14), ((0, -.7, 9.9), .14)], c, 6)
    for k in range(16):
        a = k / 16 * math.tau; d = Vector((math.cos(a), 0, math.sin(a))); s = Vector((-d.z, .25, d.x)); o = Vector((0, -.75, 9.9)); m.tri([o + d * .45 - s * .1, o + d * .45 + s * .1, o + d * 1.95 + s * .3, o + d * 1.95 - s * .3], lin('#c9cdcf'), True)
    m.tri([(0, .9, 9.75), (0, 1.9, 9.4), (0, 2.7, 9.4), (0, 2.7, 10.4), (0, 1.9, 10.4), (0, .9, 10.05)], lin('#a8372a'), True); m.build('windpump')
windpump()
def watertower():
    m = M(); c = lin('#6f777c'); lattice(m, 3.6, 2.6, 13, c, .16, 3); w = lin('#dfe3e2'); m.tube([((0, 0, 11.6), .8), ((0, 0, 12.6), 2.6), ((0, 0, 13.6), 3.5), ((0, 0, 17), 3.5)], w, 20, False); m.tube([((0, 0, 17), 3.7), ((0, 0, 18.7), 1.2), ((0, 0, 19.1), .1)], lin('#a03a2c'), 20); m.tube([((0, 0, 0), .35), ((0, 0, 12), .35)], w, 8, False); m.build('watertower')
watertower()
def pole():
    m = M(); w = lin('#5e4a38'); m.tube([((0, 0, -.5), .17), ((0, 0, 9.6), .12)], w, 7); m.box(-1.35, -.08, 8.7, 1.35, .08, 8.88, w)
    for x in (-1.2, -.6, .6, 1.2): m.tube([((x, 0, 8.88), .05), ((x, 0, 9.08), .05)], lin('#3f5b52'), 6)
    m.build('pole')
pole()
def board():
    m = M(); s = lin('#4a4f55')
    for x in (-3, 3): m.box(x - .16, -.16, -1, x + .16, .16, 4.2, s)
    m.box(-5.2, -.2, 3.6, 5.2, .2, 8.4, s); m.box(-5.2, .2, 3.4, 5.2, 1.1, 3.5, s); m.build('board')
board()
def fence():
    m = M(); w = lin('#e6e1d6')
    for x in (0, 2, 4): m.box(x - .07, -.07, -.3, x + .07, .07, 1.25, w)
    for z in (.4, .75, 1.08): m.box(0, -.04, z - .07, 6, .04, z + .07, w)
    m.build('fence')
fence()
def bale():
    m = M(); c = lin('#c9a552'); m.tube([((0, -.65, .72), .74), ((0, .65, .72), .74)], c, 16); m.tri([(math.cos(-k / 16 * math.tau) * .74, -.65, .72 + math.sin(-k / 16 * math.tau) * .74) for k in range(16)], mul(c, .85), True); m.build('bale')
bale()
obs = list(bpy.context.collection.objects)
for o in obs: print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
x = 0
for o in sorted(obs, key=lambda o: o.name): w = o.dimensions.x / 2 + 1.2; x += w; o.location.x = x; x += w
sc = bpy.context.scene; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = x + 2; cam.location = (x / 2, -60, 20); cam.rotation_euler = (math.radians(78), 0, 0)
bpy.ops.mesh.primitive_plane_add(size=400); su = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); su.data.energy = 4; su.rotation_euler = (.8, .3, .4); sc.collection.objects.link(su); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .65, .8, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.render.resolution_x = 1800; sc.render.resolution_y = 460; sc.render.filepath = prev; bpy.ops.render.render(write_still=True)
