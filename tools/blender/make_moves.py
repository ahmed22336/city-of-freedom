"""blender -b -P make_moves.py -- <out.json>   Records motions from the Moveset add-on on our own skeleton, as world-space turns of every bone away from rest (what the game plays)."""
import bpy, sys, os, json, copy, traceback, numpy as np
OUT = sys.argv[sys.argv.index("--")+1]
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
import addon_utils; addon_utils.enable("bl_ext.blender_org.moveset", default_set=False)
import bl_ext.blender_org.moveset as ms; from bl_ext.blender_org.moveset import core
B = ["Hips", "Spine", "Spine1", "Spine2", "Neck", "Head"]+[s+b for s in ("Left", "Right") for b in ("Shoulder", "Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot", "ToeBase")]
body = HumanService.create_human(scale=0.1); TargetService.bake_targets(body); rig = HumanService.add_builtin_rig(body, "mixamo"); bpy.context.view_layer.objects.active = rig; bpy.context.view_layer.update()
sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.gait.create(); lib = ms.library(); ch = ms.get_char(rig)
for s in ("brisk", "weary", "drunk"): v = lib["states"][s]; ch["states"][s] = dict(label=v["label"], walk=copy.deepcopy(v["walk"]), idle=copy.deepcopy(v["idle"]))
for k, v in lib["actions"].items(): (k == v["action"]) and ms.take_lib(ch, v["action"], v["params"])
ms.put_char(rig, core.fill_char(ch)); ch = ms.get_char(rig); g = sc.gait; g.live = True
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); pre = "mixamorig:"; mw = np.array(rig.matrix_world.to_3x3()); mw /= np.cbrt(abs(np.linalg.det(mw))); R0 = {b: np.array(rig.data.bones[pre+b].matrix_local.to_3x3()) for b in B}
hp = lambda b: np.array(rig.matrix_world @ rig.data.bones[pre+b].head_local); LEG = np.linalg.norm(hp("LeftLeg")-hp("LeftUpLeg"))+np.linalg.norm(hp("LeftFoot")-hp("LeftLeg")); ANK = hp("LeftFoot")[2]
def m2q(m):
    from mathutils import Matrix; q = Matrix(m.tolist()).to_quaternion(); return [q.x, q.y, q.z, q.w]
LOOP = {"idle", "walk", "run", "sprint", "walk_back", "strafe_left", "strafe_right", "crouch", "crouch_walk", "guard", "block", "fall_loop", "crawl", "floss"}; res = {}
JOBS = [("normal", "idle", "calm"), ("normal", "walk", "stroll"), ("brisk", "idle", "alert"), ("brisk", "walk", "stride"), ("weary", "idle", "tired"), ("weary", "walk", "trudge"), ("drunk", "idle", "sway"), ("drunk", "walk", "stagger")]+[("normal", k, {"run": "run2", "sprint": "dash", "walk_back": "back", "strafe_left": "sideL", "strafe_right": "sideR", "crouch_walk": "creep", "punch": "jab", "kick": "kick2", "land_soft": "land", "land_hard": "landhard", "turn_left": "turnL", "turn_right": "turnR", "fall_loop": "falling", "jump_start": "hop", "run_jump": "leap"}.get(k, k)) for k in ch["actions"] if "@" not in k and k not in ("jump_rise", "prone_crawl", "dance_sequence")]
for st, m, name in JOBS:
    try:
        g.state = st; g.mode = m; c = ms.get_char(rig); L = core.char_length(c, st, m); n = max(8, round(L*30)); loop = m in LOOP or m.startswith("dance"); W, _ = core.manner(c, st)
        sp = core.speed(W) if m == "walk" else 0
        if m in c["actions"]:
            try: v = core.loco_motion(W, core.loco_a(c, st, m), m); sp = float(np.hypot(v[0], v[2]))
            except Exception: pass
        Q, H = [], []
        for i in range(n):
            t = i/n*L if loop else i/(n-1)*L; f = 1+t*30; sc.frame_set(int(f), subframe=f-int(f)); bpy.context.view_layer.update(); q = []
            for b in B: M = np.array(rig.pose.bones[pre+b].matrix.to_3x3()); D = C @ (mw @ M @ R0[b].T @ mw.T) @ C.T; q += m2q(D)
            h = np.array(rig.matrix_world @ rig.pose.bones[pre+"Hips"].head); Q.append(q); H.append([(h[0])/LEG, (h[2]-ANK)/LEG, -h[1]/LEG])
        H = np.array(H); H0 = H[0].copy(); H[:, 0] -= H0[0]; H[:, 2] -= H0[2]; res[name] = dict(q=Q, h=H.tolist(), loop=loop, spd=round(sp/LEG, 3), src=m)
        print("DONE", name, m, st, n, "loop" if loop else "", "speed", round(sp, 2), "hip y", H[:, 1].min().round(2), H[:, 1].max().round(2), "travel", np.abs(H[:, [0, 2]]).max().round(2), "turn", round(float(np.abs(np.array(Q)[:, 0] - np.array(Q)[0, 0]).max()), 3), flush=True)
    except Exception: traceback.print_exc(); print("FAIL", name, flush=True)
json.dump(dict(bones=B, clips=res), open(OUT, "w"), default=float)
