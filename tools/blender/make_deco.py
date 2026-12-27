"""blender -b -P make_deco.py -- <out_dir>   Models the art-deco street blocks and the glass tower, same footprints as BLD in shared/world.ts.
Front is -Y. Material names tell the game what to do: glass_* mirrors the sky, neon_* glows at night, the rest is painted."""
import bpy, sys, math, os, random
OUT = sys.argv[sys.argv.index("--")+1]; os.makedirs(OUT, exist_ok=True)
C = {'wall': (.83,.80,.74), 'trim': (.93,.91,.87), 'band': (.52,.68,.68), 'dark': (.07,.075,.085), 'metal': (.33,.35,.37), 'floor': (.44,.42,.40), 'roof': (.40,.38,.36), 'pool': (.12,.48,.56), 'plant': (.13,.24,.08), 'wood': (.36,.21,.11), 'warm': (.90,.72,.48),
     'glass_a': (.09,.14,.18), 'neon_pink': (1,.12,.42), 'neon_cyan': (.06,.75,.95), 'neon_gold': (1,.55,.12), 'neon_white': (1,.86,.68)}
V, F, M = [], [], []; mats = list(C)
def quad(m, *p):
    n = len(V); V.extend(p); F.append(tuple(range(n, n+len(p)))); M.append(mats.index(m))
def box(m, x0, y0, z0, x1, y1, z1, skip=''):
    a = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i, k in enumerate('frbl'):
        if k in skip: continue
        p, q = a[i], a[(i+1)%4]; quad(m, (*p,z0), (*q,z0), (*q,z1), (*p,z1))
    if 't' not in skip: quad(m, *[(*p,z1) for p in a])
    if 'u' not in skip: quad(m, *[(*p,z0) for p in a[::-1]])
def plan(x0, y0, x1, y1, r, seg=7):
    """rectangle with rounded front corners, counter-clockwise"""
    P = []
    for cx, cy, a in ((x0+r, y0+r, 180), (x1-r, y0+r, 270)):
        P += [(cx+r*math.cos(math.radians(a+90*i/seg)), cy+r*math.sin(math.radians(a+90*i/seg))) for i in range(seg+1)]
    return P+[(x1,y1),(x0,y1)]
def extr(m, P, z0, z1, top=True, bot=True):
    for i in range(len(P)):
        p, q = P[i], P[(i+1)%len(P)]; quad(m, (*p,z0), (*q,z0), (*q,z1), (*p,z1))
    if top: quad(m, *[(*p,z1) for p in P])
    if bot: quad(m, *[(*p,z0) for p in P[::-1]])
def grow(P, d, back=True):
    cx = sum(p[0] for p in P)/len(P); x0, x1 = min(p[0] for p in P), max(p[0] for p in P); y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
    sx, sy = (x1-x0+2*d)/(x1-x0), (y1-y0+(2*d if back else d))/(y1-y0); mx = (x0+x1)/2; my = (y0+y1)/2 if back else y1
    return [(mx+(p[0]-mx)*sx, my+(p[1]-my)*sy) for p in P]
def cyl(m, x, y, z0, z1, r, n=14, r2=None):
    r2 = r if r2 is None else r2; a = [(math.cos(6.28318*i/n), math.sin(6.28318*i/n)) for i in range(n)]
    for i in range(n):
        p, q = a[i], a[(i+1)%n]; quad(m, (x+p[0]*r,y+p[1]*r,z0), (x+q[0]*r,y+q[1]*r,z0), (x+q[0]*r2,y+q[1]*r2,z1), (x+p[0]*r2,y+p[1]*r2,z1))
    if r2 > .01: quad(m, *[(x+p[0]*r2,y+p[1]*r2,z1) for p in a])
def disc(m, x, y, z, r, d, n=18):
    a = [(x+math.cos(6.28318*i/n)*r, z+math.sin(6.28318*i/n)*r) for i in range(n)]; quad(m, *[(p[0],y-d,p[1]) for p in a])
    for i in range(n):
        p, q = a[i], a[(i+1)%n]; quad(m, (p[0],y,p[1]), (q[0],y,q[1]), (q[0],y-d,q[1]), (p[0],y-d,p[1]))
def win(x, z, w, h, y, s=1, mull=1, sill=True):
    """window in a wall that faces -Y (s=1) or +Y (s=-1): recessed pane, frame, mullions, sill"""
    f = .07; box('glass_a', x-w/2, y-.03*s if s>0 else y, z, x+w/2, y if s>0 else y+.03, z+h, 'u')
    for a, b, c, d in ((x-w/2-f, z-f, x-w/2, z+h+f), (x+w/2, z-f, x+w/2+f, z+h+f), (x-w/2, z+h, x+w/2, z+h+f), (x-w/2, z-f, x+w/2, z)):
        box('trim', a, min(y, y-.11*s), b, c, max(y, y-.11*s), d)
    for i in range(1, mull+1): q = x-w/2+w*i/(mull+1); box('metal', q-.022, min(y, y-.07*s), z, q+.022, max(y, y-.07*s), z+h, 'tu')
    box('metal', x-w/2, min(y, y-.07*s), z+h*.68, x+w/2, max(y, y-.07*s), z+h*.68+.04, 'lr')
    if sill: box('trim', x-w/2-.14, min(y, y-.2*s), z-.16, x+w/2+.14, max(y, y-.2*s), z-.07)
def swin(y, z, w, h, x, s):
    """window in a side wall, s=1 faces +X"""
    a, b = sorted((x, x+.03*s)); box('glass_a', a, y-w/2, z, b, y+w/2, z+h, 'tu'); a, b = sorted((x, x+.1*s)); f = .07
    for p, q, r, t in ((y-w/2-f, z-f, y-w/2, z+h+f), (y+w/2, z-f, y+w/2+f, z+h+f), (y-w/2, z+h, y+w/2, z+h+f), (y-w/2-.1, z-.14, y+w/2+.1, z-.04)): box('trim', a, p, q, b, r, t)
    a, b = sorted((x, x+.06*s)); box('metal', a, y-.02, z, b, y+.02, z+h, 'tu')
def rail(x0, x1, y, z, glass=True):
    box('metal', x0, y, z+1, x1, y+.05, z+1.05)
    if glass: box('glass_a', x0, y+.015, z+.08, x1, y+.035, z+.98, 'tu')
    else:
        n = int((x1-x0)/.28)
        for i in range(n+1): q = x0+(x1-x0)*i/n; box('metal', q-.012, y+.01, z, q+.012, y+.035, z+1, 'tu')
def shop(x0, x1, y, h, awn='band', door=False):
    box('glass_a', x0, y-.03, .45, x1, y, h, 'u'); box('dark', x0, y-.09, .12, x1, y, .45); n = max(2, round((x1-x0)/1.5))
    for i in range(n+1): q = x0+(x1-x0)*i/n; box('metal', q-.035, y-.1, .45, q+.035, y, h)
    box('metal', x0, y-.1, h-.62, x1, y, h-.55); box('trim', x0-.06, y-.12, h, x1+.06, y, h+.12)
    if awn:
        n = max(4, round((x1-x0)/.5))
        for i in range(n):
            a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n; m = awn if i % 2 else 'trim'; quad(m, (a,y-1.15,h-.35), (b,y-1.15,h-.35), (b,y,h+.35), (a,y,h+.35)); quad(m, (a,y-1.15,h-.62), (b,y-1.15,h-.62), (b,y-1.15,h-.35), (a,y-1.15,h-.35))
def roofkit(x0, y0, x1, y1, z, seed):
    R = random.Random(seed)
    for i in range(4):
        x, y = R.uniform(x0+1, x1-2), R.uniform(y0+2.5, y1-2); box('metal', x, y, z, x+1.1, y+.9, z+.85); disc('dark', x+.55, y, z+.45, .3, .01, 10)
    x, y = x1-3.2, y1-3.2; box('wall', x, y, z, x+2.4, y+2.4, z+2.2); box('dark', x+.7, y-.02, z, x+1.6, y, z+1.9); cyl('metal', x0+2, y1-2, z+.7, z+2.3, .75, 12); cyl('metal', x0+2, y1-2, z+2.3, z+2.7, .75, 12, .05)
    for a in (-.5, .5):
        for b in (-.5, .5): box('metal', x0+2+a-.04, y1-2+b-.04, z, x0+2+a+.04, y1-2+b+.04, z+.75)
    cyl('metal', x1-1, y0+3.5, z, z+4, .03, 5); box('metal', x1-1.8, y0+3.48, z+3.3, x1-.2, y0+3.52, z+3.34)
def done(name):
    global V, F, M
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    for k in mats:
        m = bpy.data.materials.get(k) or bpy.data.materials.new(k); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*C[k], 1); b.inputs['Roughness'].default_value = .08 if k.startswith('glass') else .7
        if k.startswith('neon'): b.inputs['Emission Color'].default_value = (*C[k], 1); b.inputs['Emission Strength'].default_value = 1
        me.materials.append(m)
    me.polygons.foreach_set('material_index', M); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bb = [[f(v[i] for v in V) for f in (min, max)] for i in range(3)]; tri = sum(len(f)-2 for f in F); bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb', export_format='GLB', export_normals=False, export_texcoords=False, export_yup=True)
    print('BUILT', name, 'tris', tri, 'bounds', [[round(q, 2) for q in b] for b in bb], os.path.getsize(f'{OUT}/{name}.glb')//1024, 'KB'); V, F, M = [], [], []
# ---- 1. five-storey corner hotel: rounded corners, eyebrow ledges, a neon fin in the middle
def hotel():
    x0, x1, y0, y1 = -6.7, 6.7, -5.6, 6.3; P = plan(x0, y0, x1, y1, 1.9); H = 14.6; extr('wall', P, 0, H, True, False); extr('dark', grow(P, .05), 0, .3, False, False); extr('trim', grow(P, .12), 3.55, 3.85); extr('neon_cyan', grow(P, .15), 3.86, 3.93)
    shop(-4.7, -1.6, y0, 3); shop(1.6, 4.7, y0, 3); box('dark', -1.2, y0-.04, .1, 1.2, y0, 3); box('glass_a', -1.05, y0-.07, .15, 1.05, y0-.04, 2.75); box('metal', -.03, y0-.1, .15, .03, y0-.07, 2.75)
    box('trim', -2.2, y0-1.35, 3.15, 2.2, y0, 3.5); box('neon_pink', -2.2, y0-1.38, 3.26, 2.2, y0-1.35, 3.36)
    for s in (-1, 1): cyl('trim', s*1.9, y0-1.1, 0, 3.15, .11, 10)
    for i in range(4):
        z = 4.75+i*2.55
        for s in (-1, 1): win(s*3.2, z, 2.4, 1.45, y0, 1, 2)
        for s in (-1, 1):  # glass that wraps the corner
            a0 = 180 if s < 0 else 270; cx, cy = s*(x1-1.9), y0+1.9
            for k in range(7):
                p, q = [math.radians(a0+90*(k+t)/7) for t in (0, 1)]; r = 1.93; quad('glass_a', (cx+r*math.cos(p),cy+r*math.sin(p),z), (cx+r*math.cos(q),cy+r*math.sin(q),z), (cx+r*math.cos(q),cy+r*math.sin(q),z+1.45), (cx+r*math.cos(p),cy+r*math.sin(p),z+1.45))
                if k: box('metal', cx+r*math.cos(p)-.03, cy+r*math.sin(p)-.03, z, cx+r*math.cos(p)+.03, cy+r*math.sin(p)+.03, z+1.45, 'tu')
        extr('trim', grow(P, .42, False), z+1.62, z+1.78); extr('band', grow(P, .03, False), z-.55, z-.35, False, False)
        for s in (-1, 1):
            for y in (-1.6, 1.4, 4.4): swin(y, z, 1.3, 1.4, s*x1, s)
        for x in (-4, 0, 4): win(x, z, 1.5, 1.4, y1, -1, 1, False)
    for x, t in ((-.95, 15.7), (-.32, 16.6), (.32, 16.6), (.95, 15.7)): box('trim', x-.2, y0-.55, 3.9, x+.2, y0, t)
    for x, t in ((-.635, 15.9), (0, 16.9), (.635, 15.9)): box('neon_pink', x-.05, y0-.4, 4.2, x+.05, y0-.34, t-.3); box('wall', x-.12, y0-.34, 3.9, x+.12, y0, t-.2)
    for s in (-1, 1): disc('trim', s*5.2, y0+.02, 14, .01, .01, 6)
    extr('trim', grow(P, .1), H, H+.22); Q = grow(P, -.05); extr('wall', Q, H, H+.75, False, False); extr('roof', grow(P, -.3), H+.22, H+.26); extr('neon_cyan', grow(P, .13, False), H+.05, H+.12, False, False); roofkit(x0, y0, x1, y1, H+.25, 3); done('old_a')
# ---- 2. curved balconies and a stepped crown
def bay():
    x0, x1, y0, y1 = -7.7, 7.7, -7.0, 8.1; P = plan(x0, y0, x1, y1, 3.2, 9); H = 17; extr('wall', P, 0, H, True, False); extr('dark', grow(P, .06), 0, .5, False, False); shop(-4.2, -1.4, y0, 3.1, 'warm'); shop(1.4, 4.2, y0, 3.1, 'warm'); box('glass_a', -1, y0-.06, .1, 1, y0, 2.9); box('trim', -1.4, y0-1.2, 3.2, 1.4, y0, 3.45); box('neon_gold', -1.4, y0-1.23, 3.27, 1.4, y0-1.2, 3.36)
    for i in range(5):
        z = 4+i*2.6; G = grow(P, .02, False); n = len(G)
        for k in range(n-3):
            p, q = G[k], G[k+1]; quad('glass_a', (*p,z+.15), (*q,z+.15), (*q,z+2.05), (*p,z+2.05))
            if k % 2 == 0: box('metal', p[0]-.035, p[1]-.05, z+.1, p[0]+.035, p[1]+.02, z+2.1, 'tu')
        for x in (-3.3, -2.2, -1.1, 0, 1.1, 2.2, 3.3): box('metal', x-.035, y0-.06, z+.1, x+.035, y0, z+2.1, 'tu')
        B = grow(P, .85, False); extr('trim', B, z-.22, z); E = grow(P, .83, False)
        for k in range(len(E)-3):
            p, q = E[k], E[k+1]; quad('band' if i % 2 else 'glass_a', (*p,z+.05), (*q,z+.05), (*q,z+.92), (*p,z+.92)); quad('metal', (p[0],p[1],z+.95), (q[0],q[1],z+.95), (q[0],q[1],z+1.02), (p[0],p[1],z+1.02))
        for s in (-1, 1): box('trim', s*4.3-.1, y0-.7, z, s*4.3+.1, y0, z+2.38)
        for s in (-1, 1):
            for y in (-1.5, 2, 5.5): swin(y, z+.5, 1.5, 1.4, s*x1, s)
        for x in (-5, -1.7, 1.7, 5): win(x, z+.5, 1.5, 1.4, y1, -1, 1, False)
        if i % 2 == 0: extr('neon_gold', grow(P, .87, False), z-.14, z-.08, False, False)
    extr('trim', grow(P, .3), H, H+.3); extr('roof', grow(P, -.4), H+.3, H+.33)
    for k, (w, h) in enumerate(((4.4, 1.3), (3.1, 2.2), (1.8, 2.9))): box('wall', -w, y0+.4+k*.25, H+.3, w, y0+3.4-k*.25, H+.3+h); box('neon_gold', -w, y0+.37+k*.25, H+.12+h, w, y0+.4+k*.25, H+.2+h)
    disc('neon_white', 0, y0+.9, H+2.15, .55, .06); roofkit(x0, y0+3, x1, y1, H+.33, 8); done('apt_c')
# ---- 3. beach condo: staggered balconies, screen wall, planted roof with a pool
def condo():
    x0, x1, y0, y1 = -8.7, 8.7, -6.9, 8.1; H = 17.2; box('wall', x0, y0, 0, x1, y1, H, 'u'); box('dark', x0-.05, y0-.05, 0, x1+.05, y1+.05, .35); shop(-8, -2.6, y0, 3, None); shop(2.6, 8, y0, 3, None); box('glass_a', -1.7, y0-.05, .1, 1.7, y0, 2.9); box('wood', -2.4, y0-1.5, 3.1, 2.4, y0, 3.35); box('trim', x0-.1, y0-.6, 3.36, x1+.1, y0, 3.7)
    for i in range(5):
        z = 3.95+i*2.62
        for c in range(4):
            x = -6.3+c*4.2; w = 3.5; box('glass_a', x-w/2, y0-.03, z+.05, x+w/2, y0, z+2.1); [box('metal', x-w/2+w*k/3-.03, y0-.08, z, x-w/2+w*k/3+.03, y0, z+2.12) for k in range(4)]
            d = 1.45 if (i+c) % 2 else .95; box('trim', x-2.02, y0-d, z-.2, x+2.02, y0, z); rail(x-1.98, x+1.98, y0-d+.04, z)
            if (i*3+c) % 4 == 1: box('wood', x-1.5, y0-d+.12, z, x-.7, y0-d+.4, z+.35); box('plant', x-1.55, y0-d+.08, z+.35, x-.65, y0-d+.46, z+.95)
            if (i+c*2) % 3 == 0: box('band', x+.3, y0-.12, z, x+1.7, y0-.06, z+2.1)
        for c in range(5): box('trim', x0+c*4.2+(.05 if c < 4 else -.0)-(.12), y0-1.0, z-.2, x0+c*4.2+.12+(.05 if c < 4 else 0), y0, z+2.42)
        for s in (-1, 1):
            for y in (-3.6, 0, 3.6, 6.4): swin(y, z+.45, 1.6, 1.45, s*x1, s)
        for x in (-6, -2, 2, 6): win(x, z+.45, 1.8, 1.45, y1, -1, 1, False)
    box('trim', x0-.15, y0-1.0, H-.05, x1+.15, y1+.1, H+.2); box('neon_white', x0-.15, y0-1.03, H+.03, x1+.15, y0-1, H+.1); box('roof', x0+.2, y0+.2, H+.2, x1-.2, y1-.2, H+.24)
    rail(x0+.1, x1-.1, y0-.9, H+.2); box('trim', -3.6, y0+.6, H+.2, 3.6, y0+4, H+.6); box('pool', -3.3, y0+.9, H+.55, 3.3, y0+3.7, H+.62)
    for x in (-7.6, -5.2, 5.2, 7.6): box('wood', x-.07, y0+.5, H+.2, x+.07, y0+.64, H+2.7); box('wood', x-.07, y0+4, H+.2, x+.07, y0+4.14, H+2.7)
    for s in (-1, 1):
        for k in range(9): box('wood', s*6.4-1.4, y0+.4+k*.46, H+2.7, s*6.4+1.4, y0+.5+k*.46, H+2.82)
        box('plant', s*4.4-.25, y0+.6, H+.2, s*4.4+.25, y0+4, H+1.1)
    roofkit(x0, y0+5, x1, y1, H+.24, 5); done('apt_a')
# ---- 4. a tower that turns as it rises, with a lit crown
def tower():
    N = 40; top = 150
    def ring(z, d=0):
        k = z/top; a = k*math.radians(38); s = 1-.17*k; r = []
        for i in range(24):
            t = 6.28318*i/24; e = (abs(math.cos(t))**4+abs(math.sin(t))**4)**-.25; x, y = 12.1*s*e*math.cos(t), 11.4*s*e*math.sin(t); r.append(((x*(1+d/12))*math.cos(a)-(y*(1+d/12))*math.sin(a), (x*(1+d/12))*math.sin(a)+(y*(1+d/12))*math.cos(a)))
        return r
    box('trim', -15.5, -14.5, 0, 15.5, 14.5, .5); 
    for x in range(-14, 15, 4): box('trim', x-.3, -14.2, .5, x+.3, -13.6, 6); box('trim', x-.3, 13.6, .5, x+.3, 14.2, 6)
    box('glass_a', -13.6, -12.8, .5, 13.6, 12.8, 6); box('trim', -15.6, -14.6, 6, 15.6, 14.6, 6.7); box('neon_white', -15.63, -14.63, 6.25, 15.63, 14.63, 6.4, 'tu')
    for i in range(N):
        z0, z1 = 6.7+(top-6.7)*i/N, 6.7+(top-6.7)*(i+1)/N; A, B = ring(z0), ring(z1); S = ring(z0, .75)
        for k in range(24): q = (k+1)%24; quad('glass_a', (*A[k],z0), (*A[q],z0), (*B[q],z1), (*B[k],z1))
        extr('trim', S, z0, z0+.42)
        if i % 10 == 9: extr('neon_white', ring(z0, .8), z0+.1, z0+.3, False, False)
        for k in range(0, 24, 3): p = ring(z0, .35)[k]; q = ring(z1, .35)[k]; quad('trim', (p[0]-.13,p[1]-.13,z0), (p[0]+.13,p[1]+.13,z0), (q[0]+.13,q[1]+.13,z1), (q[0]-.13,q[1]-.13,z1))
    T = ring(top, .5); extr('trim', T, top, top+1); 
    for k in range(24): p = T[k]; box('trim', p[0]-.12, p[1]-.12, top+1, p[0]+.12, p[1]+.12, top+5.4)
    extr('neon_cyan', ring(top, .6), top+5.4, top+5.9, False, False); extr('roof', ring(top, -1), top+1, top+1.05); cyl('metal', 0, 0, top+1, top+7, 1.2, 10, .1); done('sky_b')
hotel(); bay(); condo(); tower()
