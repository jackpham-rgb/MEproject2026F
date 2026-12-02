"""Claw v3: servo -> finger -> horn. The SG90's own horn grips the spline (real moulded teeth), the finger is keyed to it.

    python3.13 personal/backend/cad/claw_v3.py  ->  hardware/stl/CA-421/423_*.stl, hardware/claw_v3/report.txt + renders

Why (2026-11-29): v2's printed spline socket doesn't grip: the SG90 spline's teeth (~0.3 mm) are below what the printer
can form. The other project's claw (and the user's class assignment) put the horn IN the gear: done here.
  left finger  a pocket in its UNDERSIDE shaped like the SG90 double-arm horn (arms cut to 5.8 mm from the centre, so
               the pocket stays inside the gear's roots); the horn's hub points up into a hole; the spline comes down
               from the servo into the hub (3 mm of grip). No screws into the finger: the arms keyed in the pocket carry
               the torque, the horn's centre screw (from below, head in a 1.2 mm recess) holds the stack together.
  assembly     servo + finger joined OUTSIDE the frame (easy access), then slid in from the front: the top plate's
               servo window is open to the front edge (frame v2 -> v3: or just cut v2's thin front strip). Both tabs
               screwed onto the posts. Right finger v2 unchanged (deep gears, #6 axle).
"""
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # repo root (backend lives in personal/)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
import claw_v2 as C  # noqa: E402
from model import P, TOL, box, cyl  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "claw_v3")
STL = os.path.join(ROOT, "hardware", "stl")
PVX, PVY, FZ0, FZ1 = C.PVX, C.PVY, C.FZ0, C.FZ1
# SG90 double-arm horn (bag): 1.5 disc/arms, 5.5 wide, hub Ø7.2 x 3.0 (model values), arms cut to 5.8 from the centre
H_DISC, H_W, H_ARM, H_HUB_R, H_HUB_H = 1.5, 5.5, 5.8, 3.6, 3.0
HEAD_RECESS = 1.2
H_Z0 = FZ0 + HEAD_RECESS                      # horn disc bottom (centre-screw head below it)
H_Z1 = H_Z0 + H_DISC                          # horn disc top = hub base
FIT = 0.3                                     # clearance per side, plus the printer's ~1 mm hole shrink (0.5 per side)


def horn():
    return box(-PVX - H_W / 2, -PVX + H_W / 2, PVY - H_ARM, PVY + H_ARM, H_Z0, H_Z1).union(
        cyl(-PVX, PVY, H_HUB_R, H_Z0, H_Z1 + H_HUB_H))


def build():
    parts, info, tab_z = C.build()
    arm, pad = C.arm_pad()
    gL, _ = C.deep_gear(-PVX, PVY, FZ0, FZ1, 180.0 / C.Z)
    fL = arm.union(pad).mirror("YZ").union(gL)
    g = FIT + 0.5
    fL = fL.cut(box(-PVX - H_W / 2 - g, -PVX + H_W / 2 + g, PVY - H_ARM - g, PVY + H_ARM + g, FZ0 - 1, H_Z1 + 0.2))   # horn pocket
    fL = fL.cut(cyl(-PVX, PVY, H_HUB_R + g, FZ0 - 1, FZ1 + 1))                                                       # hub + spline
    parts["finger_L_v2"] = ("finger_L", fL)                   # same key: claw_v2.check() runs on it unchanged
    # frame v3: the servo window open to the front edge, so servo + finger slide in assembled
    fr = parts["gripper_frame_v2"][1]
    pt, py1 = P["plate_top"], P["plate_y1"]
    bx0, bx1 = -PVX - 16.85 - 0.6, -PVX + 5.95 + 0.6
    fr = fr.cut(box(bx0, bx1 + 0.2, PVY, py1 + 1, pt[0] - 1, pt[1] + 1))
    parts["gripper_frame_v2"] = ("wrist", fr)
    parts["gripper_horn"] = ("finger_L", horn())
    return parts, info, tab_z


def main():
    os.makedirs(OUT, exist_ok=True)
    parts, info, tab_z = build()
    chk = dict(parts)
    hl = chk.pop("gripper_horn")
    chk["finger_L_v2"] = ("finger_L", chk["finger_L_v2"][1].union(hl[1]))   # the horn turns with the finger
    rep, ok = C.check(chk, info)
    rep = [r for r in rep if not r.startswith("SERVO")]
    fl, hn = parts["finger_L_v2"][1].val(), hl[1].val()
    ov = fl.intersect(hn).Volume()
    spl = cyl(-PVX, PVY, C.SPL_D / 2, C.SPL_TIP, C.SPL_TIP + 4).val()
    grip = spl.intersect(cyl(-PVX, PVY, H_HUB_R, H_Z1, H_Z1 + H_HUB_H).val()).Volume() / (math.pi * (C.SPL_D / 2) ** 2)
    sv = parts["gripper_servo_SG90"][1].val()
    rep.append(f"HORN IN THE FINGER: horn x finger {ov:.2f} mm3 (pocket {FIT} mm clear per side after the printer's shrink) -> "
               f"{'PASS' if ov < 0.5 else 'FAIL'}; spline in the horn's hub {grip:.1f} mm; horn x servo {hn.intersect(sv).Volume():.1f} mm3 "
               f"(the spline only)")
    rep.append(f"FRAME v3: servo x frame {parts['gripper_frame_v2'][1].val().intersect(sv).Volume():.1f} mm3; window open to the front: "
               "servo + finger slide in assembled")
    print("\n".join(rep))
    open(os.path.join(OUT, "report.txt"), "w").write("\n".join(rep) + "\n")
    import print_prep as PP
    for nm, key, rot in (("CA-421_gripper_frame_v3", "gripper_frame_v2", "-Y face down"),
                         ("CA-423_finger_L_v3", "finger_L_v2", "+Z (upside down, top face down)")):
        o = PP.orient(parts[key][1].val(), PP.CANDIDATES[rot])
        cq.exporters.export(cq.Workplane().add(o), os.path.join(STL, nm + ".stl"), tolerance=0.02, angularTolerance=0.1)
    # renders: from the front (open), and the left finger from below (horn pocket)
    import print_economy as E
    import numpy as np

    def tris(s):
        v, t = s.tessellate(0.08, 0.25)
        V = np.array([(q.x, q.y, q.z) for q in v])
        return V[np.array(t)]
    a = 75.0
    L = cq.Location(cq.Vector(-PVX, PVY, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), a) * cq.Location(cq.Vector(PVX, -PVY, 0))
    Rr = cq.Location(cq.Vector(PVX, PVY, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), -a) * cq.Location(cq.Vector(-PVX, -PVY, 0))
    scene = [(tris(parts["gripper_frame_v2"][1].val()), "#2f72e0"), (tris(sv), "#22346e"),
             (tris(fl.moved(L)), "#e8891c"), (tris(hn.moved(L)), "#f4f4f4"), (tris(parts["finger_R_v2"][1].val().moved(Rr)), "#3aa35c")]
    E.render(scene, os.path.join(OUT, "claw_v3_front.png"), elev=25, azim=75)
    E.render([(tris(fl), "#e8891c"), (tris(hn), "#bbbbbb")], os.path.join(OUT, "finger_L_v3_from_below.png"), elev=-55, azim=-60)
    E.render([(tris(fl), "#e8891c")], os.path.join(OUT, "finger_L_v3_pocket.png"), elev=-60, azim=-60)
    print("ALL PASS" if ok and ov < 0.5 else "CHECK")


if __name__ == "__main__":
    main()
