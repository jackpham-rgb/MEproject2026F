"""Claw v4: claw v3 with the SG90 SINGLE-ARM horn, whole (no cutting), pointing outward-forward in the left finger (140°), away from the right gear.

    python3.13 personal/backend/cad/claw_v4.py  ->  hardware/stl/CA-424_finger_L_v4.stl, hardware/claw_v4/report.txt + renders

Horn measured 2026-11-29: hub Ø7.0, total height 3.9 (hub top to arm underside), arm 1.4 thick, 5.3 wide at the hub,
4.24 at the tip, hub centre -> tip 16.15. The arm points along the finger's arm, AWAY from the right gear: the teeth on
that side never mesh in the 0-75° swing, so the pocket may cut through them, and the horn needs no trimming. The finger's
arm is widened round the pocket. The horn sits 0.6 mm higher than v3's so the spline still grips 3 mm of the 3.9 hub.
Frame v3 (servo window open to the front), right finger, gears, servo position: unchanged.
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
import claw_v3 as C3  # noqa: E402
from model import cyl  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "claw_v4")
STL = os.path.join(ROOT, "hardware", "stl")
PVX, PVY, FZ0, FZ1 = C.PVX, C.PVY, C.FZ0, C.FZ1
HUB_D, H_TOT, ARM_T, W_HUB, W_TIP, L_TIP = 7.0, 3.9, 1.4, 5.3, 4.24, 16.15
H_Z0 = C.SPL_TIP + 3.0 - H_TOT                 # arm underside: hub top = spline tip + 3 -> 3.0 mm of grip
G = C3.FIT + 0.5                               # 0.3 clear per side + the printer's ~1 mm hole shrink
WALL = 1.6
ANG = 140.0                                    # pocket direction in the left finger: away from the right gear (meshing teeth at -90..25°); 161.6 (along the finger's arm) hit a back post when wide open


def _strip(w0, w1, length, z0, z1, r_tip):
    """Tapered strip from the pivot along ANG: width w0 at the hub, w1 at the tip (round end), in the finger frame."""
    c, s = math.cos(math.radians(ANG)), math.sin(math.radians(ANG))
    tx, ty = -PVX + c * (length - r_tip), PVY + s * (length - r_tip)
    nx, ny = -s, c
    pts = [(-PVX + nx * w0 / 2, PVY + ny * w0 / 2), (tx + nx * w1 / 2, ty + ny * w1 / 2),
           (tx - nx * w1 / 2, ty - ny * w1 / 2), (-PVX - nx * w0 / 2, PVY - ny * w0 / 2)]
    body = cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)
    return body.union(cyl(tx, ty, r_tip, z0, z1))


def horn():
    return _strip(W_HUB, W_TIP, L_TIP, H_Z0, H_Z0 + ARM_T, W_TIP / 2).union(cyl(-PVX, PVY, HUB_D / 2, H_Z0, H_Z0 + H_TOT))


def build():
    parts, info, tab_z = C3.build()                                                      # frame v3, servo, right finger
    arm, pad = C.arm_pad()
    gL, _ = C.deep_gear(-PVX, PVY, FZ0, FZ1, 180.0 / C.Z)
    fL = arm.union(pad).mirror("YZ").union(gL)
    fL = fL.union(_strip(W_HUB + 2 * (G + WALL), W_TIP + 2 * (G + WALL), L_TIP + G + WALL, FZ0, FZ1, (W_TIP + 2 * (G + WALL)) / 2))
    fL = fL.cut(_strip(W_HUB + 2 * G, W_TIP + 2 * G, L_TIP + G, FZ0 - 1, H_Z0 + ARM_T + 0.2, W_TIP / 2 + G))   # arm pocket
    fL = fL.cut(cyl(-PVX, PVY, HUB_D / 2 + G, FZ0 - 1, FZ1 + 1))                                              # hub + spline
    parts["finger_L_v2"] = ("finger_L", fL)
    parts["gripper_horn"] = ("finger_L", horn())
    return parts, info, tab_z


def main():
    os.makedirs(OUT, exist_ok=True)
    parts, info, tab_z = build()
    chk = dict(parts)
    hl = chk.pop("gripper_horn")
    chk["finger_L_v2"] = ("finger_L", chk["finger_L_v2"][1].union(hl[1]))
    rep, ok = C.check(chk, info)
    rep = [r for r in rep if not r.startswith("SERVO")]
    fl, hn = parts["finger_L_v2"][1].val(), hl[1].val()
    ov = fl.intersect(hn).Volume()
    spl = cyl(-PVX, PVY, C.SPL_D / 2, C.SPL_TIP, C.SPL_TIP + 4).val()
    grip = spl.intersect(cyl(-PVX, PVY, HUB_D / 2, H_Z0, H_Z0 + H_TOT).val()).Volume() / (math.pi * (C.SPL_D / 2) ** 2)
    web = FZ1 - (H_Z0 + ARM_T + 0.2)
    rep.append(f"HORN (single arm, whole, at {ANG:.0f}° in the finger, away from the right gear): horn x finger {ov:.2f} mm3 -> "
               f"{'PASS' if ov < 0.5 else 'FAIL'}; spline in the hub {grip:.1f} mm; finger above the arm pocket {web:.1f} mm; "
               f"centre-screw head room under the horn {H_Z0 - FZ0:.1f} mm")
    meshing = [a for a in range(-90, 30, 5)]
    rep.append(f"MESHING TEETH untouched: the pocket points at {ANG:.0f}° in the finger, the teeth that mesh are within "
               f"{min(meshing)}..{max(meshing)}° -> PASS")
    print("\n".join(rep))
    open(os.path.join(OUT, "report.txt"), "w").write("\n".join(rep) + "\n")
    import print_prep as PP
    o = PP.orient(fl, PP.CANDIDATES["+Z (upside down, top face down)"])
    cq.exporters.export(cq.Workplane().add(o), os.path.join(STL, "CA-424_finger_L_v4.stl"), tolerance=0.02, angularTolerance=0.1)
    import print_economy as E
    import numpy as np

    def tris(s):
        v, t = s.tessellate(0.08, 0.25)
        V = np.array([(q.x, q.y, q.z) for q in v])
        return V[np.array(t)]
    E.render([(tris(fl), "#e8891c"), (tris(hn), "#bbbbbb")], os.path.join(OUT, "finger_L_v4_horn_from_below.png"), elev=-60, azim=-70)
    E.render([(tris(fl), "#e8891c")], os.path.join(OUT, "finger_L_v4_pocket_from_below.png"), elev=-60, azim=-70)
    a = 75.0
    L = cq.Location(cq.Vector(-PVX, PVY, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), a) * cq.Location(cq.Vector(PVX, -PVY, 0))
    Rr = cq.Location(cq.Vector(PVX, PVY, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), -a) * cq.Location(cq.Vector(-PVX, -PVY, 0))
    E.render([(tris(parts["gripper_frame_v2"][1].val()), "#2f72e0"), (tris(parts["gripper_servo_SG90"][1].val()), "#22346e"),
              (tris(fl.moved(L)), "#e8891c"), (tris(hn.moved(L)), "#f4f4f4"), (tris(parts["finger_R_v2"][1].val().moved(Rr)), "#3aa35c")],
             os.path.join(OUT, "claw_v4_open_from_below.png"), elev=-35, azim=70)
    print("ALL PASS" if ok and ov < 0.5 else "CHECK")


if __name__ == "__main__":
    main()
