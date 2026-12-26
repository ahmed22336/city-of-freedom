"""blender -b --disable-autoexec -P import_buildings.py -- <blenderkit_dir> <out_dir> name=scale[:turns] ...
Every building becomes one centred mesh per material with plain materials (base colour picture, normal picture, or a flat colour).
Glass is named 'glass' and gets its own shader in the game. tools/pack_buildings.mjs then makes the light versions."""
import bpy, sys, os, math, json, numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--")+1:]; SRC, OUT = A[0], A[1]; os.makedirs(OUT, exist_ok=True)
def up(sock, kind, depth=0, seen=None):
    seen = seen if seen is not None else set()
    for l in sock.links:
        n = l.from_node
        if n in seen: continue
        seen.add(n)
        if n.type == 'TEX_IMAGE' and n.image and kind == 'img': return n
        if n.type == 'VALTORGB' and kind == 'ramp': return n
        ins = [n.inputs[k] for k in ('Color', 'A', 'B', 'Color1', 'Color2', 'Height', 'Normal', 'Fac') if k in n.inputs] + list(n.inputs)
        if n.type == 'GROUP':
            for o in n.node_tree.nodes:
                if o.type == 'GROUP_OUTPUT' and l.from_socket.name in o.inputs:
                    r = up(o.inputs[l.from_socket.name], kind, depth+1, seen)
                    if r: return r
        for s in ins:
            r = up(s, kind, depth+1, seen)
            if r: return r
def tiles(n):
    c = n.inputs['Vector']
    if c.is_linked and c.links[0].from_node.type == 'MAPPING': return tuple(c.links[0].from_node.inputs['Scale'].default_value[:2])
    return (1, 1)
def src_kind(n):
    s = n.inputs['Vector']
    while s.is_linked:
        l = s.links[0]
        if l.from_node.type == 'TEX_COORD': return l.from_socket.name
        if l.from_node.type == 'UVMAP': return 'UV'
        if not len(l.from_node.inputs): return 'UV'
        s = l.from_node.inputs[0]
    return 'UV'
FIX = {('B_hotel', '_White'): (.82, .81, .78), ('B_hotel', '_Black'): (.05, .05, .055), ('B_hotel', '_Metal'): (.2, .2, .21), ('B_medapt', 'Immeuble 1 étage'): (.72, .52, .3), ('B_medapt', 'Plaster'): (.76, .6, .4), ('B_medapt', 'Fenêtre'): 'glass', ('B_medapt', 'Bois clair'): (.34, .2, .1), ('B_medapt', 'Bois foncé'): (.2, .11, .06), ('B_medapt', 'Métal rouillé'): (.2, .13, .1), ('B_medapt', 'Tuiles'): (.46, .17, .08), ('B_medapt', 'auvent'): (.62, .2, .12), ('B_ware', 'Metal Blue'): (.07, .17, .38), ('B_ware', 'roof'): (.3, .32, .34), ('B_ware', 'doors'): (.42, .43, .44), ('B_ware', 'doors.001'): (.42, .43, .44)}
def simple(m, tag):
    info = {}; p = None
    if m.node_tree:
        P = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']; G = [n for n in m.node_tree.nodes if n.type in ('BSDF_GLASS',)]; p = P[0] if P else None
        if G and not P: info['glass'] = 1
    col, rough, met, img, nor, em = (.6, .6, .6), .7, 0, None, None, 0
    if p:
        b = p.inputs['Base Color']; col = tuple(b.default_value[:3]); rough = p.inputs['Roughness'].default_value; met = p.inputs['Metallic'].default_value
        if p.inputs['Transmission Weight'].default_value > .3 or p.inputs['Alpha'].default_value < .6: info['glass'] = 1
        if p.inputs['Emission Strength'].default_value > .5 and max(p.inputs['Emission Color'].default_value[:3]) > .2: em = 1
        if b.is_linked:
            img = up(b, 'img')
            if not img:
                r = up(b, 'ramp')
                if r: c = [e.color[:3] for e in r.color_ramp.elements]; col = tuple(sum(q[k] for q in c)/len(c) for k in range(3))
        if p.inputs['Normal'].is_linked: nor = up(p.inputs['Normal'], 'img')
    if 'glass' in m.name.lower() and 'frame' not in m.name.lower() and not img: info['glass'] = 1
    fx = FIX.get((tag, m.name))
    if fx == 'glass': info['glass'] = 1
    elif fx: col, img, met = fx, None, 0
    if m.name.startswith('Pallasson'): img = None; col = (.2, .16, .1)
    q = bpy.data.materials.new(('glass_' if info.get('glass') else 'lit_' if em else 'w_') + m.name.replace(' ', '_')[:20]); q.use_nodes = True; T = q.node_tree; bs = [n for n in T.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Roughness'].default_value = min(1, max(.05, rough)); bs.inputs['Metallic'].default_value = met; q.use_backface_culling = False
    kind = 'UV'; t = (1, 1)
    if img and not info.get('glass'):
        n = T.nodes.new('ShaderNodeTexImage'); n.image = img.image; T.links.new(n.outputs[0], bs.inputs['Base Color']); kind = src_kind(img); t = tiles(img)
        if nor and nor.image != img.image:
            nn = T.nodes.new('ShaderNodeTexImage'); nn.image = nor.image; nm = T.nodes.new('ShaderNodeNormalMap'); T.links.new(nn.outputs[0], nm.inputs['Color']); T.links.new(nm.outputs[0], bs.inputs['Normal'])
    return q, kind, t, (img.image.name if img else None, tuple(round(c, 2) for c in col), info.get('glass', 0))
for a in A[2:]:
    name, s = a.split('='); s, _, turn = s.partition(':'); s = float(s); turn = int(turn or 0)
    bpy.ops.wm.open_mainfile(filepath=f"{SRC}/{name}/model.blend", load_ui=False); dg = bpy.context.evaluated_depsgraph_get()
    items = []
    for i in dg.object_instances:
        o = i.object
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render: continue
        try: me = bpy.data.meshes.new_from_object(o, depsgraph=dg)
        except Exception: continue
        if not me or not len(me.polygons): continue
        me.transform(i.matrix_world)
        if 'Tuiles' in o.name:   # thousands of roof tiles become one slab
            import bmesh; bm = bmesh.new(); vs = [bm.verts.new(v.co) for v in list(me.vertices)[::40]]; r = bmesh.ops.convex_hull(bm, input=vs); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); mt = me.materials[0]; me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); me.materials.append(mt)
        items.append((o.name, me))
    mats = {}; objs = []
    lo = Vector((1e9,)*3); hi = Vector((-1e9,)*3)
    for n, me in items:
        c = np.empty(len(me.vertices)*3, 'f'); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); mn, mx = c.min(0), c.max(0)
        if mx[2] - mn[2] < .3 and (mx[0]-mn[0]) * (mx[1]-mn[1]) > 900 and mx[2] < .5: me.user_clear(); continue   # ground plate
        for k in range(3): lo[k] = min(lo[k], mn[k]); hi[k] = max(hi[k], mx[k])
        for j in range(max(1, len(me.materials))):
            m = me.materials[j] if len(me.materials) else None
            key = m.name if m else '-'
            if key not in mats: mats[key] = simple(m, name) if m else (bpy.data.materials.new('w_plain'), 'UV', (1, 1), (None, 0, 0))
        uv = me.uv_layers.active or None; kinds = [mats[m.name if m else '-'] for m in (me.materials or [None])]
        if not uv or any(k[1] not in ('UV',) or k[2] != (1, 1) for k in kinds):
            had = uv is not None; uv = uv or me.uv_layers.new(name='UVMap'); L = np.empty(len(me.loops)*2, 'f'); uv.data.foreach_get('uv', L); L = L.reshape(-1, 2)
            for pl in me.polygons:
                k = kinds[min(pl.material_index, len(kinds)-1)]; nr = pl.normal
                for li in pl.loop_indices:
                    if not had or k[1] != 'UV':
                        p = c[me.loops[li].vertex_index]; L[li] = ((p[0] if abs(nr.y) > abs(nr.x) or abs(nr.z) > .7 else p[1]) * .35, (p[1] if abs(nr.z) > .7 else p[2]) * .35)
                    else: L[li] *= k[2]
            uv.data.foreach_set('uv', L.ravel())
        for l in list(me.uv_layers):
            if l.name != uv.name: me.uv_layers.remove(l)
        me.uv_layers[0].name = 'UVMap'
        ms = [mats[m.name if m else '-'][0] for m in (list(me.materials) or [None])]; I = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', I); me.materials.clear()
        for m in ms: me.materials.append(m)
        me.polygons.foreach_set('material_index', np.minimum(I, len(ms)-1)); me.update()
        ob = bpy.data.objects.new('p', me); objs.append(ob)
    for o in list(bpy.data.objects):
        if o not in objs: bpy.data.objects.remove(o)
    col = bpy.data.collections.new('x'); bpy.context.scene.collection.children.link(col)
    for o in objs: col.objects.link(o)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name
    M = Matrix.Rotation(turn*math.pi/2, 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, max(lo.z, -.3)))); o.data.transform(M)
    for i in bpy.data.images:
        if i.size[0] > 512: i.scale(512, max(1, int(i.size[1] * 512 / i.size[0]))); i.pack()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format='GLB', use_selection=True, export_image_format='WEBP', export_image_quality=78, export_animations=False)
    d = o.dimensions; print("BLD", name, [round(v*s, 1) for v in (hi-lo)], 'turn', turn, {k: v[3] for k, v in mats.items()}, os.path.getsize(f"{OUT}/{name}.glb")//1024, 'KB', flush=True)
