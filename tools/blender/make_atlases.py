import os, sys, re, glob, json
from PIL import Image, ImageEnhance, ImageDraw
import numpy as np
from cast import CAST, SLOTS, SIZE
D = os.path.expandvars(r"%APPDATA%\Blender Foundation\Blender\5.3\extensions\.user\user_default\mpfb\data")
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def tex(kind, name):
    d = f"{D}/{kind}/{name}"
    for mh in sorted(glob.glob(d+"/*.mhmat")):
        m = re.search(r"^diffuseTexture\s+(.+)$", open(mh, encoding="utf8", errors="ignore").read(), re.M)
        if m:
            p = os.path.join(d, m.group(1).strip())
            if os.path.exists(p): return Image.open(p).convert("RGBA")
    raise SystemExit("no texture for "+d)
def nrm(kind, name):
    fs = glob.glob(f"{D}/{kind}/{name}/*normal*.png"); return Image.open(fs[0]).convert("RGB") if fs else None
def fit(im, wh): return im.resize(wh, Image.LANCZOS)
def tint(im, t, desat=.55):
    a = np.asarray(im).astype(float); rgb, al = a[..., :3], a[..., 3:]
    lum = rgb.mean(-1, keepdims=True); rgb = lum*desat + rgb*(1-desat)
    rgb = np.clip(rgb*np.array(t), 0, 255)
    return Image.fromarray(np.concatenate([rgb, al], -1).astype("uint8"), "RGBA")
DARK = {1:"young_african_male", 0:"young_african_female"}
for c in CAST:
    A = Image.new("RGBA", (SIZE, SIZE), (90, 70, 60, 255))
    def put(slot, im, opaque=True):
        x, y, w, h = SLOTS[slot]; im = fit(im, (w, h))
        if opaque: im.putalpha(255)
        A.paste(im, (x, y))
    sk = tex("skins", c["skin"])
    if c["tan"]:
        dk = tex("skins", DARK[c["g"]]).resize(sk.size); sk = Image.blend(sk, dk, c["tan"])
        # keep the warm olive tone of the blend
        sk = tint(sk, (1.0, .97, .88), 0.0)
    put("skin", sk)
    cl = tex("clothes", c["cloth"]); put("cloth", tint(cl, c["tint"]) if c["tint"] else cl)
    put("shoes", tex("clothes", c["shoes"]))
    put("eyes", Image.open(f"{D}/eyes/materials/brown_eye.png").convert("RGBA"))
    br = tint(tex("eyebrows", c["brow"]), (.35,.3,.28), .5); put("brow", br, False)
    put("hair", tint(tex("hair", c["hair"]), c["hcol"], .4), False)
    if c.get("hat"): put("hat", tex("clothes", c["hat"]))
    ImageDraw.Draw(A).rectangle([512,1024,767,1279], fill=(22,27,40,255))
    ImageDraw.Draw(A).rectangle([512,1262,767,1279], fill=(196,160,72,255))
    A.save(f"{OUT}/{c['id']}.png")
    N = Image.new("RGB", (SIZE, SIZE), (128, 128, 255))
    for slot, nm in (("cloth", c["cloth"]), ("shoes", c["shoes"]), ("hat", c.get("hat"))):
        n = nrm("clothes", nm) if nm else None
        if n: x, y, w, h = SLOTS[slot]; N.paste(n.resize((w, h), Image.LANCZOS), (x, y))
    # fine skin pores from the albedo's high frequencies
    from PIL import ImageFilter
    x, y, w, h = SLOTS["skin"]; g = np.asarray(sk.convert("L").resize((w, h), Image.LANCZOS)).astype(float)
    g = g - np.asarray(Image.fromarray(g.astype("uint8")).filter(ImageFilter.GaussianBlur(6))).astype(float)
    dx, dy = np.roll(g, -1, 1)-np.roll(g, 1, 1), np.roll(g, -1, 0)-np.roll(g, 1, 0); k = .02
    v = np.stack([-dx*k, dy*k, np.ones_like(g)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True)
    N.paste(Image.fromarray(((v*.5+.5)*255).astype("uint8")), (x, y)); N.resize((1024, 1024), Image.LANCZOS).save(f"{OUT}/{c['id']}_n.png")
    print(c["id"], flush=True)
