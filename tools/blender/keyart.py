"""blender -b --factory-startup -P keyart.py -- <assets dir> <posed people dir> <out dir> <scene> [width] [samples]
Films the loading-screen pictures with the game's own buildings, cars and people. Two layers per scene: <scene>_bg and <scene>_fg (transparent)."""
import bpy, sys, os, json, math, random, base64, tempfile
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--")+1:]; ASSETS, PPL, OUT, SC = A[:4]; W = int(A[4]) if len(A) > 4 else 1920; SPP = int(A[5]) if len(A) > 5 else 96
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = random.Random(4); FG = []; NIGHT = SC in ('chase', 'crew'); GLOW = {'strip': .7, 'chase': 1.5, 'roof': 1.2, 'crew': 1.3}[SC]
def mat(n, col=(.5,.5,.5), rough=.6, metal=0, emit=0, ecol=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col[:3], 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*(ecol or col)[:3], 1); b.inputs['Emission Strength'].default_value = emit
    return m
def window(m, dens=.42, power=3.2):
    """glass with lit rooms, one per 2.3 x 3 m"""
    T = m.node_tree; N, L = T.nodes, T.links; b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
    for k in ('Base Color', 'Metallic', 'Roughness', 'Emission Color', 'Transmission Weight', 'Alpha'):
        for l in list(b.inputs[k].links): L.remove(l)
    b.inputs['Base Color'].default_value = (.02,.035,.05,1); b.inputs['Metallic'].default_value = .3; b.inputs['Roughness'].default_value = .04; b.inputs['Transmission Weight'].default_value = 0; b.inputs['Alpha'].default_value = 1
    g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeVectorMath'); s.operation = 'DIVIDE'; s.inputs[1].default_value = (2.3, 2.3, 2.62); L.new(g.outputs['Position'], s.inputs[0]); f = N.new('ShaderNodeVectorMath'); f.operation = 'FLOOR'; L.new(s.outputs[0], f.inputs[0]); w = N.new('ShaderNodeTexWhiteNoise'); L.new(f.outputs[0], w.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; e[0].color = (0,0,0,1); e[1].position = 1-dens; e[1].color = (1,.5,.18,1); q = e.new(1-dens*.55); q.color = (.5,.24,.09,1); q = e.new(1-dens*.2); q.color = (1,.72,.42,1); q = e.new(1-dens*.06); q.color = (.45,.75,1,1)
    L.new(w.outputs['Value'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Emission Color']); fr = N.new('ShaderNodeVectorMath'); fr.operation = 'FRACTION'; s2 = N.new('ShaderNodeVectorMath'); s2.operation = 'DIVIDE'; s2.inputs[1].default_value = (1.15, 1.15, 2.62); L.new(g.outputs['Position'], s2.inputs[0]); L.new(s2.outputs[0], fr.inputs[0]); X = N.new('ShaderNodeSeparateXYZ'); L.new(fr.outputs[0], X.inputs[0]); G = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], G.inputs[0])
    def math_(op, a, b_=0.0, c=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b_)):
            if hasattr(v, 'links'): L.new(v, q.inputs[i])
            else: q.inputs[i].default_value = v
        return q.outputs[0]
    row = math_('MULTIPLY', math_('GREATER_THAN', X.outputs[2], .2), math_('ADD', math_('MULTIPLY', X.outputs[2], .75), .35)); face = math_('GREATER_THAN', math_('ABSOLUTE', G.outputs[1]), .7); mx = math_('GREATER_THAN', X.outputs[0], .09); my = math_('GREATER_THAN', X.outputs[1], .09); col = math_('ADD', math_('MULTIPLY', mx, face), math_('MULTIPLY', my, math_('SUBTRACT', 1.0, face)))
    L.new(math_('MULTIPLY', math_('MULTIPLY', row, col), power), b.inputs['Emission Strength'])
def load(path, loc=(0,0,0), rot=0, scale=1, fg=False, hide=('lod1',)):
    old = set(bpy.data.objects); mo = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=f'{ASSETS}/{path}'); new = [o for o in bpy.data.objects if o not in old]; e = bpy.data.objects.new('root', None); sc.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent = e
        if any(h in o.name.lower() for h in hide): o.hide_render = True
        if fg and o.type == 'MESH': FG.append(o)
    e.location = loc; e.rotation_euler.z = rot; e.scale = (scale,)*3
    for m in bpy.data.materials:
        if m in mo or not m.node_tree: continue
        if path.startswith('city/b'):
            if m.name.startswith('glass'): window(m, .26, .7 if SC == 'strip' else 1.5)
            if m.name.startswith('neon'): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = 5*GLOW
    return new
def person(n, loc, rot=0):
    d = json.load(open(f'{PPL}/{n}.json')); im = {}
    for k, u in d['tex']:
        p = os.path.join(tempfile.gettempdir(), f'ka_{SC}_{n}_{k[:8]}.png'); open(p, 'wb').write(base64.b64decode(u.split(',')[1])); im[k] = bpy.data.images.load(p)
    e = bpy.data.objects.new(n, None); sc.collection.objects.link(e); low = min(np.frombuffer(base64.b64decode(m['pos']), np.float32)[1::3].min() for m in d['ms']); e.location = (loc[0], loc[1], loc[2]-low); e.rotation_euler.z = rot
    for i, m in enumerate(d['ms']):
        P = np.frombuffer(base64.b64decode(m['pos']), np.float32).reshape(-1, 3); U = np.frombuffer(base64.b64decode(m['uv']), np.float32).reshape(-1, 2); X = np.frombuffer(base64.b64decode(m['idx']), np.uint32).reshape(-1, 3)
        me = bpy.data.meshes.new(n); me.from_pydata(np.stack([P[:,0], -P[:,2], P[:,1]], 1).tolist(), [], X.tolist()); uv = me.uv_layers.new(); q = U[X.reshape(-1)].copy()
        if not m['flip']: q[:,1] = 1-q[:,1]
        uv.data.foreach_set('uv', q.reshape(-1)); me.shade_smooth(); ma = mat(f'{n}{i}', m['color'], min(1, m['rough']), m['metal']); T = ma.node_tree; b = T.nodes['Principled BSDF']
        if m['tex']:
            t = T.nodes.new('ShaderNodeTexImage'); t.image = im[m['tex']]; T.links.new(t.outputs[0], b.inputs['Base Color']); T.links.new(t.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .55; b.inputs['Subsurface Weight'].default_value = .06; b.inputs['Subsurface Radius'].default_value = (.02,.008,.004)
        if m['n'] in im: t = T.nodes.new('ShaderNodeTexImage'); t.image = im[m['n']]; t.image.colorspace_settings.name = 'Non-Color'; nm = T.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .8; T.links.new(t.outputs[0], nm.inputs[1]); T.links.new(nm.outputs[0], b.inputs['Normal'])
        o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.parent = e; me.materials.append(ma); FG.append(o)
        w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .0002
    return e
def car(n, loc, rot, fg=True, lights=True, cop=False):
    load(f'cars/{n}.glb', loc, rot, fg=fg); j = json.load(open(f'{ASSETS}/cars/{n}.json')); c, s = math.cos(rot), math.sin(rot); at = lambda x, y, z: (loc[0]+x*c-y*s, loc[1]+x*s+y*c, loc[2]+z)
    if lights:
        hx, hy, hz = {'spider': (.79, .47, .665), 'police': (.7, .1, .9)}.get(n, (.68, .12, .7))
        for x in (-hx, hx): spot(at(x, j['y0']-.05, hz), at(x*1.1, j['y0']-14, -.2), 420, (1,.9,.75), 46); ball(at(x, j['y0']+hy, hz), .035, (1,.93,.8), 90, fg)
    if cop:
        for x, col in ((-.4, (1,.02,.05)), (.4, (.03,.12,1))): point(at(x, -.1, j['H']+.35), 1500, col, .12); ball(at(x, -.1, j['H']+.02), .09, col, 70, fg)
def link(name, L, loc): o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc; return o
def aim(o, to): o.rotation_euler = (Vector(to)-Vector(o.location)).to_track_quat('-Z', 'Y').to_euler(); return o
def spot(a, to, e, col, ang): L = bpy.data.lights.new('s', 'SPOT'); L.energy = e; L.color = col; L.spot_size = math.radians(ang); L.shadow_soft_size = .08; return aim(link('s', L, a), to)
def point(a, e, col, r=.1): L = bpy.data.lights.new('p', 'POINT'); L.energy = e; L.color = col; L.shadow_soft_size = r; return link('p', L, a)
def area(a, to, e, col, s=2): L = bpy.data.lights.new('a', 'AREA'); L.energy = e; L.color = col; L.size = s; o = aim(link('a', L, a), to); o.visible_camera = False; o.visible_glossy = False; return o
def ball(a, r, col, e, fg=False):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=a, segments=12, ring_count=8); o = bpy.context.object; o.data.materials.append(mat('b', col, .5, 0, e))
    if fg: FG.append(o)
def plane(x0, y0, x1, y1, z, m): me = bpy.data.meshes.new('p'); me.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [], [(0,1,2,3)]); me.materials.append(m); o = bpy.data.objects.new('p', me); sc.collection.objects.link(o); return o
def cube(x0, y0, z0, x1, y1, z1, m): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); o = bpy.context.object; o.scale = (x1-x0,y1-y0,z1-z0); o.data.materials.append(m); return o
def ground(col, wet, scale=.35):
    m = mat('g', col, .5); T = m.node_tree; b = T.nodes['Principled BSDF']; g = T.nodes.new('ShaderNodeNewGeometry'); n = T.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 5; r = T.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .4; r.inputs[2].default_value = .62; r.inputs[3].default_value = .04 if wet else .45; r.inputs[4].default_value = .33 if wet else .8
    T.links.new(g.outputs['Position'], n.inputs['Vector']); T.links.new(n.outputs[0], r.inputs[0]); T.links.new(r.outputs[0], b.inputs['Roughness']); f = T.nodes.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 38; T.links.new(g.outputs['Position'], f.inputs['Vector']); u = T.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .12 if wet else .3; u.inputs['Distance'].default_value = .01; T.links.new(f.outputs[0], u.inputs['Height']); T.links.new(u.outputs[0], b.inputs['Normal']); return m
def palm(x, y, h=8, seed=0, fg=False):
    r = random.Random(seed); bx, by = r.uniform(-.7,.7), r.uniform(-.5,.5); tr = mat('trunk', (.22,.15,.1), .9); lf = palm.leaf; V, F = [], []
    for i in range(15):
        t = i/14; cx, cy, rr = x+bx*t*t, y+by*t*t, .2-.09*t+(.03 if i % 2 else 0)+.14*max(0, .1-t)/.1
        V += [(cx+rr*math.cos(k*.785), cy+rr*math.sin(k*.785), h*t) for k in range(8)]
        if i: a = (i-1)*8; F += [(a+k, a+(k+1)%8, a+8+(k+1)%8, a+8+k) for k in range(8)]
    me = bpy.data.meshes.new('t'); me.from_pydata(V, [], F); me.materials.append(tr); me.shade_smooth(); o = bpy.data.objects.new('t', me); sc.collection.objects.link(o); V, F = [], []; X, Y = x+bx, y+by
    for k in range(26):
        a = k*2.4+r.random()*.3; up = 1.15-k/26*1.9; L = r.uniform(2.6, 3.5); pts = []; px, pz, th = 0, h, up
        for s in range(13): pts.append((px, pz, th)); px += math.cos(th)*L/12; pz += math.sin(th)*L/12; th -= .13+.012*s
        for s in range(1, 13):
            for q in (0, .25, .5, .75):
                t = min(12, s+q); i0 = int(t); i1 = min(12, i0+1); f = t-i0; qx = pts[i0][0]*(1-f)+pts[i1][0]*f; qz = pts[i0][1]*(1-f)+pts[i1][1]*f; wl = .72*math.sin(min(1, t/12*1.08)*3.0)**.6+.1
                for sd in (-1, 1): n = len(V); c, S = math.cos(a), math.sin(a); tip = (qx+.42*wl, sd*wl*.85, qz-.28*wl-.1*r.random()); loc = [(qx-.05, 0, qz), (qx+.07, 0, qz), tip]; V += [(X+p[0]*c-p[1]*S, Y+p[0]*S+p[1]*c, p[2]) for p in loc]; F.append((n, n+1, n+2))
    me = bpy.data.meshes.new('l'); me.from_pydata(V, [], F); me.materials.append(lf); o2 = bpy.data.objects.new('l', me); sc.collection.objects.link(o2)
    if fg: FG.extend((o, o2))
palm.leaf = mat('leaf', (.05,.12,.025), .5)
def lamp(x, y, d, col=(1,.62,.3), e=500):
    m = lamp.m; cube(x-.06, y-.06, 0, x+.06, y+.06, 6.2, m); cube(min(x, x)-.05, min(y, y+d*1.8), 6.1, x+.05, max(y, y+d*1.8), 6.2, m); cube(x-.14, y+d*1.8-.3, 6.02, x+.14, y+d*1.8+.3, 6.1, mat('lh', col, .5, 0, 25)); spot((x, y+d*1.8, 5.95), (x, y+d*1.8, 0), e, col, 130)
lamp.m = mat('lampm', (.03,.03,.035), .5, .6)
def sky(stops, strength, clouds=.5, ccol=(1,.45,.35), sun=None, turn=0):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; T = w.node_tree; N, L = T.nodes, T.links; c = N.new('ShaderNodeTexCoord'); x = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['Generated'], x.inputs[0]); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    for i, (p, col) in enumerate(stops):
        q = e[i] if i < 2 else e.new(p); q.position = p; q.color = (*col, 1)
    L.new(x.outputs[2], r.inputs[0]); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 9); L.new(c.outputs['Generated'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.4; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .56; n.inputs['Distortion'].default_value = .5; L.new(mp.outputs[0], n.inputs['Vector'])
    k = N.new('ShaderNodeMapRange'); k.inputs[1].default_value = .5; k.inputs[2].default_value = .74; k.inputs[4].default_value = clouds; L.new(n.outputs[0], k.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(k.outputs[0], mx.inputs[0]); L.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*ccol, 1); out = mx.outputs[2]
    if sun:
        d, col, p = sun; v = N.new('ShaderNodeVectorMath'); v.operation = 'DOT_PRODUCT'; v.inputs[1].default_value = Vector(d).normalized(); L.new(c.outputs['Generated'], v.inputs[0]); g = N.new('ShaderNodeValToRGB'); q = g.color_ramp.elements; q[0].position = .8; q[0].color = (0,0,0,1); q[1].position = .9994; q[1].color = (*[min(1, z) for z in col], 1); h = q.new(.985); h.color = (*[z*.42 for z in col], 1); h = q.new(.9992); h.color = (*[z*.62 for z in col], 1); L.new(v.outputs['Value'], g.inputs[0]); ad = N.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs[0].default_value = p; L.new(out, ad.inputs[6]); L.new(g.outputs[0], ad.inputs[7]); out = ad.outputs[2]
        s = bpy.data.lights.new('sun', 'SUN'); s.energy = p*2.6; s.color = col; s.angle = .03; so = bpy.data.objects.new('sun', s); so.rotation_euler = Vector(d).normalized().to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so)
    b = N['Background']; L.new(out, b.inputs[0]); b.inputs[1].default_value = strength
def camera(a, to, lens, focus=None, f=2.8):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 3000; o = aim(link('c', c, a), to); sc.camera = o
    if focus: c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus)-Vector(a)).length; c.dof.aperture_fstop = f
SUNSET = [(0, (1,.33,.12)), (.07, (1,.24,.24)), (.2, (.62,.13,.42)), (.42, (.17,.1,.42)), (.8, (.04,.05,.2))]; DUSK = [(0, (.95,.26,.2)), (.06, (.75,.14,.32)), (.17, (.28,.08,.36)), (.4, (.05,.05,.2)), (.8, (.012,.018,.07))]; NIGHTS = [(0, (.16,.05,.18)), (.08, (.07,.035,.14)), (.25, (.018,.018,.06)), (.6, (.006,.008,.025)), (.9, (.003,.004,.014))]
def street(wet, seaside=True):
    road = ground((.035,.036,.04) if wet else (.07,.068,.07), wet); plane(-60, -5, 300, 5, 0, road); pave = ground((.2,.17,.16), False, 1.2)
    for s in (1, -1): cube(-60, min(s*5, s*9.2), -.2, 300, max(s*5, s*9.2), .14, pave)
    line = mat('line', (.75,.72,.62), .6)
    for i in range(60): plane(-40+i*5, -.08, -37.6+i*5, .08, .006, line)
    for s in (-1, 1): plane(-60, s*4.6-.05, 300, s*4.6+.05, .006, line)
if SC == 'strip':
    sky(SUNSET, 1.05, .75, (1,.36,.3), ((1,-.2,.075), (1,.5,.18), 1.0)); street(False); sand = ground((.5,.36,.24), False, .6); plane(-60, -26, 300, -9.2, .02, sand); sea = ground((.02,.08,.1), True, .8); plane(-100, -900, 1500, -26, .0, sea)
    x = -6
    for i, n in enumerate(['old_a', 'apt_c', 'old_a', 'apt_a', 'hotel', 'old_a', 'apt_c', 'mod5', 'apt_a', 'vista']): w = {'old_a': 15, 'apt_c': 17.5, 'apt_a': 19, 'hotel': 24, 'mod5': 22, 'vista': 26}[n]; load(f'city/b/{n}.glb', (x+w/2, 17.2, .1)); x += w
    for i in range(14): palm(3+i*9.5, 7.4+R.uniform(-.3,.3), R.uniform(7,9.5), i); palm(-1+i*8.5, -8.2-R.uniform(0,3), R.uniform(7.5,11), 40+i)
    car('spider', (7.4, -1.2, 0), math.radians(-52)); person('lena', (4.75, -2.35, 0), math.radians(-88)); person('marco', (5.15, 1.0, 0), math.radians(-62))
    area((0, 3.5, 3.4), (6, -1, 1), 160, (1,.66,.5), 3); area((1, -5, 2.5), (6, -1.5, 1), 90, (.75,.55,1), 2.5); camera((-.6, -1.0, 1.25), (7.2, -.75, 1.75), 31, (6.0, -2.2, 1.3), 3.5)
if SC == 'chase':
    sky(NIGHTS, 1.2, .5, (.16,.06,.2)); street(True); x = -14
    for i, n in enumerate(['old_a', 'apt_c', 'old_a', 'apt_a', 'old_a', 'apt_c', 'hotel', 'apt_a']): w = {'old_a': 15, 'apt_c': 17.5, 'apt_a': 19, 'hotel': 24}[n]; load(f'city/b/{n}.glb', (x+w/2, 17.2, .1)); x += w
    x = -8
    for i, n in enumerate(['apt_c', 'old_a', 'apt_a', 'old_a', 'apt_c', 'old_a', 'apt_a']): w = {'old_a': 15, 'apt_c': 17.5, 'apt_a': 19}[n]; load(f'city/b/{n}.glb', (x+w/2, -17.2, .1), math.pi); x += w
    load('city/b/sky_b.glb', (190, 10, 0), .3)
    for i in range(9): palm(6+i*11, 7.3, R.uniform(7,9), i); palm(1+i*11, -7.3, R.uniform(7,9), 30+i); lamp(11.5+i*13, 8.2, -1, (1,.5,.85) if i % 2 else (.4,.75,1), 900)
    car('spider', (7.6, .5, 0), math.radians(-72)); car('police', (17.5, -2.3, 0), math.radians(-84), True, True, True); car('police', (19, 3.5, 0), math.radians(-99), True, True, True)
    area((1, 4, 3), (7, .5, .6), 130, (1,.25,.6), 2.5); area((1.5, -4, 2.2), (7, .5, .6), 110, (.2,.6,1), 2.5); camera((-.4, -1.25, .55), (9.5, .35, 1.75), 30, (6, .3, .7), 4)
if SC == 'roof':
    sky(DUSK, 1.05, .55, (.9,.2,.3), ((.35,1,.03), (1,.36,.16), .8)); deck = ground((.26,.15,.1), False, 1); plane(-20, -8, 20, 6.2, 0, deck); wh = mat('wh', (.7,.66,.62), .5)
    for i in range(40): cube(-20+i, -8, 0, -19.985+i, 6.2, .004, mat('gap', (.02,.015,.01), .9))
    cube(-20, 6, 0, 20, 6.35, .42, wh); gl = mat('rail', (.5,.7,.75), .02); gl.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1; cube(-20, 6.16, .42, 20, 6.18, 1.15, gl); cube(-20, 6.13, 1.15, 20, 6.21, 1.2, mat('rm', (.5,.5,.5), .25, 1))
    pool = mat('pool', (.02,.4,.5), .02, 0, .7, (.02,.5,.65)); cube(-9.5, .4, 0, -2.2, 5.3, .12, wh); wt = ground((.01,.2,.26), True, 2.2); b = wt.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.02,.5,.62,1); b.inputs['Emission Strength'].default_value = .55; plane(-9.2, .7, -2.5, 5, .125, wt); cube(-9.55, .35, .03, -2.15, .4, .07, mat('strip', (.1,.8,1), .5, 0, 8))
    plane(-1500, 40, 1500, 2500, -62, ground((.02,.02,.03), True, .01)); T = ['off1', 'vista', 'off3', 'brut', 'off2', 'hotel', 'mod5', 'apt_a', 'medapt']; got = {}
    def tower(n, x, y, rot, z):
        if n not in got: got[n] = [o for o in load(f'city/b/{n}.glb', (x, y, z), rot) if o.type == 'MESH']; return
        e = bpy.data.objects.new('i', None); sc.collection.objects.link(e); e.location = (x, y, z); e.rotation_euler.z = rot
        for o in got[n]: c = o.copy(); c.parent = e; sc.collection.objects.link(c)
    tower('sky_b', 118, 235, .4, -62); tower('sky_b', -112, 300, 1.2, -62); tower('sky_b', 20, 520, .1, -62)
    for i in range(120): y = 190+R.random()**1.3*620; x = R.uniform(-1, 1)*(40+y*.8); tower(T[i % len(T)], x, y, R.choice((0, 1.571, 3.1416)), -62)
    for i in range(3): palm(9.5+i*2.6, 5.2-i*.6, 3.4+i*.5, i)
    person('rosa', (.55, 5.35, 0), math.radians(158)); person('tarek', (2.05, 5.0, 0), math.radians(215)); area((4.5, 1.5, 3), (1.2, 5, 1.1), 85, (1,.5,.35), 2); area((-3, 2.5, .5), (.5, 5, 1.1), 45, (.15,.75,1), 2)
    camera((-.2, -.2, 1.62), (1.9, 12, 2.3), 27, (1.2, 5.2, 1.3), 4)
if SC == 'crew':
    sky(NIGHTS, 1.1, .45, (.2,.05,.16)); plane(-80, -40, 80, 60, 0, ground((.035,.035,.042), True))
    for n, x, y, r in (('old_a', -9, 24, 0), ('apt_c', 8, 25, 0), ('apt_a', 27, 25, 0), ('apt_a', -27.5, 25, 0), ('off1', 6, 66, 0), ('sky_b', -34, 120, .5), ('vista', 40, 70, 0)): load(f'city/b/{n}.glb', (x, y, 0), r)
    for i, x in enumerate((-14, -4.5, 5, 14)): palm(x, 14.5, 7.5+i % 2, i)
    car('spider', (-3.9, 8.0, 0), math.radians(28), False); car('concept', (4.4, 8.4, 0), math.radians(-24), False)
    person('gun1', (-1.25, 1.3, 0), math.radians(8)); person('gun2', (1.2, 1.2, 0), math.radians(-14)); person('walk', (0, .3, 0), 0)
    area((-3.6, 4.6, 3.6), (0, .8, 1.3), 330, (1,.12,.45), 1.2); area((3.8, 4.4, 3.4), (0, .8, 1.3), 330, (.1,.55,1), 1.2); area((-1.8, -4.5, 2.6), (0, .5, 1.45), 135, (1,.76,.62), 2); camera((.12, -4.7, 1.02), (.05, 1.5, 1.38), 38, (0, .3, 1.4), 2.2)
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.sample_clamp_indirect = 8; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type != 'CPU') for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as e: print('no gpu', e)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35; sc.render.resolution_x = W; sc.render.resolution_y = W*9//16; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
F = set(FG)
for o in FG: o.visible_camera = False
sc.render.filepath = f'{OUT}/{SC}_bg.png'; bpy.ops.render.render(write_still=True)
for o in sc.objects:
    if o.type == 'MESH': o.visible_camera = o in F
sc.render.film_transparent = True; sc.render.filepath = f'{OUT}/{SC}_fg.png'; bpy.ops.render.render(write_still=True); print('DONE', SC)
