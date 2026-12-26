"""python pack_textures.py <cache> <bake_dir> <assets>  jpg/webp packing. *_m = R emission(window light) G roughness B ao"""
import sys, os, glob, shutil
from PIL import Image
C, B, A = sys.argv[1:4]; T = A+"/tex"; os.makedirs(T, exist_ok=True); os.makedirs(A+"/sky", exist_ok=True)
for f in glob.glob(B+"/*_r.png"):
    n = os.path.basename(f)[:-6]; Image.open(f"{B}/{n}.png").convert("RGB").save(f"{T}/{n}.webp", quality=88)
    Image.open(f"{B}/{n}_n.png").convert("RGB").save(f"{T}/{n}_n.webp", quality=88)
    r = Image.open(f).convert("L"); e = f"{B}/{n}_e.png"; e = Image.open(e).convert("L") if os.path.exists(e) else Image.new("L", r.size, 0)
    Image.merge("RGB", (e, r, Image.new("L", r.size, 255))).save(f"{T}/{n}_m.webp", quality=90)
for f in glob.glob(C+"/textures/*.jpg"):
    n = os.path.basename(f)[:-4]
    if n.endswith(("_n","_r","_ao")): continue
    Image.open(f).convert("RGB").save(f"{T}/ph_{n}.webp", quality=86); Image.open(f"{C}/textures/{n}_n.jpg").convert("RGB").save(f"{T}/ph_{n}_n.webp", quality=88)
    r = Image.open(f"{C}/textures/{n}_r.jpg").convert("L"); ao = f"{C}/textures/{n}_ao.jpg"; ao = Image.open(ao).convert("L") if os.path.exists(ao) else Image.new("L", r.size, 255)
    Image.merge("RGB", (Image.new("L", r.size, 0), r, ao)).save(f"{T}/ph_{n}_m.webp", quality=88)
for f in glob.glob(C+"/hdr/*.hdr"): shutil.copy(f, A+"/sky/")
