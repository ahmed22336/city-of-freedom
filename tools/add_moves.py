"""python add_moves.py <moves.json> <anim_dir>   Adds the recorded motions to the game's animation file (running it again replaces them)."""
import json, sys, numpy as np
m = json.load(open(sys.argv[1])); D = sys.argv[2]; j = json.load(open(D+"/anims.json")); st = j["stride"]; a = np.fromfile(D+"/anims.bin", "<i2").reshape(-1, st); assert m["bones"] == j["bones"]
out, off, clips = [], 0, {}
for k, c in sorted(j["clips"].items(), key=lambda x: x[1]["o"]):
    if k in m["clips"]: continue
    out.append(a[c["o"]:c["o"]+c["n"]]); clips[k] = {**c, "o": off}; off += c["n"]
for k, c in m["clips"].items():
    step = 2 if len(c["q"]) > 100 else 1; q = np.array(c["q"], float).reshape(len(c["q"]), -1, 4)[::step]; h = np.array(c["h"])[::step]
    for i in range(1, len(q)): s = (q[i]*q[i-1]).sum(-1) < 0; q[i][s] *= -1
    out.append(np.concatenate([(q*32767).round().reshape(len(q), -1), (h*4096).round()], 1).clip(-32767, 32767).astype("<i2")); clips[k] = dict(o=off, n=len(q), loop=bool(c["loop"]), fps=30/step, spd=c["spd"]); off += len(q)
# feet must stand at the same height as in the older clips
np.concatenate(out).tofile(D+"/anims.bin"); j["clips"] = {k: clips[k] for k in sorted(clips, key=lambda k: clips[k]["o"])}; json.dump(j, open(D+"/anims.json", "w")); print(len(clips), "clips", off, "frames", off*st*2//1024, "KB")
print("hip height", {k: round(float(np.concatenate(out)[clips[k]["o"]][-2])/4096, 3) for k in ("idle", "idle2", "walk", "calm", "stroll", "sprint", "dash")})
