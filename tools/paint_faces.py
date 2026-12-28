"""python paint_faces.py <humans_dir> <faces_dir> <out_dir> [preview.jpg]   Adds stubble, a soft hairline, lips, blush and livelier eyes to the skin of every character GLB."""
import sys, os, io, json, struct, glob, numpy as np
from PIL import Image, ImageFilter
H, F, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
#        stubble, beard colour, hair at the scalp, iris (hue shift colour), lips
C = dict(m_karim=(.62,(38,28,24),(30,22,19),None,.25), m_tarek=(.42,(34,27,24),(24,20,18),(96,122,92),.2), m_hassan=(.95,(30,25,23),(28,24,22),None,.15), m_basha=(.45,(70,62,58),(44,40,38),(84,108,132),.15), m_haj=(.95,(196,190,182),(170,165,158),None,.1),
 m_nubi=(.6,(16,12,11),(18,14,13),None,.15), m_sayed=(.85,(26,22,20),(22,18,17),None,.2), m_shady=(.8,(28,23,21),(26,22,20),(110,120,120),.15), m_police=(.3,(34,28,25),(26,22,20),(90,112,134),.2),
 f_nour=(0,None,(34,24,20),(104,120,76),.6), f_mona=(0,None,(30,22,19),None,.75), f_heba=(0,None,(20,15,13),None,.55), f_tant=(0,None,(62,54,50),None,.5), f_dina=(0,None,(46,32,24),(92,122,136),.6))
rng = np.random.default_rng(4); up = lambda m, n: np.asarray(m.resize((n, n), Image.BICUBIC), float)/255
def paint(a, id):
    b, bc, hc, iris, lip = C[id]; S = a.shape[0]; n = S//2; sk = a[:n, :n, :3].astype(float); m = Image.open(f"{F}/{id}_mask.png").convert("RGB").filter(ImageFilter.GaussianBlur(2.2)); M = up(m, n); lum = sk.mean(-1, keepdims=True)/255
    g = rng.random((n, n)); fine = np.asarray(Image.fromarray((g*255).astype("uint8")).filter(ImageFilter.GaussianBlur(.6)), float)/255; fine = np.clip((fine-.5)*3.2+.5, 0, 1)[..., None]; big = np.asarray(Image.fromarray((rng.random((n//24, n//24))*255).astype("uint8")).resize((n, n), Image.BICUBIC), float)[..., None]/255
    if b: k = np.clip(M[..., :1]*b*(.38+.62*fine)*(.75+.5*big), 0, .92); sk = sk*(1-k)+np.array(bc)*k*(.8+.4*fine)
    k = np.clip(M[..., 1:2]*(.8+.2*fine), 0, .92); sk = sk*(1-k)+np.array(hc)*k
    L = M[..., 2:3]*lip; tone = sk*np.array([1.06, .7, .72]) if id[0] == "f" else sk*np.array([1.03, .82, .82]); sk = sk*(1-L)+tone*L
    bw = np.asarray(Image.open(f"{F}/{id}_brow.png").convert("L").filter(ImageFilter.GaussianBlur(.7)).resize((n, n), Image.BICUBIC), float)[..., None]/255; bw = np.clip(bw*(1.25 if id[0] == "f" else 1.45), 0, .9); bcol = np.array(bc or hc, float)*.8; sk = sk*(1-bw)+bcol*bw
    a[:n, :n, :3] = np.clip(sk, 0, 255)
    y0, w = S*3//4, S//8; e = a[y0:y0+w, :w, :3].astype(float); s = e.max(-1)-e.min(-1); lu = e.mean(-1); white = np.clip((lu-120)/60, 0, 1)[..., None]*np.clip(1-s/90, 0, 1)[..., None]; e = e*(1-white)+np.clip(e*1.14+6, 0, 244)*white; ir = np.clip((s-28)/40, 0, 1)[..., None]*(1-white)
    if iris: e = e*(1-ir)+np.clip(lu[..., None]/105*np.array(iris), 0, 255)*ir
    else: e = e*(1-ir)+np.clip(e*1.35, 0, 255)*ir
    a[y0:y0+w, :w, :3] = np.clip(e, 0, 255); return a
prev = []
for p in sorted(glob.glob(f"{H}/*.glb")):
    id = os.path.basename(p)[:-4]
    if id not in C or not os.path.exists(f"{F}/{id}_mask.png"): print("skip", id); continue
    d = open(p, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20+n]); B = d[28+n:]; V = j["bufferViews"]; ti = j["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]; t = j["textures"][ti]; im = t.get("source", t.get("extensions", {}).get("EXT_texture_webp", {}).get("source")); bv = j["images"][im]["bufferView"]
    I = Image.open(io.BytesIO(B[V[bv].get("byteOffset", 0):][:V[bv]["byteLength"]])).convert("RGBA"); a = paint(np.array(I), id); q = io.BytesIO(); Image.fromarray(a).save(q, "WEBP", quality=88, alpha_quality=85, method=5); new = bytearray(); 
    for i, v in enumerate(V):
        while len(new) % 4: new.append(0)
        x = q.getvalue() if i == bv else B[v.get("byteOffset", 0):][:v["byteLength"]]; v["byteOffset"] = len(new); v["byteLength"] = len(x); new += x
    while len(new) % 4: new.append(0)
    j["buffers"][0]["byteLength"] = len(new); s = json.dumps(j, separators=(",", ":")).encode(); s += b" "*(-len(s) % 4)
    open(f"{OUT}/{id}.glb", "wb").write(struct.pack("<III", 0x46546C67, 2, 28+len(s)+len(new))+struct.pack("<II", len(s), 0x4E4F534A)+s+struct.pack("<II", len(new), 0x004E4942)+bytes(new)); prev.append(Image.fromarray(a[:a.shape[0]//2, :a.shape[1]//2, :3]).resize((400, 400))); print(id, len(q.getvalue())//1024, "KB", flush=True)
if len(sys.argv) > 4 and prev:
    W = Image.new("RGB", (400*min(4, len(prev)), 400*((len(prev)+3)//4)))
    for i, q in enumerate(prev): W.paste(q, (i % 4*400, i//4*400))
    W.save(sys.argv[4], quality=85)
