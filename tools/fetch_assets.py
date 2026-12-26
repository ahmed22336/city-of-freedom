"""python fetch_assets.py <cache_dir>  Downloads CC0 Poly Haven assets, CMU mocap, and the Khronos concept car."""
import json, os, sys, urllib.request as u, concurrent.futures as cf
C = sys.argv[1]; H = {"User-Agent": "game-asset-fetch/1.0"}
def get(url): return u.urlopen(u.Request(url, headers=H), timeout=60).read()
def save(url, p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True); d = get(url); open(p, "wb").write(d)
MODELS = """Sofa_01 sofa_02 sofa_03 modern_coffee_table_01 modern_arm_chair_01 television_02 GothicBed_01 modern_wooden_cabinet potted_plant_01 potted_plant_02 potted_plant_04 steel_frame_shelves_01 CashRegister_01 bar_chair_round_01 coffee_table_round_01 metal_office_desk street_lamp_01 street_lamp_02 concrete_road_barrier painted_wooden_bench wooden_crate_01 old_military_crate metal_trash_can Barrel_01 utility_box_01 planter_box_01 exterior_aircon_unit rollershutter_door plastic_monobloc_chair_01 outdoor_table_chair_set_01 metal_tool_chest tool_cart old_tyre modern_ceiling_lamp_01 ornate_mirror_01 hanging_picture_frame_01 dining_table dining_chair_02 electric_stove wooden_bookshelf_worn cardboard_box_01 trashbag security_camera_01 football CoffeeCart_01 island_tree_01 island_tree_02 tree_small_02 jacaranda_tree shrub_01 covered_car mid_century_lounge_chair""".split()
TEX = dict(asphalt="asphalt_02", pavers="concrete_pavers", sand="coast_sand_01", grass="leafy_grass", plaster="plastered_wall_04", rooftile="clay_roof_tiles_02", marble="marble_01", wood="wood_floor", concrete="concrete_floor_02", oldplaster="damaged_plaster", brick="brick_wall_006", paving="patterned_paving", granite="granite_tile", carpet="dirty_carpet", gravel="gravel_concrete")
HDR = dict(day="kloofendal_48d_partly_cloudy_puresky", sunset="belfast_sunset_puresky", night="qwantani_night_puresky", overcast="kloofendal_overcast_puresky")
MOCAP = dict(walk=(2,"02_01"), run=(2,"02_03"), jog=(9,"09_01"), jump=(16,"16_01"), box=(14,"14_01"))
jobs = []
def model(m):
    f = json.loads(get("https://api.polyhaven.com/files/"+m))["gltf"]["1k"]["gltf"]
    save(f["url"], f"{C}/models/{m}/{m}.gltf")
    for k, v in f.get("include", {}).items(): save(v["url"], f"{C}/models/{m}/{k}")
def tex(k, m):
    f = json.loads(get("https://api.polyhaven.com/files/"+m))
    for want, sfx in (("Diffuse",""),("nor_gl","_n"),("Rough","_r"),("AO","_ao")):
        if want in f: save(f[want]["1k"]["jpg"]["url"], f"{C}/textures/{k}{sfx}.jpg")
def hdr(k, m): save(json.loads(get("https://api.polyhaven.com/files/"+m))["hdri"]["2k"]["hdr"]["url"], f"{C}/hdr/{k}.hdr")
def run(fn, *a):
    try: fn(*a); return None
    except Exception as e: return f"{fn.__name__} {a}: {e}"
with cf.ThreadPoolExecutor(12) as ex:
    fs = [ex.submit(run, model, m) for m in MODELS]+[ex.submit(run, tex, k, v) for k, v in TEX.items()]+[ex.submit(run, hdr, k, v) for k, v in HDR.items()]
    fs += [ex.submit(run, save, f"https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/{s:03d}/{n}.bvh", f"{C}/mocap/{k}.bvh") for k, (s, n) in MOCAP.items()]
    fs += [ex.submit(run, save, "https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/cmu-mocap-index-text.txt", f"{C}/mocap/index.txt"),
           ex.submit(run, save, "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb", f"{C}/car/CarConcept.glb"),
           ex.submit(run, save, "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/README.md", f"{C}/car/README.md"),
           ex.submit(run, save, "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/Xbot.glb", f"{C}/mocap/Xbot.glb")]
    for f in fs:
        if f.result(): print(f.result())
