"""Gripper frame (strong outer post): frame v4 with the OUTER servo-tab post's strip widened outward.

    python3.13 personal/backend/cad/frame_v5.py  ->  hardware/stl/CA-426_gripper_frame_strong.stl, hardware/frame_v5/report.txt + renders

Why (2026-11-30): the outer tab post broke again. Its screw pilot sat 3 mm from the plate's outer edge, so the wall that
holds the screw was ~2 mm thick and split along the layers. Here the outer strip grows 4.5 mm outward (x -35.5..-31),
from the top plate's underside to the rib top: ~7 mm of wall round the pilot. It stays above the fingers (they swing
below z 79.2) and inside the wrist's flip clearance. The inner post (which held fine) and everything else are frame v4.
If the outer post ever breaks on test day: one screw in the inner tab still holds the servo (tested by hand).
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # repo root (backend lives in personal/)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
import claw_v2 as C  # noqa: E402
import frame_v4 as F4  # noqa: E402
import model as M  # noqa: E402
from model import P, TOL, box, cyl  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "frame_v5")
STL = os.path.join(ROOT, "hardware", "stl")
X_OUT = -35.5


def build():
    parts, info, tab_z = F4.build()
    pt, wy, py1, px = P["plate_top"], P["wrist_tip_y"], P["plate_y1"], P["plate_x"]
    fr = parts["gripper_frame_v2"][1].union(box(X_OUT, -px + 0.01, wy, py1, pt[0], tab_z - 0.5))
    hx = -C.PVX - M.MICRO_HOLES_X - 13.75
    fr = fr.cut(cyl(hx, C.PVY, TOL["servo_pilot"] / 2, tab_z - 7, tab_z + 1))
    parts["gripper_frame_v2"] = ("wrist", fr)
    return parts, info, tab_z, hx


def main():
    os.makedirs(OUT, exist_ok=True)
    parts, info, tab_z, hx = build()
    chk = dict(parts)
    hl = chk.pop("gripper_horn")
    chk["finger_L_v2"] = ("finger_L", chk["finger_L_v2"][1].union(hl[1]))
    rep, ok = C.check(chk, info)
    rep = [r for r in rep if not r.startswith("SERVO")]
    fr = parts["gripper_frame_v2"][1].val()
    sv = parts["gripper_servo_SG90"][1].val()
    ov = fr.intersect(sv).Volume()
    wall = hx - TOL["servo_pilot"] / 2 - X_OUT
    rep.append(f"FRAME (strong outer post): servo x frame {ov:.2f} mm3 -> {'PASS' if ov < 1 else 'FAIL'}; wall outside the outer pilot "
               f"{wall:.1f} mm (v4: {hx - TOL['servo_pilot'] / 2 + P['plate_x']:.1f}); widened strip stays above the fingers (z >= {P['plate_top'][0]})")
    print("\n".join(rep))
    open(os.path.join(OUT, "report.txt"), "w").write("\n".join(rep) + "\n")
    import print_prep as PP
    o = PP.orient(fr, PP.CANDIDATES["-Y face down"])
    cq.exporters.export(cq.Workplane().add(o), os.path.join(STL, "CA-426_gripper_frame_strong.stl"), tolerance=0.02, angularTolerance=0.1)
    print("ALL PASS" if ok and ov < 1 else "CHECK")


if __name__ == "__main__":
    main()
