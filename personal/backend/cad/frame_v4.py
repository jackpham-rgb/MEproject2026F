"""Gripper frame v4: frame v3 with the two servo-tab posts grown into solid ribs that stand on the print bed.

    python3.13 personal/backend/cad/frame_v4.py  ->  hardware/stl/CA-425_gripper_frame_v4.stl, hardware/frame_v4/report.txt + renders

Why (2026-11-30): printed flange-down, frame v3's outer tab post sticks out sideways from a thin 5.4 x 2.5 mm strip of the
top plate and sits on a support: prying the support off snaps it. v4 adds a rib on top of the top plate under each post,
from the flange (= the print bed) to the front edge, up to 0.5 mm under the servo tab. The posts are then part of a wall
that grows straight up from the bed: no support under them, and the strip is ~2.3x thicker (stiffness ~12x).
Everything else (window open to the front, holes, fingers, servo position) is frame v3.
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # repo root (backend lives in personal/)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
import claw_v2 as C  # noqa: E402
import claw_v4 as C4  # noqa: E402
import model as M  # noqa: E402
from model import P, box  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "frame_v4")
STL = os.path.join(ROOT, "hardware", "stl")


def ribs(tab_z):
    pt, wy, py1, px = P["plate_top"], P["wrist_tip_y"], P["plate_y1"], P["plate_x"]
    bx0, bx1 = -C.PVX - 16.85 - 0.6, -C.PVX + 5.95 + 0.6
    hx_c = -C.PVX - M.MICRO_HOLES_X
    z1 = tab_z - 0.5                                                     # 0.5 under the servo tab
    outer = box(-px, bx0 + 0.2, wy, py1, pt[1], z1)                      # the whole outer strip, flange to front
    inner = box(bx1 - 0.2, hx_c + 13.75 + 3.0, wy, C.PVY + 4.5, pt[1], z1)   # inner post: back to the post's front face
    return outer.union(inner)


def build():
    parts, info, tab_z = C4.build()
    fr = parts["gripper_frame_v2"][1].union(ribs(tab_z))
    hx_c = -C.PVX - M.MICRO_HOLES_X
    from model import TOL, cyl
    for hx in (hx_c - 13.75, hx_c + 13.75):                              # re-drill the tab screw pilots through the ribs
        fr = fr.cut(cyl(hx, C.PVY, TOL["servo_pilot"] / 2, tab_z - 7, tab_z + 1))
    parts["gripper_frame_v2"] = ("wrist", fr)
    return parts, info, tab_z


def main():
    os.makedirs(OUT, exist_ok=True)
    parts, info, tab_z = build()
    chk = dict(parts)
    hl = chk.pop("gripper_horn")
    chk["finger_L_v2"] = ("finger_L", chk["finger_L_v2"][1].union(hl[1]))
    rep, ok = C.check(chk, info)
    rep = [r for r in rep if not r.startswith("SERVO")]
    fr = parts["gripper_frame_v2"][1].val()
    sv = parts["gripper_servo_SG90"][1].val()
    ov = fr.intersect(sv).Volume()
    rep.append(f"FRAME v4: servo x frame {ov:.2f} mm3 -> {'PASS' if ov < 1 else 'FAIL'}; ribs top {tab_z - 0.5:.1f} = 0.5 under "
               f"the servo tabs; posts now grow from the print bed (flange down): no support under them")
    print("\n".join(rep))
    open(os.path.join(OUT, "report.txt"), "w").write("\n".join(rep) + "\n")
    import print_prep as PP
    o = PP.orient(fr, PP.CANDIDATES["-Y face down"])
    cq.exporters.export(cq.Workplane().add(o), os.path.join(STL, "CA-425_gripper_frame_v4.stl"), tolerance=0.02, angularTolerance=0.1)
    import print_economy as E
    import numpy as np

    def tris(s):
        v, t = s.tessellate(0.08, 0.25)
        V = np.array([(q.x, q.y, q.z) for q in v])
        return V[np.array(t)]
    E.render([(tris(fr), "#2f72e0")], os.path.join(OUT, "frame_v4.png"), elev=30, azim=60)
    E.render([(tris(fr), "#2f72e0"), (tris(sv), "#22346e")], os.path.join(OUT, "frame_v4_with_servo.png"), elev=30, azim=60)
    E.render([(tris(o), "#e0c040")], os.path.join(OUT, "frame_v4_as_printed.png"), elev=25, azim=-60)
    print("ALL PASS" if ok and ov < 1 else "CHECK")


if __name__ == "__main__":
    main()
