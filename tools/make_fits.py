"""python make_fits.py <garments_dir> <out_dir>   One picture per outfit: 1024 clothes on the left, 512 shoes on the right, and the same for its normal map."""
import glob, os, re, sys, json
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender"))
import outfits
G, OUT = sys.argv[1:3]
def tex(n, key):
    for m in sorted(glob.glob(f"{glob.escape(G)}/{n}/*.mhmat")):
        r = re.search(rf"^{key}\s+(.+?)\s*$", open(m, encoding="utf8", errors="ignore").read(), re.M)
        if r and os.path.exists(p := f"{G}/{n}/{os.path.basename(r[1])}"): return Image.open(p)
mean = {}
for g, S in (("m", outfits.M), ("f", outfits.F)):
    for k, (ps, sh) in S.items():
        A = Image.new("RGBA", (1536, 1024), (120, 120, 120, 255)); N = Image.new("RGB", (1536, 1024), (128, 128, 255)); has = []
        for n, (x, y, w, h) in [*zip(ps, outfits.rects(len(ps))), (sh, (2048, 0, 512, 512))]:
            d = tex(n, "diffuseTexture"); b = tex(n, "normalmapTexture") or next((Image.open(p) for p in sorted(glob.glob(f"{glob.escape(G)}/{n}/*")) if re.search(r"(norm|nrm|_nm?\.)", os.path.basename(p), re.I) and p.lower().endswith(("png", "jpg", "tif"))), None)
            if d is None: print("no texture", n); continue
            A.paste(d.convert("RGBA").resize((w, h), Image.LANCZOS), (x-1024, y)); has.append(bool(b))
            if b: N.paste(b.convert("RGB").resize((w, h), Image.LANCZOS), (x-1024, y))
        A.save(f"{OUT}/{g}_{k}.webp", quality=84, alpha_quality=80, method=5); N.resize((768, 512), Image.LANCZOS).save(f"{OUT}/{g}_{k}_n.webp", quality=80, method=5); print(g, k, has, flush=True)
