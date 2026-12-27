# Original fictional guns, built from bevelled side profiles. blender -b --factory-startup -P make_guns.py -- <out dir>
# In Blender: forward = -Y, up = Z, bottom of the grip at Z 0, centred along the length.
import bpy, sys, math, os
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
def lin(h): return tuple(((int(h[i:i+2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)) + (1,)
MATS = {}
def mat(n):
    if n not in MATS:
        col, ro, me = dict(steel=('#3b3f46', .34, .9), black=('#17191d', .5, .55), poly=('#24262a', .78, 0), tan=('#9c8259', .75, 0), olive=('#4d5339', .78, 0), wood=('#6d3d1f', .48, 0), gold=('#c99a3f', .26, 1), chrome=('#b9bec6', .2, 1), red=('#b3261e', .45, 0), glass=('#28506a', .08, .3), brass=('#b98a3a', .3, 1), white=('#cfd2d4', .55, 0))[n]
        m = bpy.data.materials.new('g_' + n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = me; m.use_backface_culling = True; MATS[n] = m
    return MATS[n]
PARTS = []
def obj(verts, faces, m, bev, seg=2):
    me = bpy.data.meshes.new('p'); me.from_pydata(verts, [], faces); me.materials.append(mat(m)); o = bpy.data.objects.new('p', me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35); b.harden_normals = True
    for p in me.polygons: p.use_smooth = True
    if bev: bpy.ops.object.modifier_apply(modifier='b')
    o.select_set(False); PARTS.append(o); return o
# side profile: (forward, up) points, extruded across the width
def prof(pts, w, m, bev=.0025, x=0):
    n = len(pts); v = [(x + s * w / 2, -f, z) for s in (-1, 1) for f, z in pts]
    return obj(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, bev)
def box(f0, f1, z0, z1, w, m, bev=.0025, x=0): return prof([(f0, z0), (f1, z0), (f1, z1), (f0, z1)], w, m, bev, x)
def cyl(f0, f1, z, r, m, x=0, n=20, r2=None, bev=.0012):
    r2 = r2 or r; v = [(x + math.cos(a) * q, -f, z + math.sin(a) * q) for f, q in ((f0, r), (f1, r2)) for a in [i / n * math.tau for i in range(n)]]
    return obj(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, bev, 1)
def across(f, z, r, w, m, n=16, x=0): # a drum or pin lying across the gun
    v = [(x + s * w / 2, -(f + math.cos(a) * r), z + math.sin(a) * r) for s in (-1, 1) for a in [i / n * math.tau for i in range(n)]]
    return obj(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, .0018, 1)
def bore(f, z, r): cyl(f - .002, f + .0008, z, r, 'poly', n=14, bev=0)
def guard(f0, f1, z0, z1, m='black', w=.009): # trigger guard and trigger
    t = .0055; prof([(f0, z1), (f0, z0 + .008), (f0 + .008, z0), (f1 - .006, z0), (f1, z0 + .008), (f1, z1), (f1 - t, z1), (f1 - t, z0 + .01), (f1 - .009, z0 + t), (f0 + .01, z0 + t), (f0 + t, z0 + .01), (f0 + t, z1)], w, m, .001)
    c = (f0 + f1) / 2 - .004; prof([(c, z1), (c + .009, z1), (c + .007, z0 + .02), (c + .012, z0 + .009), (c + .006, z0 + .009), (c + .001, z0 + .02)], .006, 'steel', .001)
def rail(f0, f1, z, m='black', w=.02):
    box(f0, f1, z, z + .005, w, m, .001); n = int((f1 - f0) / .012)
    for i in range(n): a = f0 + (f1 - f0) * (i + .25) / n; box(a, a + .0062, z + .0045, z + .0092, w, m, .0007)
def slots(f0, f1, z0, z1, w, n, m='poly', sl=.004): # dark grooves on both sides
    for i in range(n):
        a = f0 + (f1 - f0) * i / n; d = (f1 - f0) / n * .5
        for s in (-1, 1): prof([(a, z0), (a + d, z0), (a + d + sl, z1), (a + sl, z1)], .0016, m, 0, s * (w / 2 + .0002))
def grip(f, z1, m='poly', w=.028, h=.1, back=.034): prof([(f - .02 - back, 0), (f + .018 - back, -.0 + .004), (f + .022, z1), (f - .024, z1), (f - .032, z1 - .02)], w, m, .006); slots(f - .012 - back * .7, f + .012 - back * .7, h * .2, h * .62, w, 3, 'black', .012)
def scope(f0, f1, z, r=.017):
    cyl(f0, f1, z, r * .72, 'black'); cyl(f0 - .004, f0 + .045, z, r, 'black'); cyl(f1 - .06, f1, z, r * .8, 'black', r2=r * 1.22); cyl(f1 - .004, f1 + .001, z, r * 1.05, 'glass', bev=0); cyl(f0 - .005, f0 - .0035, z, r * .85, 'glass', bev=0)
    c = (f0 + f1) / 2; cyl(c - .008, c + .008, z + r * .8, .007, 'black'); across(c, z, .008, r * 2.5, 'black')
    for q in (c - .045, c + .035): box(q, q + .014, z - r - .012, z - r * .4, .022, 'black', .002)
def reflex(f, z): prof([(f, z), (f + .042, z), (f + .042, z + .012), (f, z + .012)], .026, 'black', .003); box(f + .028, f + .034, z + .01, z + .04, .03, 'black', .003); box(f + .0275, f + .0345, z + .015, z + .036, .021, 'glass', .001)
def mag(f0, f1, top, bot, lean, w, m, n=3): prof([(f0, top), (f1, top), (f1 + lean * .45, (top + bot) / 2), (f1 + lean, bot), (f0 + lean, bot - .006), (f0 + lean * .45, (top + bot) / 2)], w, m, .003); slots(f0 + lean * .6 + .008, f1 + lean * .6 - .006, bot + .012, (top + bot) / 2, w, n, 'black', -.004)
def finish(k, L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in PARTS: o.select_set(True)
    bpy.context.view_layer.objects.active = PARTS[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = 'body'; PARTS.clear()
    ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]; my = (min(ys) + max(ys)) / 2; mz = min(zs); s = L / (max(ys) - min(ys))
    for v in o.data.vertices: v.co = Vector((v.co.x * s, (v.co.y - my) * s, (v.co.z - mz) * s))
    o.data.calc_loop_triangles(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'w_' + k + '.glb'), export_format='GLB', export_yup=True, use_selection=True, export_animations=False, export_texcoords=False)
    d = o.dimensions; print('GUN', k, len(o.data.loop_triangles), [round(x * 1, 3) for x in d]); bpy.data.objects.remove(o)

# --- Basalt .50: heavy square pistol
prof([(-.095, .112), (.135, .112), (.135, .148), (.12, .155), (-.095, .155)], .031, 'chrome', .0035); slots(-.09, -.055, .118, .15, .031, 6); slots(.075, .115, .118, .15, .031, 4); box(-.07, .118, .098, .114, .027, 'steel'); box(.03, .125, .088, .1, .02, 'black')
prof([(-.09, 0), (-.045, 0), (-.012, .1), (-.082, .112), (-.075, .085)], .032, 'black', .006); slots(-.072, -.04, .018, .07, .032, 4, 'poly', .012); box(-.092, -.044, -.008, .001, .034, 'steel'); guard(-.018, .042, .055, .1); cyl(.13, .139, .134, .0095, 'steel'); bore(.139, .134, .0062); box(-.088, -.078, .154, .163, .02, 'black', .001); box(.118, .126, .154, .164, .005, 'red', .001); prof([(-.1, .125), (-.088, .125), (-.09, .15), (-.105, .152)], .01, 'steel', .001); finish('heavy', .27)
# --- Zanbur Micro: tiny machine pistol
box(-.11, .1, .1, .158, .034, 'black', .004); slots(-.1, .08, .128, .148, .034, 9); cyl(.095, .165, .132, .012, 'steel'); cyl(.13, .168, .132, .016, 'black'); bore(.168, .132, .008); prof([(-.045, .005), (.0, .005), (.004, .104), (-.042, .104)], .03, 'poly', .005); mag(-.037, -.006, .01, -.075, 0, .02, 'steel', 2); guard(.0, .058, .058, .103); rail(-.09, .06, .157); prof([(.066, .1), (.092, .1), (.086, .045), (.07, .045)], .024, 'poly', .005)
for s in (-1, 1): prof([(-.11, .14), (-.11, .148), (-.215, .15), (-.225, .148), (-.225, .06), (-.216, .06), (-.214, .14)], .005, 'steel', .001, s * .014)
box(-.226, -.215, .058, .068, .034, 'poly', .002); reflex(-.03, .166); finish('micro', .4)
# --- Wadi Carbine: short modern rifle, sand furniture
prof([(-.12, .11), (.12, .11), (.12, .172), (-.12, .172)], .036, 'black', .004); prof([(.0, .085), (.06, .085), (.062, .112), (-.002, .112)], .032, 'black', .003); grip(-.055, .112, 'tan'); guard(-.045, .012, .062, .112); mag(.004, .054, .09, -.04, .02, .024, 'tan'); prof([(.12, .118), (.34, .122), (.34, .168), (.12, .17)], .04, 'tan', .006); slots(.135, .33, .132, .156, .04, 9); rail(-.11, .335, .171); cyl(.33, .44, .146, .0085, 'steel'); cyl(.425, .48, .146, .0125, 'black'); bore(.48, .146, .007)
for q in (.44, .455, .468): cyl(q, q + .004, .146, .0135, 'steel')
cyl(-.25, -.11, .148, .0145, 'black'); prof([(-.34, .06), (-.322, .06), (-.29, .115), (-.2, .13), (-.2, .165), (-.33, .168), (-.34, .16)], .034, 'tan', .006); box(-.348, -.338, .058, .17, .034, 'poly', .003); reflex(.0, .181); prof([(.2, .12), (.225, .12), (.215, .05), (.198, .05)], .026, 'poly', .006); box(.02, .06, .138, .155, .0375, 'steel', .001); finish('carbine', .78)
# --- Storm 12: drum-fed automatic shotgun
prof([(-.13, .1), (.13, .1), (.14, .13), (.14, .18), (-.13, .18)], .046, 'black', .006); grip(-.075, .102, 'poly', .032); guard(-.062, .005, .055, .102); across(.06, .042, .062, .05, 'steel', 28); across(.06, .042, .03, .054, 'black', 20)
for i in range(6): across(.06 + math.cos(i * 1.047) * .043, .042 + math.sin(i * 1.047) * .043, .007, .053, 'black', 10)
box(.03, .09, .085, .105, .034, 'black'); prof([(.14, .108), (.33, .112), (.33, .165), (.14, .172)], .05, 'olive', .008); slots(.155, .32, .122, .152, .05, 7); cyl(.32, .47, .15, .0155, 'steel'); cyl(.32, .42, .118, .011, 'black'); cyl(.44, .49, .15, .021, 'black'); bore(.49, .15, .0125); rail(-.12, .32, .177); prof([(-.38, .03), (-.355, .03), (-.29, .1), (-.13, .115), (-.13, .165), (-.37, .16)], .04, 'olive', .008); box(-.392, -.378, .028, .162, .042, 'poly', .005); box(.02, .08, .145, .165, .0475, 'steel', .001); box(-.09, -.075, .186, .205, .014, 'black', .001); box(.3, .31, .186, .208, .005, 'red', .001); finish('auto12', .84)
# --- Qamar DMR: long accurate rifle with walnut stock
prof([(-.14, .11), (.14, .11), (.14, .165), (-.12, .168), (-.14, .155)], .036, 'steel', .004); mag(.02, .078, .112, .03, .006, .026, 'black', 3); guard(-.055, .008, .066, .112); prof([(-.43, .035), (-.41, .035), (-.3, .078), (-.2, .07), (-.155, .012), (-.12, .012), (-.1, .06), (-.075, .112), (-.14, .15), (-.43, .162)], .036, 'wood', .009); box(-.445, -.428, .032, .163, .038, 'poly', .004); prof([(-.36, .158), (-.23, .152), (-.23, .176), (-.35, .182)], .03, 'wood', .006); prof([(.14, .112), (.42, .124), (.42, .16), (.14, .162)], .042, 'wood', .008); slots(.17, .4, .135, .15, .042, 6, 'black'); cyl(.41, .66, .148, .0095, 'steel'); cyl(.65, .72, .148, .0145, 'black'); bore(.72, .148, .007)
for q in (.665, .68, .695): cyl(q, q + .005, .148, .0155, 'steel')
rail(-.11, .13, .167); scope(-.12, .13, .213); across(-.02, .15, .005, .05, 'steel')
for s in (-1, 1): cyl(.39, .395, .11, .004, 'steel', s * .014); prof([(.2, .112), (.385, .114), (.385, .106), (.2, .104)], .007, 'steel', .001, s * .014)
finish('dmr', 1.12)
# --- Thunderhead: belt-fed machine gun
prof([(-.17, .09), (.16, .09), (.16, .175), (.12, .19), (-.13, .19), (-.17, .165)], .058, 'black', .006); prof([(-.1, .188), (.11, .188), (.09, .204), (-.09, .204)], .05, 'steel', .004); grip(-.1, .092, 'poly', .034); guard(-.088, -.02, .045, .092); box(.0, .13, -.01, .082, .1, 'olive', .008, -.018); slots(.012, .12, .01, .065, .1, 5, 'black'); 
for i in range(9): cyl(.03, .078, .098 + i * .0085, .0042, 'brass', -.034 - math.sin(i / 8 * 3.1) * .018, 10); cyl(.078, .09, .098 + i * .0085, .0038, 'steel', -.034 - math.sin(i / 8 * 3.1) * .018, 10, .001, 0)
prof([(.16, .105), (.36, .11), (.36, .165), (.16, .172)], .054, 'olive', .008); slots(.18, .35, .12, .155, .054, 7, 'black'); cyl(.35, .62, .152, .013, 'steel'); cyl(.36, .55, .122, .009, 'black'); cyl(.6, .67, .152, .019, 'black', r2=.023); bore(.67, .152, .011)
for i in range(8): cyl(.38 + i * .026, .39 + i * .026, .152, .018, 'black')
prof([(.12, .2), (.24, .222), (.24, .234), (.12, .214)], .018, 'black', .004); prof([(-.43, .02), (-.41, .02), (-.33, .09), (-.17, .1), (-.17, .165), (-.43, .165)], .044, 'olive', .009); box(-.445, -.428, .018, .167, .046, 'poly', .005)
for s in (-1, 1): prof([(.5, .125), (.51, .125), (.4, .085), (.39, .09)], .01, 'steel', .002, s * .02); prof([(.33, .078), (.405, .09), (.4, .1), (.33, .088)], .011, 'steel', .002, s * .022)
box(.58, .59, .165, .205, .005, 'red', .001); rail(-.08, .08, .203); finish('lmg', 1.08)
# --- Comet: six-shot launcher
prof([(-.15, .1), (-.03, .1), (-.03, .2), (-.12, .2), (-.15, .175)], .046, 'black', .007); grip(-.09, .102, 'poly', .034); guard(-.075, -.012, .052, .102); cyl(-.03, .13, .152, .063, 'steel', n=28); cyl(-.036, -.028, .152, .066, 'black', n=28); cyl(.128, .137, .152, .066, 'black', n=28)
for i in range(6):
    a = i * 1.047 + .52; cyl(-.02, .126, .152 + math.sin(a) * .049, .0175, 'black', math.cos(a) * .049, 14); cyl(.136, .139, .152 + math.sin(a) * .039, .0175, 'brass', math.cos(a) * .039, 14)
box(-.05, .15, .214, .226, .02, 'black'); cyl(.13, .4, .191, .025, 'olive', n=24); cyl(.38, .42, .191, .03, 'black', n=24); bore(.42, .191, .0205); prof([(.14, .13), (.3, .15), (.3, .168), (.14, .166)], .03, 'black', .006); prof([(.21, .152), (.24, .152), (.232, .07), (.21, .07)], .03, 'poly', .008); rail(-.02, .14, .226); reflex(.02, .235); cyl(-.3, -.14, .165, .013, 'steel'); prof([(-.38, .06), (-.36, .06), (-.31, .13), (-.24, .145), (-.24, .185), (-.38, .185)], .038, 'olive', .008); box(-.394, -.378, .058, .187, .04, 'poly', .005); finish('launcher', .78)
# --- Sunset: gold and wood lever-action
prof([(-.1, .1), (.1, .1), (.1, .152), (.07, .16), (-.07, .16), (-.1, .14)], .034, 'gold', .005); prof([(-.43, .022), (-.41, .018), (-.27, .062), (-.17, .06), (-.09, .1), (-.09, .143), (-.17, .125), (-.43, .13)], .036, 'wood', .009); box(-.443, -.427, .015, .131, .038, 'gold', .004); prof([(.1, .102), (.36, .112), (.36, .142), (.1, .148)], .038, 'wood', .009); cyl(.09, .6, .15, .0092, 'steel'); cyl(.35, .57, .127, .0078, 'steel'); box(.355, .368, .112, .162, .03, 'gold', .003); box(.55, .562, .12, .162, .024, 'gold', .003); bore(.6, .15, .006); prof([(-.02, .102), (-.02, .06), (-.04, .045), (-.12, .038), (-.135, .05), (-.125, .063), (-.12, .055), (-.045, .056), (-.03, .068), (-.03, .102)], .009, 'steel', .0015); prof([(-.028, .1), (.03, .1), (.024, .06), (-.02, .056), (-.02, .064), (.016, .068), (.02, .098)], .009, 'steel', .001); prof([(-.112, .14), (-.095, .14), (-.095, .165), (-.115, .172)], .008, 'steel', .001); box(-.02, .06, .125, .146, .0352, 'steel', .001); box(-.05, -.043, .158, .172, .014, 'steel', .001); box(.585, .592, .157, .176, .004, 'brass', .0005); slots(-.075, .09, .108, .118, .034, 10, 'brass'); finish('lever', 1.0)
