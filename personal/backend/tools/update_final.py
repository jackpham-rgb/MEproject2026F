"""Bring web/data/final.json (the 3D robot page) up to date without the retired build-guide chain:

  * spine      -> the current personal/backend/cad/model.py spine (8 mm lift-servo bracket + gusset, 2026-11-30)
  * gripper frame -> frame v5 (outer tab post widened, personal/backend/cad/frame_v5.py)
  * motion sequence -> the firmware order (firmware/concept_a/concept_a.ino, 2026-12-01):
      run : GRIP -> LIFT -> TURN -> FLIP -> LOWER -> RELEASE -> RAISE -> OPEN   (open fully only once lifted clear:
            opening to GRIP_OPEN while flipped at the bottom drives the fingers into the base, CAD check)
      home: H-CLOSE -> H-WRIST -> H-LOWER -> H-TURN -> H-OPEN                  (wrist turns back while up, then down)

    python3.13 personal/backend/tools/update_final.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "cad"))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
import model  # noqa: E402
import frame_v5 as F5  # noqa: E402

FINAL = os.path.join(ROOT, "web", "data", "final.json")
N = 24                                                       # samples per move, as before


def tess(shape):
    v, t = shape.tessellate(0.1, 0.3)
    return [round(c, 2) for vv in v for c in (vv.x, vv.y, vv.z)], [i for x in t for i in x]


def bbox(m):
    a = np.array(m["v"]).reshape(-1, 3)
    return a.min(0).round(1).tolist(), a.max(0).round(1).tolist()


def ease(s):
    return s * s * s * (10 - 15 * s + 6 * s * s)


def main():
    d = json.load(open(FINAL))
    # ---- meshes
    spine = next(p for p in model.build_parts() if p["name"] == "spine")["shape"]
    frame = F5.build()[0]["gripper_frame_v2"][1]
    for m in d["meshes"]:
        if m["owner"] in ("spine", "gripper_frame_v2"):
            old = bbox(m)
            m["v"], m["f"] = tess((spine if m["owner"] == "spine" else frame).val())
            print(f"{m['owner']:18s} bbox {old} -> {bbox(m)}")
    d["names"]["gripper_frame_v2"] = "Gripper frame v5 (outer tab post widened)"
    d["names"]["spine"] = "Spine with the 8 mm lift-servo bracket"

    # ---- sequence: reuse the old samples (same lift curve), re-ordered to the firmware
    old = d["motion"]["sequence"]
    ph = {}
    for q in old:
        ph.setdefault(q["label"], []).append(q)
    home = old[0]
    down = dict(theta=home["theta"], h=home["h"])
    target_psi = ph["TURN"][-1]["psi"]

    def relabel(src, label, **fix):
        return [dict(q, label=label, **fix) for q in src]

    def tween(label, a, key, v0, v1):
        return [dict(a, label=label, **{key: round(v0 + (v1 - v0) * ease((i + 1) / N), 3)}) for i in range(N)]

    seq = [home]
    seq += ph["GRIP"] + ph["LIFT"]
    seq += relabel(ph["TURN"], "TURN", phi=0.0)                                   # turn with the can upright
    seq += relabel(ph["FLIP"], "FLIP", psi=target_psi)                            # flip over the target
    seq += ph["LOWER"] + ph["RELEASE"]
    rel = seq[-1]
    seq += relabel(ph["LIFT"], "RAISE", psi=target_psi, phi=rel["phi"], alpha=rel["alpha"], attached=False)
    end = seq[-1]
    seq += tween("OPEN", end, "alpha", end["alpha"], home["alpha"])
    end = seq[-1]
    seq += tween("H-CLOSE", end, "alpha", end["alpha"], 0.0)
    seq += relabel(ph["H-WRIST"], "H-WRIST", psi=target_psi, theta=end["theta"], h=end["h"])   # wrist back while up
    seq += relabel(ph["LOWER"], "H-LOWER", phi=0.0, attached=False)                            # then down
    seq += relabel(ph["H-TURN"], "H-TURN", **down)
    seq += ph["H-OPEN"]
    d["motion"]["sequence"] = seq
    json.dump(d, open(FINAL, "w"), separators=(",", ":"))
    print(f"wrote {os.path.relpath(FINAL, ROOT)}: {len(seq)} poses, {os.path.getsize(FINAL) // 1024} KB")


if __name__ == "__main__":
    main()
