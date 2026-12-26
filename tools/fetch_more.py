"""python -I fetch_more.py <cache_dir>  Aircraft, boats, weapons and extra cars from BlenderKit's public API (royalty-free / CC0)."""
import json, os, sys, uuid, urllib.request as u, concurrent.futures as cf
C = sys.argv[1]; H = {"User-Agent": "game-asset-fetch/1.0", "Accept": "application/json"}; S = str(uuid.uuid4())
PICK = dict(cessna="12fc596a-c906-47b5-944a-cec54f2c1d50", airliner="41779b80-f807-416b-9172-447c5728f46c", jetski="e98edc05-4c5e-4280-a218-f3343cbb954a", motorboat="644ad654-b781-45ec-8256-2cee0a533db8", launch="e36a84c3-c94f-418f-be1b-4b966f2ac4c6",
 w_pistol="d1510159-defc-4546-aa3c-274dbc3fb165", w_revolver="9f13cc41-ddd5-42e0-8bc4-c887e69fac37", w_smg="fa16f9c5-1a53-446a-b670-4581f4b5221a", w_rifle="55ab87b5-0c11-4124-85e9-2bccfc5df7db", w_shotgun="f659c309-f64e-4a5e-b88d-e83d5f197b65", w_sniper="fb75725d-645e-499d-989a-435f0c051c76",
 truck="57cf6298-fd69-460b-92e2-fa332f7a0a30", rally="fa6cf92a-0e4c-498a-8830-20549512bcd3", coupe="0d04267e-73c3-465e-a322-058712017cf5", royal="65eb3272-9df2-4b6f-bbcb-ec420e7f5507", spider="210cc9d4-d64f-4768-922a-3bbcd00e566b", cross="09e14f72-bd82-4d18-97dd-aff690dfa243", cone="f90ef72d-25da-4af0-9f9a-e413874ea0f5")
def g(x, t=300): return u.urlopen(u.Request(x, headers=H), timeout=t)
def one(k, i):
    d = f"{C}/{k}"; os.makedirs(d, exist_ok=True)
    try:
        r = json.load(g(f"https://www.blenderkit.com/api/v1/assets/{i}/")); fs = {f["fileType"]: f for f in r["files"]}
        if not os.path.exists(d+"/thumb.jpg") and r.get("thumbnailMiddleUrl"): open(d+"/thumb.jpg", "wb").write(g(r["thumbnailMiddleUrl"]).read())
        f = fs.get("resolution_0_5K") if k == "cone" else None; f = f or fs.get("resolution_1K") or fs.get("resolution_2K") or fs["blend"]; out = d+"/model.blend"
        if not os.path.exists(out):
            j = json.load(g(f["downloadUrl"]+"?scene_uuid="+S)); b = g(j["filePath"]).read(); open(out, "wb").write(b)
        return k, r["name"], f["fileType"], os.path.getsize(out)//2**20, r["license"], (r.get("author") or {}).get("fullName")
    except Exception as e: return k, "ERR", str(e), getattr(e, "read", lambda: b"")()[:200]
with cf.ThreadPoolExecutor(5) as ex:
    for f in [ex.submit(one, k, i) for k, i in PICK.items()]: print(*f.result(), sep=" | ", flush=True)
