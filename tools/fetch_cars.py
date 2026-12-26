"""python fetch_cars.py <cache_dir>  Free (royalty-free / CC0) car models from BlenderKit's public API."""
import json, os, sys, uuid, urllib.request as u, concurrent.futures as cf
C = sys.argv[1]; H = {"User-Agent": "game-asset-fetch/1.0", "Accept": "application/json"}; S = str(uuid.uuid4())
PICK = dict(taxi="df0873dc-915c-4558-b222-11ee02f3ae3a", police="f5338e9f-faf7-479d-a711-49b5bb31eaa0", lada="31a6831e-adff-45d0-bd42-94231a549694",
 exec="0d04267e-73c3-465e-a322-058712017cf5", gt="f7562834-53f2-425d-9683-1995b7abd3b5", muscle="45bea0b6-dfb0-49ea-ad7d-04bd6f612755",
 suv="84e85e41-a719-4830-93fc-00e5e8d0262d", kombi="abe67fb4-e867-4a4d-a38d-3cf81fa17175", van="af57776f-2ede-492e-9d85-ca6764bf9bca",
 pickup="be0ac0f2-d2e0-41e5-a107-b78a0b9cc221", hatch="1191ea28-f659-4766-aa80-0b454d8dc382", concept="a6fdd330-62bb-41c1-a768-e904810af853")
def g(x): return u.urlopen(u.Request(x, headers=H), timeout=60)
META = json.load(open(sys.argv[2]))
def one(k, i):
    r = META[i]; d = f"{C}/{k}"; os.makedirs(d, exist_ok=True); fs = {f["fileType"]: f for f in r["files"]}
    try:
        if not os.path.exists(d+"/thumb.jpg"): open(d+"/thumb.jpg", "wb").write(g(r["thumbnailMiddleUrl"]).read())
        f = fs.get("resolution_1K") or fs.get("resolution_2K") or fs["blend"]; out = d+"/model.blend"
        if not os.path.exists(out):
            j = json.load(g(f["downloadUrl"]+"?scene_uuid="+S)); open(out, "wb").write(g(j["filePath"]).read())
        return k, r["name"], f["fileType"], os.path.getsize(out)//2**20, r["license"], (r.get("author") or {}).get("fullName")
    except Exception as e: return k, "ERR", str(e), getattr(e, "read", lambda: b"")()[:200]
with cf.ThreadPoolExecutor(6) as ex:
    for f in [ex.submit(one, k, i) for k, i in PICK.items()]: print(*f.result(), sep=" | ", flush=True)
