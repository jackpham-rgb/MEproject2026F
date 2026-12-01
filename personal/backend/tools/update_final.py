"""Bring web/data/final.json (the 3D robot page) up to date without the retired build-guide chain:

  * spine      -> the current personal/backend/cad/model.py spine (8 mm lift-servo bracket + gusset, 2026-11-30)
  * gripper frame -> frame v5 (outer tab post widened, personal/backend/cad/frame_v5.py)
  * lift crank -> the horn's 17.4 mm hole (as built: 10 mm lift)
  * motion sequence -> model.sequence(), the firmware order (firmware/concept_a/concept_a.ino, 2026-12-01):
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
import as_built as AB  # noqa: E402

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
    ab = {p["name"]: p["shape"] for p in AB.build_parts()}
    new = {"spine": ab["spine"], "gripper_frame_v2": ab["gripper_frame"], "lift_crank": ab["lift_crank"], "lift_link": ab["lift_link"]}
    for m in d["meshes"]:
        if m["owner"] in new:
            old = bbox(m)
            m["v"], m["f"] = tess(new[m["owner"]].val())
            print(f"{m['owner']:18s} bbox {old} -> {bbox(m)}")
    d["names"]["gripper_frame_v2"] = "Gripper frame v5 (outer tab post widened)"
    d["names"]["spine"] = "Spine with the 8 mm lift-servo bracket"

    # ---- sequence: straight from the as-built model (model.sequence = the firmware order; 10 mm lift, 17.4 mm crank)
    seq = []
    for label, cmd, attached in model.sequence(step_samples=N):
        q = model.joints_from_commands(**cmd)
        seq.append(dict(label=label, attached=attached, psi=round(q["psi"], 3), theta=round(q["theta"], 3), h=round(q["h"], 3),
                        phi=round(q["phi"], 3), alpha=round(q["alpha"], 3), turn=cmd["turn"], lift=cmd["lift"], wrist=cmd["wrist"], grip=cmd["grip"]))
    d["motion"]["params"]["lift_theta0"] = model.P["lift_theta0"]
    d["motion"]["sequence"] = seq
    json.dump(d, open(FINAL, "w"), separators=(",", ":"))
    print(f"wrote {os.path.relpath(FINAL, ROOT)}: {len(seq)} poses, {os.path.getsize(FINAL) // 1024} KB")


if __name__ == "__main__":
    main()
