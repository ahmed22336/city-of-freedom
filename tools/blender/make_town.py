# Small-town America: main-street shops, gas station, motel, church, houses and cabins. Fronts face -Y.
# blender -b --factory-startup -P make_town.py -- <out.glb> <preview.png>
import bpy, sys, math, random
from mathutils import Vector
out, prev = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); R = random.Random(11)
def lin(h): return tuple(((int(h[i:i+2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)) + (1,)
def mul(c, k): return (c[0] * k, c[1] * k, c[2] * k, 1)
MT = []
for k, r in (('solid', .85), ('glass', .12)):
    m = bpy.data.materials.new(k); m.use_nodes = True; m.use_backface_culling = True; n = m.node_tree.nodes; a = n.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = r; m.node_tree.links.new(a.outputs['Color'], b.inputs['Base Color']); MT.append(m)
W, K, GL = lin('#efe9dc'), lin('#2a2724'), lin('#26343c')
class M:
    def __init__(s): s.v = []; s.f = []; s.c = []; s.t = []
    def q(s, pts, col, g=0):
        i = len(s.v); s.v += [tuple(p) for p in pts]; s.f.append(tuple(range(i, i + len(pts)))); s.c += col if isinstance(col, list) else [col] * len(pts); s.t.append(g)
    def box(s, x0, y0, z0, x1, y1, z1, col, bottom=False):
        p = lambda a, b, c: (x1 if a else x0, y1 if b else y0, z1 if c else z0); lo = mul(col, .82)
        for f in [[(0,0,0),(1,0,0),(1,0,1),(0,0,1)], [(1,1,0),(0,1,0),(0,1,1),(1,1,1)], [(1,0,0),(1,1,0),(1,1,1),(1,0,1)], [(0,1,0),(0,0,0),(0,0,1),(0,1,1)]]: s.q([p(*c) for c in f], [lo, lo, col, col])
        s.q([p(0,0,1), p(1,0,1), p(1,1,1), p(0,1,1)], mul(col, 1.08))
        if bottom: s.q([p(0,1,0), p(1,1,0), p(1,0,0), p(0,0,0)], mul(col, .5))
    # one wall from a to b (seen from the right-hand side), boarded, bricked or plain
    def wall(s, a, b, z0, z1, col, kind='board', step=.28):
        n = max(1, round((z1 - z0) / step)) if kind == 'board' else 1; a, b = Vector(a), Vector(b)
        for i in range(n):
            y0, y1 = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; g = R.uniform(.94, 1.05); d = .8 if i == 0 else 1; s.q([(*a, y0), (*b, y0), (*b, y1), (*a, y1)], [mul(col, g * .74 * d), mul(col, g * .74 * d), mul(col, g), mul(col, g)] if kind == 'board' else [mul(col, .8), mul(col, .8), col, col])
    def shell(s, x0, y0, x1, y1, z0, z1, col, kind='board'):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): s.wall(a, b, z0, z1, col, kind)
    # window on a wall: face 'f' front, 'b' back, 'l', 'r'
    def win(s, f, u, at, z, w, h, trim=W, mull=1, sill=True):
        def P(a, d, c): return {'f': (u + a, at - d, c), 'b': (u - a, at + d, c), 'l': (at - d, u - a, c), 'r': (at + d, u + a, c)}[f]
        def slab(a0, a1, c0, c1, d, col):
            s.q([P(a0, d, c0), P(a1, d, c0), P(a1, d, c1), P(a0, d, c1)], col)
            for (p, q) in (((a0, c0), (a0, c1)), ((a1, c1), (a1, c0)), ((a0, c1), (a1, c1)), ((a1, c0), (a0, c0))): s.q([P(p[0], 0, p[1]), P(p[0], d, p[1]), P(q[0], d, q[1]), P(q[0], 0, q[1])], mul(col, .7))
        t = .1; hw = w / 2
        s.q([P(-hw, .025, z), P(hw, .025, z), P(hw, .025, z + h), P(-hw, .025, z + h)], [mul(GL, .8), mul(GL, .8), mul(GL, 1.9), mul(GL, 1.5)], 1)
        slab(-hw - t, -hw, z - t, z + h + t, .07, trim); slab(hw, hw + t, z - t, z + h + t, .07, trim); slab(-hw, hw, z + h, z + h + t, .07, trim); slab(-hw, hw, z - t, z, .12 if sill else .07, trim)
        for i in range(1, mull + 1): x = -hw + w * i / (mull + 1); slab(x - .03, x + .03, z, z + h, .055, trim)
        if h > 1.1 and mull < 3: slab(-hw, hw, z + h * .5 - .03, z + h * .5 + .03, .055, trim)
    def door(s, f, u, at, z, w, h, col, trim=W, lite=True):
        s.win(f, u, at, z, w, h, trim, 0, False) if lite else None
        def P(a, d, c): return {'f': (u + a, at - d, c), 'b': (u - a, at + d, c), 'l': (at - d, u - a, c), 'r': (at + d, u + a, c)}[f]
        top = z + h * (.42 if lite else 1); s.q([P(-w / 2, .05, z), P(w / 2, .05, z), P(w / 2, .05, top), P(-w / 2, .05, top)], [mul(col, .8), mul(col, .8), col, col]); s.q([P(w / 2 - .16, .075, z + 1), P(w / 2 - .08, .075, z + 1), P(w / 2 - .08, .075, z + 1.12), P(w / 2 - .16, .075, z + 1.12)], lin('#c9a24b'))
    def gable(s, x0, y0, x1, y1, z, rise, col, wall, over=.45, along='x', rows=9):
        # ridge along x or y, shingle rows, filled gable ends
        if along == 'x': m = (y0 + y1) / 2; sides = [((x0 - over, y0 - over), (x1 + over, y0 - over), (x0 - over, m), (x1 + over, m)), ((x1 + over, y1 + over), (x0 - over, y1 + over), (x1 + over, m), (x0 - over, m))]; ends = [((x1, y0), (x1, y1), (x1, m)), ((x0, y1), (x0, y0), (x0, m))]; half = (y1 - y0) / 2
        else: m = (x0 + x1) / 2; sides = [((x1 + over, y0 - over), (x1 + over, y1 + over), (m, y0 - over), (m, y1 + over)), ((x0 - over, y1 + over), (x0 - over, y0 - over), (m, y1 + over), (m, y0 - over))]; ends = [((x0, y0), (x1, y0), (m, y0)), ((x1, y1), (x0, y1), (m, y1))]; half = (x1 - x0) / 2
        zl = z - rise / half * over; t = .16
        for a, b, c, d in sides:
            A, B, C, D = (Vector((*a, zl)), Vector((*b, zl)), Vector((*c, z + rise)), Vector((*d, z + rise)))
            for i in range(rows):
                f, g = i / rows, (i + 1) / rows; sh = R.uniform(.88, 1.08); up = Vector((0, 0, t)); lift = Vector((0, 0, .05)); s.q([A.lerp(C, f) + up + lift, B.lerp(D, f) + up + lift, B.lerp(D, g) + up, A.lerp(C, g) + up], [mul(col, sh * .72), mul(col, sh * .72), mul(col, sh), mul(col, sh)]); s.q([A.lerp(C, f) + up, B.lerp(D, f) + up, B.lerp(D, f) + up + lift, A.lerp(C, f) + up + lift], mul(col, .5))
            up = Vector((0, 0, t + .05)); s.q([A, B, B + up, A + up], mul(W, .85)); s.q([C, D, B, A], mul(col, .4))
            for p, q in ((B, D), (C, A)): s.q([p, q, q + Vector((0, 0, t)), p + Vector((0, 0, t + .05))], mul(W, .95))
        for a, b, c in ends: s.q([(*a, z), (*b, z), (*c, z + rise)], [mul(wall, .85), mul(wall, .85), wall])
    def post(s, x, y, z0, z1, r, col): s.box(x - r, y - r, z0, x + r, y + r, z1, col); s.box(x - r * 1.5, y - r * 1.5, z1 - .12, x + r * 1.5, y + r * 1.5, z1, col); s.box(x - r * 1.5, y - r * 1.5, z0, x + r * 1.5, y + r * 1.5, z0 + .12, col)
    def rail(s, x0, x1, y, z, col):
        s.box(x0, y - .04, z + .78, x1, y + .04, z + .88, col, True); s.box(x0, y - .03, z + .1, x1, y + .03, z + .17, col, True); n = int((x1 - x0) / .3)
        for i in range(1, n): x = x0 + (x1 - x0) * i / n; s.q([(x - .025, y - .02, z + .17), (x + .025, y - .02, z + .17), (x + .025, y - .02, z + .78), (x - .025, y - .02, z + .78)], col); s.q([(x + .025, y + .02, z + .17), (x - .025, y + .02, z + .17), (x - .025, y + .02, z + .78), (x + .025, y + .02, z + .78)], col)
    def text(s, t, x, y, z, size, col, width=99):
        c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 1; o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); k = min(1, width / max(.01, o.dimensions.x))
        for p in me.polygons: s.q([(x + me.vertices[i].co.x * k, y, z + me.vertices[i].co.y * k) for i in p.vertices], col)
        bpy.data.objects.remove(o)
    def build(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); [me.materials.append(m) for m in MT]
        for p, t in zip(me.polygons, s.t): p.material_index = t
        a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(s.c): a.data[i].color = c
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.calc_loop_triangles(); print('TOWN', name, len(me.loop_triangles), [round(d, 1) for d in o.dimensions], flush=True); return o
# ---- main street: false-front shops with an awning, a display window each side of the door, a cornice and a lettered board
def shop(name, w, h, wall, trim, sign, title, kind='board', awn=None, top='flat', two=False):
    m = M(); d = 12; x = w / 2; body = h - 1.3; m.box(-x - .1, -.1, -.6, x + .1, d + .1, .12, lin('#8f887c')); m.shell(-x, 0, x, d, .1, body, wall, kind); m.q([(-x, 0, body - .2), (x, 0, body - .2), (x, d, body - .35), (-x, d, body - .35)], lin('#6d6a66'))
    m.wall((-x, -.12), (x, -.12), 3.2, h, wall, kind); m.wall((x, .25), (-x, .25), body - .3, h, mul(wall, .8), 'plain'); m.box(-x - .02, -.14, 3.2, -x, .25, h, wall); m.box(x, -.14, 3.2, x + .02, .25, h, wall)
    m.box(-x - .18, -.42, h - .1, x + .18, .3, h + .16, trim, True); m.box(-x - .1, -.3, h - .3, x + .1, .26, h - .1, mul(trim, .9), True)
    for i in range(int(w / .8) + 1): u = -x + .15 + (w - .3) * i / int(w / .8); m.box(u - .07, -.36, h - .52, u + .07, -.12, h - .3, trim, True)
    if top == 'step': m.box(-w * .26, -.14, h + .1, w * .26, .25, h + .85, wall); m.box(-w * .26 - .12, -.36, h + .8, w * .26 + .12, .28, h + .98, trim, True)
    if top == 'arch':
        n = 10; pts = [(math.cos(math.pi * i / n) * w * .34, h + .1 + math.sin(math.pi * i / n) * 1.05) for i in range(n + 1)]; m.q([(p[0], -.14, p[1]) for p in pts][::-1], wall)
        for a, b in zip(pts, pts[1:]): m.q([(a[0], -.3, a[1]), (a[0], .1, a[1] + .05), (b[0], .1, b[1] + .05), (b[0], -.3, b[1])][::-1], trim); m.q([(b[0], -.3, b[1] - .14), (a[0], -.3, a[1] - .14), (a[0], -.3, a[1]), (b[0], -.3, b[1])], trim)
    sz = 5.0 if two else (3.2 + h) / 2 - .05; sh = .95; sz = 3.95 if two else sz; m.box(-x * .88, -.26, sz - sh / 2, x * .88, -.12, sz + sh / 2, sign, True); m.text(title, 0, -.28, sz, .72, W if sum(sign[:3]) < 1.2 else K, w * .78)
    ww = (w - 2.4) / 2
    for e in (-1, 1): m.win('f', e * (1.05 + ww / 2), 0, .75, ww - .3, 2.1, trim, 1, True); m.box(e * (1.05 + ww / 2) - ww / 2 + .1, -.06, .12, e * (1.05 + ww / 2) + ww / 2 - .1, 0, .6, mul(trim, .75))
    m.door('f', 0, 0, .12, 1.15, 2.45, sign, trim)
    if two:
        for i in range(max(2, int(w / 2.4))): n = max(2, int(w / 2.4)); m.win('f', -x + w * (i + .5) / n, -.12, 4.95, 1.05, 1.6, trim, 0)
    a = awn or sign; n = int(w / .55)
    for i in range(n): u0, u1 = -x + .1 + (w - .2) * i / n, -x + .1 + (w - .2) * (i + 1) / n; c = a if i % 2 else W; m.q([(u0, -1.75, 2.72), (u1, -1.75, 2.72), (u1, -.1, 3.3), (u0, -.1, 3.3)], c); m.q([(u0, -.1, 3.27), (u1, -.1, 3.27), (u1, -1.75, 2.69), (u0, -1.75, 2.69)], mul(c, .55)); m.q([(u0, -1.75, 2.45), (u1, -1.75, 2.45), (u1, -1.75, 2.72), (u0, -1.75, 2.72)], mul(c, .92))
    for e in (-1, 1): m.win('l' if e < 0 else 'r', 7, e * x, 1.4, 1.1, 1.3, trim, 0); m.box(e * x - .05 if e > 0 else -x - .15, 10.8, .1, x + .15 if e > 0 else -x + .05, 10.95, body, K)
    m.box(-1.2, 7, body - .3, .6, 8.6, body + .8, lin('#a9adae')); return m.build(name)
shop('shop_a', 9, 6.6, lin('#a4553d'), lin('#e8dfcc'), lin('#1f4b3f'), 'HARDWARE', 'board', lin('#2e6b57'), 'step')
shop('shop_b', 7.4, 8, lin('#d9b36c'), lin('#f4eee0'), lin('#7c2a22'), 'BAKERY', 'board', lin('#a83a2c'), 'arch', True)
shop('shop_c', 10.5, 5.9, lin('#6f8f96'), lin('#f1ece0'), lin('#e9e2d0'), 'BARBER SHOP', 'board', lin('#2f5a7a'), 'flat')
shop('shop_d', 8.4, 8.4, lin('#8d4a39'), lin('#dccfb4'), lin('#22303c'), 'BOOKS & RECORDS', 'plain', lin('#c08a2d'), 'flat', True)
shop('shop_e', 9.6, 6.9, lin('#e6e0d2'), lin('#7a5a3c'), lin('#b3402b'), 'ICE CREAM', 'board', lin('#d8657a'), 'arch')
# ---- gas station
def gas():
    m = M(); red, wh, gr = lin('#c23a2b'), lin('#ece8de'), lin('#8d9092'); m.box(-11, -15, -.5, 11, 7, .07, lin('#8b8a86')); m.shell(-7, 0, 7, 6.5, .07, 3.7, wh, 'plain'); m.box(-7.2, -.2, 3.7, 7.2, 6.7, 4.2, red, True); m.q([(-7, 0, 4.21), (7, 0, 4.21), (7, 6.5, 4.21), (-7, 6.5, 4.21)], gr)
    m.win('f', -4.2, 0, .8, 4.4, 2.2, wh, 3); m.door('f', -.6, 0, .1, 1.2, 2.5, red); m.win('f', 3.6, 0, .8, 5, 2.2, wh, 3); m.text('ROADRUNNER FUEL', 0, -.23, 3.95, .48, wh, 12)
    m.box(-8.5, -13, 4.7, 8.5, -4.5, 5.5, wh, True); m.box(-8.56, -13.06, 4.95, 8.56, -4.44, 5.25, red)
    m.text('ROADRUNNER', 0, -13.1, 5.1, .42, wh, 9)
    for x in (-6, 6): m.box(x - .2, -9, .07, x + .2, -8.6, 4.7, gr)
    for x in (-3.4, 3.4):
        m.box(x - .7, -10.6, .07, x + .7, -7, .25, lin('#c9c6bd'))
        for y in (-9.8, -7.8): m.box(x - .42, y - .28, .25, x + .42, y + .28, 1.95, wh); m.box(x - .44, y - .3, 1.55, x + .44, y + .3, 2.1, red); m.win('l', y, x - .42, 1.1, .34, .32, K, 0, False); m.win('r', y, x + .42, 1.1, .34, .32, K, 0, False)
        m.box(x - .55, -8.6, .25, x + .55, -8.4, .9, K)
    m.box(-10.4, -14.6, .07, -10.1, -14.3, 7.4, gr); m.box(-9, -14.6, .07, -8.7, -14.3, 7.4, gr); m.box(-10.9, -14.75, 5.2, -8.2, -14.15, 7.8, red); m.box(-10.7, -14.78, 5.35, -8.4, -14.12, 6.5, wh); m.text('GAS', -9.55, -14.8, 7.1, .8, wh, 2.3); m.text('24 HOURS', -9.55, -14.8, 6.1, .4, K, 2); m.text('OPEN', -9.55, -14.8, 5.65, .4, red, 2)
    for x in (8, 9.2): m.box(x - .3, .6, .07, x + .3, 1.3, 1.9, lin('#3b6ea3') if x > 8.5 else red)
    return m.build('gas')
gas()
def motel():
    m = M(); w, tr, tl = lin('#e9d6b4'), lin('#2f7f86'), lin('#a8503a'); L = 15; m.box(-L - .2, -2.4, -.5, L + .2, 7.4, .14, lin('#a39c90')); m.shell(-L, 0, L, 7, .14, 3.2, w, 'plain'); m.gable(-L, -1.8, L, 7, 3.2, 1.5, tl, w, .35, 'x', 8)
    for i in range(6):
        x = -L + 2.5 + i * 5; m.door('f', x - 1.1, 0, .14, 1, 2.15, tr, W, False); m.win('f', x + .75, 0, .95, 1.7, 1.25, W, 1); m.box(x - 2.5 - .08, -2.2, .14, x - 2.5 + .08, -2.04, 3, W); m.box(x + .3, -.5, .14, x + 1.2, 0, .5, lin('#b9bcbc'))
    m.box(L - .08, -2.2, .14, L + .08, -2.04, 3, W); m.box(-L - 3.2, -5.3, -.4, -L - 2.9, -5, 8.6, K); m.box(-L - 5.2, -5.4, 5.6, -L - 1.1, -4.9, 8.2, tr); m.box(-L - 5.4, -5.35, 4.6, -L - .9, -4.95, 5.5, lin('#e2a83a')); m.text('MOTEL', -L - 3.15, -5.44, 6.9, 1.35, W, 3.7); m.text('VACANCY', -L - 3.15, -5.4, 5.05, .62, K, 3.6); return m.build('motel')
motel()
def church():
    m = M(); w, rf = lin('#f0ede4'), lin('#5b5f66'); m.box(-4.8, -.4, -.6, 4.8, 15.2, .3, lin('#8d8a84')); m.shell(-4.5, 1.6, 4.5, 15, .3, 4.6, w); m.gable(-4.5, 1.6, 4.5, 15, 4.6, 4.2, rf, w, .4, 'y', 10); m.shell(-1.7, -.2, 1.7, 3, .3, 9.4, w); m.box(-1.95, -.45, 9.3, 1.95, 3.25, 9.6, W, True); m.shell(-1.3, .2, 1.3, 2.6, 9.6, 11.8, w)
    for f, u, at in (('f', 0, .2), ('l', 1.4, -1.3), ('r', 1.4, 1.3), ('b', 0, 2.6)): m.win(f, u, at, 9.9, 1.2, 1.5, W, 3)
    b = [(-1.6, -.1, 11.8), (1.6, -.1, 11.8), (1.6, 2.9, 11.8), (-1.6, 2.9, 11.8)]; t = (0, 1.4, 17)
    for i in range(4): m.q([b[i], b[(i + 1) % 4], t], [mul(rf, .8), mul(rf, .8), mul(rf, 1.15)])
    m.box(-.05, 1.35, 16.8, .05, 1.45, 18.2, lin('#d0ae5e')); m.box(-.35, 1.35, 17.55, .35, 1.45, 17.65, lin('#d0ae5e'), True); m.door('f', 0, -.2, .3, 1.7, 2.7, lin('#7c2f25'), W, False); m.win('f', 0, -.2, 4.6, 1.1, 2, W, 1)
    for i in range(4):
        for f, at in (('l', -4.5), ('r', 4.5)): m.win(f, 4 + i * 3, at, 1.4, .95, 2.4, W, 1)
    for i in range(2): m.box(-1.6, -.75 - i * .35, -.6, 1.6, -.4 - i * .35, .2 - i * .14, lin('#a8a49a'))
    return m.build('church')
church()
def house(name, wall, roof, door, wing, trim=W, kind='board'):
    m = M(); m.box(-5.1, -.1, -.7, 5.1, 8.1, .5, lin('#86796c')); m.shell(-5, 0, 5, 8, .5, 5.9 if wing else 3.5, wall, kind); z = 5.9 if wing else 3.5; m.gable(-5, 0, 5, 8, z, 2.9, roof, wall, .5, 'x', 10)
    for x in (-5, 5):
        for y in (0, 8): m.box(x - .1, y - .1, .5, x + .1, y + .1, z, trim)
    m.box(-5.1, -2.5, -.7, 5.1, -.1, .45, lin('#8f7a62')); n = 5
    for i in range(n):
        x = -4.9 + 9.8 * i / (n - 1); m.post(x, -2.3, .45, 3.05, .08, trim)
        if i < n - 1 and i != 2: m.rail(x + .1, -4.9 + 9.8 * (i + 1) / (n - 1) - .1, -2.3, .45, trim)
    for i in range(3): f, g = i / 3, (i + 1) / 3; m.q([(-5.4, -2.8 + 2.8 * f, 3.1 + .75 * f), (5.4, -2.8 + 2.8 * f, 3.1 + .75 * f), (5.4, -2.8 + 2.8 * g, 3.05 + .75 * g), (-5.4, -2.8 + 2.8 * g, 3.05 + .75 * g)], [mul(roof, .75), mul(roof, .75), roof, roof])
    m.box(-5.4, -2.85, 2.95, 5.4, -2.78, 3.14, trim, True); m.q([(-5.3, -.02, 3.6), (5.3, -.02, 3.6), (5.3, -2.78, 2.96), (-5.3, -2.78, 2.96)], mul(trim, .6))
    for i in range(3): m.box(.2, -2.85 - i * .32, -.7, 2.3, -2.5 - i * .32, .32 - i * .15, lin('#8f7a62'))
    m.door('f', 1.2, 0, .5, 1.05, 2.2, door, trim, False); m.win('f', -2.6, 0, 1.2, 1.9, 1.4, trim, 1); m.win('f', 3.6, 0, 1.2, 1.1, 1.4, trim, 0)
    for f, at in (('l', -5), ('r', 5)):
        for y in (2.2, 5.8):
            m.win(f, y, at, 1.3, 1, 1.4, trim, 0)
            if wing: m.win(f, y, at, 4, 1, 1.35, trim, 0)
        m.win(f, 4, at, z + .7, .8, .9, trim, 0)
    for x in (-3, 0, 3):
        m.win('b', x, 8, 1.3, 1, 1.3, trim, 0)
        if wing: m.win('f', x, 0, 4.05, 1, 1.35, trim, 0); m.win('b', x, 8, 4, 1, 1.35, trim, 0)
    m.box(2.6, 4.8, z, 3.5, 5.7, z + 3.7, lin('#8a4a3a')); m.box(2.5, 4.7, z + 3.6, 3.6, 5.8, z + 3.8, lin('#6d6a66')); return m.build(name)
house('home_a', lin('#eae5d8'), lin('#5c4a42'), lin('#a5382b'), False); house('home_b', lin('#93aab0'), lin('#474c54'), lin('#e0b74e'), True); house('home_c', lin('#d8c48f'), lin('#6e4334'), lin('#2f5d57'), True); house('home_d', lin('#b7694f'), lin('#77604c'), lin('#2f6f7a'), False)
def cabin(name, w, d, tall):
    m = M(); lg = lin('#7d5636'); x = w / 2; z = 3.1 if not tall else 5.4; m.box(-x - .15, -.15, -.8, x + .15, d + .15, .45, lin('#77736c')); n = round((z - .45) / .3)
    for i in range(n):
        a, b = .45 + (z - .45) * i / n, .45 + (z - .45) * (i + 1) / n; g = R.uniform(.82, 1.1); o = .09; mid = (a + b) / 2
        for p, q, nx, ny in (((-x - .35, 0), (x + .35, 0), 0, -1), ((x, -.35), (x, d + .35), 1, 0), ((x + .35, d), (-x - .35, d), 0, 1), ((-x, d + .35), (-x, -.35), -1, 0)): m.q([(*p, a), (*q, a), (q[0] + nx * o, q[1] + ny * o, mid), (p[0] + nx * o, p[1] + ny * o, mid)], [mul(lg, g * .45), mul(lg, g * .45), mul(lg, g), mul(lg, g)]); m.q([(p[0] + nx * o, p[1] + ny * o, mid), (q[0] + nx * o, q[1] + ny * o, mid), (*q, b), (*p, b)], [mul(lg, g), mul(lg, g), mul(lg, g * .75), mul(lg, g * .75)])
    rf = lin('#3f5a4a') if tall else lin('#5a4438'); m.gable(-x, -2, x, d, z, x * .95, rf, mul(lg, .9), .5, 'y', 12); m.box(-x, -2.3, -.8, x, -.1, .4, lin('#8a6a4a')); tr = lin('#3a5a4c')
    for u in (-x + .15, -x * .33, x * .33, x - .15): m.post(u, -2.1, .4, z, .11, mul(lg, 1.15))
    m.rail(-x + .3, -x * .33 - .1, -2.1, .4, mul(lg, 1.15)); m.rail(x * .33 + .1, x - .3, -2.1, .4, mul(lg, 1.15)); m.box(-1, -2.7, -.8, 1, -2.3, .2, lin('#8a6a4a')); m.door('f', 0, -.1, .45, 1.1, 2.15, lin('#8a2f25'), tr, False)
    for e in (-1, 1): m.win('f', e * x * .6, -.1, 1.2, 1.3, 1.2, tr, 1); [m.win('l' if e < 0 else 'r', d * (i + .5) / 3, e * (x + .1), 1.2, 1.1, 1.2, tr, 1) for i in range(3)]; [m.win('f', e * x * .5, -.1, 3.7, 1.2, 1.2, tr, 1) for i in range(1 if tall else 0)]; [m.win('l' if e < 0 else 'r', d * (i + .5) / 3, e * (x + .1), 3.7, 1.1, 1.2, tr, 1) for i in range(3 if tall else 0)]
    m.win('f', 0, -2, z + x * .28, 1.1, 1.1, tr, 1); m.box(x - 1.6, d - 2, z, x - .5, d - .9, z + x * .95 + .9, lin('#7d7a74')); return m.build(name)
cabin('cabin_a', 7.4, 8, False); cabin('cabin_b', 9.6, 11, True)
objs = list(bpy.context.collection.objects); x = 0
for o in objs: o['h'] = 1
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_vertex_color='ACTIVE', export_materials='EXPORT', export_apply=False, export_all_vertex_colors=False)
for o in objs: o.location.x = x + o.dimensions.x / 2; x += o.dimensions.x + 2
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = 'VERTEX'; sc.display.shading.light = 'STUDIO'; sc.display.shading.show_shadows = True; sc.display.shading.show_backface_culling = True; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); cam.data.type = 'ORTHO'; sc.camera = cam; sc.render.resolution_x = 1900; sc.render.resolution_y = 430
for i in range(2): cam.data.ortho_scale = x / 2 + 6; cam.location = (x * (.25 + .5 * i) + 8, -60, 34); cam.rotation_euler = (math.radians(64), 0, math.radians(8)); sc.render.filepath = prev.replace('.png', f'{i}.png'); bpy.ops.render.render(write_still=True)
