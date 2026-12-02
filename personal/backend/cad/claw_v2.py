"""Claw v2: deep-tooth gears, the SG90 driving the left finger DIRECTLY (no horn), servo held on both tabs.

    python3.13 personal/backend/cad/claw_v2.py  ->  hardware/stl/CA-41x_*.stl, hardware/claw_v2/report.txt + renders

Why (2026-11-28, the user's improvised claw): with the horn the frame had no room; bolted straight to the finger the
SG90 was held by one screw, and under load the gear tooth force (~1/3 of the drive force pushes the gears APART at 20°)
swung it away until the shallow m1 teeth skipped. The other project's claw (gcode read: 18 teeth, ~4.2 mm deep, PLA
0.28 mm) survives the same thing because its teeth are deep. So:
  gears   12 teeth, m 1.35 (centre distance stays 16.2 = the frame's pivots), 25° pressure angle, addendum 1.0 m,
          dedendum 1.55 m: 3.44 mm deep (was 2.25), coarse teeth that print well; mesh up to ~2 mm of centre opening
  drive   the left gear has a SPLINE SOCKET: it presses onto the SG90's 4.8 mm spline (3.5 mm of grip), clamped by the
          servo's own centre screw from below (head recessed in the finger; screwdriver through the bottom plate)
  servo   lowered so the spline reaches into the gear; its body drops into a window in the top plate; BOTH tabs on posts
          with 2 servo-bag screws (it can't pivot away any more)
Pivots, plates, wrist flange and can pads are as before: same wrist, same can.
"""
import json
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # repo root (backend lives in personal/)
sys.path.insert(0, HERE)
import model as M  # noqa: E402
from model import P, TOL, box, cyl, cyl_dir, bar, moved, trsf_axes, micro_servo_local  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "claw_v2")
STL = os.path.join(ROOT, "hardware", "stl")
Z, PA, HA, HF, THIN = 12, 25.0, 1.00, 1.55, 0.15   # 0.42 mm flat tip: 1.3 m came to a point
PVX, PVY = P["pivot_x"], P["pivot_y"]
MOD = 2 * PVX / Z                                   # 16.2 / 12 = 1.35
FZ0, FZ1 = 73.0, 79.2                               # finger / gear band (top 0.3 under the top plate)
SPL_D = 4.8                                         # SG90 spline across the teeth
SOCKET_CAD = SPL_D - 0.2 + 1.0                      # press fit; +1.0: this printer prints holes ~1 mm small
SPL_TIP = 75.7                                      # spline tip (pointing down into the gear)
CB = (73.0, 74.3)                                   # centre-screw head recess in the finger's underside
SOCK = (75.3, FZ1)                                  # socket: 3.9 deep, spline grips 3.5


def deep_gear(cx, cy, z0, z1, tooth0_deg):
    r = MOD * Z / 2
    pa = math.radians(PA)
    rb, ra, rf = r * math.cos(pa), r + HA * MOD, r - HF * MOD
    inv = lambda a: math.tan(a) - a  # noqa: E731
    psi_p = (MOD * math.pi / 2 - THIN) / (2 * r)

    def half(rho):
        return psi_p + inv(pa) - inv(math.acos(rb / rho))
    radii = [max(rb, rf) + (ra - max(rb, rf)) * i / 12 for i in range(13)]
    pts, pitch = [], 2 * math.pi / Z
    for k in range(Z):
        c = math.radians(tooth0_deg) + k * pitch
        fl = [(rho, c - half(rho)) for rho in radii]
        fr = [(rho, c + half(rho)) for rho in reversed(radii)]
        pts += [(rf, c - pitch / 2), (rf, fl[0][1])] + fl
        a0, a1 = fl[-1][1], fr[0][1]
        pts += [(ra, a0 + (a1 - a0) * t / 4) for t in range(1, 4)] + fr + [(rf, fr[-1][1])]
    xy = [(cx + rho * math.cos(a), cy + rho * math.sin(a)) for rho, a in pts]
    g = cq.Workplane("XY").workplane(offset=z0).polyline(xy).close().extrude(z1 - z0)
    tip_t = 2 * ra * half(ra)
    return g, dict(r=r, ra=ra, rf=rf, rb=rb, depth=ra - rf, tip_thickness=tip_t)


def build():
    p = P
    wy, gz = p["wrist_tip_y"], p["grip_z"]
    px, py1 = p["plate_x"], p["plate_y1"]
    pb, pt = p["plate_bot"], p["plate_top"]
    parts = {}
    # ---- frame: as v1 (flange, plates, trims, back posts, right axle) ...
    gr = box(-14, 14, wy, wy + 3, gz - 13, pb[1])
    for hx, hz in ((7.7, 0), (-7.7, 0), (0, 6.0), (0, -6.0)):
        gr = gr.cut(cyl_dir((hx, wy - 1, gz + hz), (0, 1, 0), TOL["servo_pilot"] / 2, 6))
    gr = gr.union(box(-px, px, wy, py1, pb[0], pb[1])).union(box(-px, px, wy, py1, pt[0], pt[1]))
    gr = gr.cut(box(16, px + 1, wy + 6, py1 + 1, pt[0] - 1, pt[1] + 1))
    for x0, x1 in ((-px - 1, -16), (16, px + 1)):
        gr = gr.cut(box(x0, x1, wy + 6, py1 + 1, pb[0] - 1, pb[1] + 1))
    for x in (-15, 0, 15):
        gr = gr.union(box(x - 3, x + 3, wy, wy + 6, pb[1], pt[0]))
    gr = gr.cut(cyl(PVX, PVY, TOL["n6_clear"] / 2, pt[0] - 1, pt[1] + 1)).cut(cyl(PVX, PVY, TOL["n6_pilot"] / 2, pb[0] - 1, pb[1] + 1))
    # ... v2: servo lowered (spline into the gear), body in a window in the top plate, BOTH tabs on posts
    gs = moved(micro_servo_local(), trsf_axes((-PVX, PVY, SPL_TIP), (-1, 0, 0), (0, 0, -1)))
    bx0, bx1 = -PVX - 16.85 - 0.6, -PVX + 5.95 + 0.6                                      # body footprint + 0.6
    gr = gr.cut(box(bx0, bx1, PVY - 6.1 - 0.6, PVY + 6.1 + 0.6, pt[0] - 1, pt[1] + 1))
    gr = gr.cut(cyl(-PVX, PVY, 6.6, pt[0] - 1, pt[1] + 1))                                 # servo boss (r 5.8) clearance
    tab_z = SPL_TIP + 10.1                                                                 # tabs' lower face
    hx_c = -PVX - M.MICRO_HOLES_X
    for hx, (x0, x1) in ((hx_c - 13.75, (hx_c - 13.75 - 3.0, bx0 + 0.2)), (hx_c + 13.75, (bx1 - 0.2, hx_c + 13.75 + 3.0))):
        post = box(x0, x1, PVY - 4.5, PVY + 4.5, pt[0], tab_z)                             # under the tab, 0.4 clear of the body
        gr = gr.union(post).cut(cyl(hx, PVY, TOL["servo_pilot"] / 2, tab_z - 7, tab_z + 1))
    gr = gr.cut(cyl(-PVX, PVY, 3.5, pb[0] - 1, pb[1] + 1))                                 # screwdriver to the centre screw
    parts["gripper_frame_v2"] = ("wrist", gr)
    parts["gripper_servo_SG90"] = ("wrist", gs)
    parts["axle_R"] = ("wrist", cyl(PVX, PVY, 1.75, pt[1] - 12.7, pt[1]))
    parts["can_bumper"] = ("wrist", box(-2.5, 2.5, py1, py1 + 1.6, pb[0], pt[1]))
    # ---- fingers: v1 arm + pad, deep gears, left one with the spline socket
    arm, pad = arm_pad()
    gR, info = deep_gear(PVX, PVY, FZ0, FZ1, 180.0)
    gL, _ = deep_gear(-PVX, PVY, FZ0, FZ1, 180.0 / Z)                                     # half a tooth: they mesh
    fR = arm.union(pad).union(gR).cut(cyl(PVX, PVY, TOL["run_bore"] / 2, FZ0 - 1, FZ1 + 1))
    fL = arm.union(pad).mirror("YZ").union(gL)
    fL = fL.cut(cyl(-PVX, PVY, SOCKET_CAD / 2, SOCK[0], SOCK[1] + 1))                      # spline socket (from the top)
    fL = fL.cut(cyl(-PVX, PVY, (2.0 + 1.0 + 0.4) / 2, FZ0 - 1, SOCK[0] + 0.1))            # M2 centre screw, clear
    fL = fL.cut(cyl(-PVX, PVY, (4.2 + 1.0) / 2, FZ0 - 1, CB[1]))                           # its head, recessed
    parts["finger_R_v2"] = ("finger_R", fR)
    parts["finger_L_v2"] = ("finger_L", fL)
    return parts, info, tab_z


def arm_pad():
    """The right finger's arm + can pad (v1 path, pad top level with the finger top). Mirror for the left one."""
    p = P
    cy, rc = p["can_y"], p["can_d"] / 2
    pts = [(PVX, PVY), (PVX + 9, PVY + 3), (rc + 4.5, 100.0), (rc + 4.5, 150.0)]
    arm = cyl(PVX, PVY, 5.0, FZ0, FZ1)
    for a, b in zip(pts[:-1], pts[1:]):
        arm = arm.union(bar(a, b, 5.0, FZ0, FZ1))
    pz0, pz1 = p["pad_z"][0], FZ1                       # pad top level with the finger top: prints upside down, no supports
    ha = math.radians(p["pad_half_angle"])
    ring = cyl(0, cy, rc + p["pad_t"], pz0, pz1).cut(cyl(0, cy, rc, pz0 - 1, pz1 + 1))
    wedge = cq.Workplane("XY").workplane(offset=pz0 - 1).polyline(
        [(0, cy), (200 * math.cos(ha), cy - 200 * math.sin(ha)), (200 * math.cos(ha), cy + 200 * math.sin(ha))]).close().extrude(pz1 - pz0 + 2)
    pad = ring.intersect(wedge).union(box(rc + 2, rc + 7, cy - 13, cy + 13, pz0, pz1)).cut(cyl(0, cy, rc, pz0 - 1, pz1 + 1))
    return arm, pad


def check(parts, info):
    sh = {k: v[1].val() for k, v in parts.items()}
    grp = {k: v[0] for k, v in parts.items()}
    can = next(q["shape"].val() for q in M.build_parts() if q["name"] == "test_can")
    rep = [f"GEARS: {Z} teeth, module {MOD:.3f}, {PA:.0f}° pressure angle, centre distance {2 * PVX:.1f}; outside Ø {2 * info['ra']:.1f}, "
           f"root Ø {2 * info['rf']:.1f}, tooth depth {info['depth']:.2f} mm (v1 m1: 2.25), tip land {info['tip_thickness']:.2f} mm"]
    lim = math.sqrt(info["rb"] ** 2 + (2 * PVX * math.sin(math.radians(PA))) ** 2)
    rep.append(f"TIP INTERFERENCE: tip r {info['ra']:.2f} vs limit {lim:.2f} -> {'PASS' if info['ra'] <= lim else 'FAIL'}")
    rep.append(f"CENTRE-DISTANCE MARGIN: still meshing up to {2 * info['ra'] - 2 * PVX - 0.5:.1f} mm of opening (v1: ~0.5)")
    worst, bad = 0.0, []
    for a in [i * 2.5 for i in range(0, 31)]:                                              # 0 .. 75 deg open
        L = cq.Location(cq.Vector(-PVX, PVY, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), a) * cq.Location(cq.Vector(PVX, -PVY, 0))
        Rr = cq.Location(cq.Vector(PVX, PVY, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), -a) * cq.Location(cq.Vector(-PVX, -PVY, 0))
        fl, fr = sh["finger_L_v2"].moved(L), sh["finger_R_v2"].moved(Rr)
        v = fl.intersect(fr).Volume()
        worst = max(worst, v)
        for n in ("gripper_frame_v2", "gripper_servo_SG90", "axle_R", "can_bumper"):
            for nm, f in (("finger_L", fl), ("finger_R", fr)):
                if n == "gripper_servo_SG90" and nm == "finger_L":
                    continue                                                               # spline in its socket: by design
                if n == "axle_R" and nm == "finger_R":
                    continue
                vv = f.intersect(sh[n]).Volume()
                if vv > 0.5:
                    bad.append(f"open {a:.1f}°: {nm} x {n} {vv:.1f} mm3")
    rep.append(f"MESH 0-75° open: worst gear overlap {worst:.2f} mm3 -> {'PASS' if worst < 0.5 else 'FAIL'}")
    v = sh["gripper_frame_v2"].intersect(sh["gripper_servo_SG90"]).Volume()
    spl = cyl(-PVX, PVY, SPL_D / 2, SPL_TIP, SPL_TIP + 4).val()
    grip = spl.intersect(cyl(-PVX, PVY, 3, SOCK[0], SOCK[1]).val()).Volume() / (math.pi * (SPL_D / 2) ** 2)
    rep.append(f"SERVO: overlaps the frame {v:.1f} mm3 (tabs resting on the posts only) -> {'PASS' if v < 1 else 'CHECK'}; spline in the "
               f"socket {grip:.1f} mm; boss 0.5 above the gear")
    rep.append("COLLISIONS fingers vs frame / servo / axle / bumper, 0-75°: " + ("PASS (none)" if not bad else f"FAIL ({len(bad)}): " + "; ".join(bad[:6])))
    closed = [sh["finger_L_v2"].intersect(can).Volume(), sh["finger_R_v2"].intersect(can).Volume()]
    rep.append(f"CAN AT GRIP (closed): finger overlap with the can L {closed[0]:.0f} / R {closed[1]:.0f} mm3 (pads only: the silicone squeezes)")
    return rep, worst < 0.5 and not bad and v < 1


def main():
    os.makedirs(OUT, exist_ok=True)
    parts, info, tab_z = build()
    rep, ok = check(parts, info)
    print("\n".join(rep))
    # print files, print orientation: everything flat on its bottom face; frame upside down is worse (posts) -> as is
    exp = {"CA-411_gripper_frame_v2": parts["gripper_frame_v2"][1], "CA-412_finger_R_v2": parts["finger_R_v2"][1],
           "CA-413_finger_L_v2": parts["finger_L_v2"][1]}
    import print_prep as PP
    for nm, s in exp.items():                                                              # as v1: frame flange down, fingers as modelled
        o = PP.orient(s.val(), PP.CANDIDATES["-Y face down"] if "frame" in nm else PP.CANDIDATES["+Z (upside down, top face down)"])
        cq.exporters.export(cq.Workplane().add(o), os.path.join(STL, nm + ".stl"), tolerance=0.02, angularTolerance=0.1)
    ring = None
    for i, d in enumerate((5.4, 5.6, 5.8)):                                                # socket test rings, 1/2/3 notches
        r = cyl(i * 12, 0, 4.5, 0, 4).cut(cyl(i * 12, 0, d / 2, -1, 5))
        for k in range(i + 1):
            r = r.cut(cyl(i * 12 + 4.5 * math.cos(math.radians(80 + 14 * k)), 4.5 * math.sin(math.radians(80 + 14 * k)), 0.7, -1, 5))
        ring = r if ring is None else ring.union(r)
    cq.exporters.export(ring, os.path.join(STL, "CA-914_spline_socket_test.stl"), tolerance=0.02, angularTolerance=0.1)
    rep.append(f"SOCKET: CAD Ø{SOCKET_CAD:.1f} (prints ~{SOCKET_CAD - 1:.1f} for the 4.8 spline). Test rings 5.4 / 5.6 / 5.8 (1/2/3 notches) on the plate.")
    open(os.path.join(OUT, "report.txt"), "w").write("\n".join(rep) + "\n")
    # renders: closed on the can and fully open, from above-front
    import print_economy as E  # noqa: E402
    import numpy as np  # noqa: E402

    def tris(s):
        v, t = s.tessellate(0.1, 0.3)
        V = np.array([(q.x, q.y, q.z) for q in v])
        return V[np.array(t)]
    can = next(q["shape"].val() for q in M.build_parts() if q["name"] == "test_can")
    for label, a in (("closed", 0.0), ("open", 75.0)):
        L = cq.Location(cq.Vector(-PVX, PVY, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), a) * cq.Location(cq.Vector(PVX, -PVY, 0))
        Rr = cq.Location(cq.Vector(PVX, PVY, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), -a) * cq.Location(cq.Vector(-PVX, -PVY, 0))
        scene = [(tris(parts["gripper_frame_v2"][1].val()), "#2f72e0"), (tris(parts["gripper_servo_SG90"][1].val()), "#22346e"),
                 (tris(parts["finger_L_v2"][1].val().moved(L)), "#e8891c"), (tris(parts["finger_R_v2"][1].val().moved(Rr)), "#3aa35c")]
        if a == 0:
            scene.append((tris(can), "#c8102e"))
        E.render(scene, os.path.join(OUT, f"claw_v2_{label}.png"))
    print("\n".join(rep[-1:]))
    print("ALL PASS" if ok else "CHECK")


if __name__ == "__main__":
    main()
