"""Plate i: everything the Fixed build needs from the ORIGINAL parts, in one run, time-optimised per part.

    python3.13 personal/backend/tools/make_plate_i.py  ->  hardware/print_plates/reprint_i.3mf (+ .png .stl .ini)

From the 2026-11-28 measurements: MG996R round horn = 2.25 mm disc + 3.10 mm hub underneath, Ø20.75, flat top,
12 holes in a square (middle holes 16 mm apart); bearing top -> spline tip ~7.2 mm. The horn's seating depth can't be
measured with it bolted on, so the spacer comes in 3 thicknesses (6.2 / 7.2 / 8.2, notches 1 / 2 / 3): use the one that
lets the turret plate float level with the horn fully on the spline, sand to fine-tune. It is glued under the turret plate
and the horn screws to it from below (4 servo-bag screws through the horn's 4 middle holes).
Lift link in 3 versions (MG90S single-arm horn, last hole 13 / 14 / 15 mm from the centre, notches 1 / 2 / 3): measure
R12, use the matching link, set LIFT_UP 102 / 98 / 94. Top cap with the rod holes all the way through (uncut rods).
Per-part settings: carriage strong (it snapped), everything else light/fast.
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile
import re

import cadquery as cq

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "cad"))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
import model as M  # noqa: E402
from model import P, TOL, box, cyl  # noqa: E402

STL = os.path.join(ROOT, "hardware", "stl")
SPACERS = {"CA-105": 6.2, "CA-106": 7.2, "CA-107": 8.2}
LINKS = {"CA-303": 13.0, "CA-304": 14.0, "CA-305": 15.0}


def notches(shape, pts, r=0.9):
    for x, y in pts:
        shape = shape.cut(cyl(x, y, r, -1, 50))
    return shape


def spacer(t, n):
    s = cyl(0, 0, 12.4, 0, t).cut(cyl(0, 0, 2.0, -1, t + 1))                              # small centre vent
    for a in (0, 90, 180, 270):                                                            # the horn's 4 middle holes, 16 apart
        x, y = 8 * math.cos(math.radians(a)), 8 * math.sin(math.radians(a))
        s = s.cut(cyl(x, y, TOL["servo_pilot"] / 2, -1, t - 1.2))                           # blind from below: top stays flat (glue)
    return notches(s, [(12.4 * math.cos(math.radians(45 + 12 * k)), 12.4 * math.sin(math.radians(45 + 12 * k))) for k in range(n)])


def link_len(r):
    _, ly, lz = P["lift_servo_tip"]
    t = math.radians(P["lift_theta0"])
    return math.dist((ly + r * math.cos(t), lz + r * math.sin(t)), M.LIFT_PIVOT)


def link(r, n):
    L = link_len(r)
    b = cyl(0, 0, 3.5, 0, 3).union(cyl(L, 0, 3.5, 0, 3)).union(box(0, L, -3.5, 3.5, 0, 3))
    b = b.cut(cyl(0, 0, TOL["n6_clear"] / 2, -1, 4)).cut(cyl(L, 0, TOL["servo_run"] / 2, -1, 4))   # carriage pivot | crank screw
    return notches(b, [(L / 2 - 1.6 + 1.6 * k, 3.5) for k in range(n)], r=0.6), L


def top_cap_through():
    rx, ry = P["rod_x"], P["rod_y"]
    cap = box(-27, 27, -24, 20, P["rod_top"] - 6, P["rod_top"])
    for sx in (-1, 1):
        cap = cap.cut(cyl(sx * rx, ry, TOL["rod_press"] / 2, P["rod_top"] - 7, P["rod_top"] + 1))   # THROUGH: uncut rods pass
        cap = cap.cut(cyl(sx * 15, -21, TOL["n6_clear"] / 2, P["rod_top"] - 7, P["rod_top"] + 1))
    cap = cap.rotate((0, 0, 0), (1, 0, 0), 180)                                            # printed top face down, like CA-203
    bb = cap.val().BoundingBox()
    return cap.translate((0, 0, -bb.zmin))


def main():
    names = {}
    for (pn, t), n in zip(SPACERS.items(), (1, 2, 3)):
        f = f"{pn}_horn_spacer_{t:.1f}mm"
        cq.exporters.export(spacer(t, n), os.path.join(STL, f + ".stl"), tolerance=0.02, angularTolerance=0.1)
        names[pn] = f
    for (pn, r), n in zip(LINKS.items(), (1, 2, 3)):
        s, L = link(r, n)
        f = f"{pn}_lift_link_r{r:.0f}"
        cq.exporters.export(s, os.path.join(STL, f + ".stl"), tolerance=0.02, angularTolerance=0.1)
        names[pn] = f
        print(f"{pn}: link for a {r:.0f} mm horn hole, {L:.2f} mm between holes, {n} notch(es)")
    cq.exporters.export(top_cap_through(), os.path.join(STL, "CA-204_top_cap_through.stl"), tolerance=0.02, angularTolerance=0.1)
    names["CA-204"] = "CA-204_top_cap_through"

    import make_reprint as MR
    plate = [p for p in MR.PLATES if p[0][0] == "i"]
    per_part = {k: dict(v) for k, v in MR.PER_PART.items()}
    MR.I.main(plate, MR.OUT)
    MR.F.main((), MR.OUT, plate, MR.OUT, per_part)
    name, prof, over, pns, why = plate[0]
    for ext in ("3mf", "ini", "stl"):
        src = os.path.join(MR.OUT, f"plate_i.{ext}")
        if os.path.exists(src):
            shutil.move(src, os.path.join(MR.OUT, f"reprint_i.{ext}"))
    MR.E.render([(t, MR.E.COLOURS[i % len(MR.E.COLOURS)]) for i, t in enumerate(MR.E.plate_layout(pns))],
                os.path.join(MR.OUT, "reprint_i.png"), bed=MR.E.PL.BED)
    with tempfile.TemporaryDirectory() as d:
        gc = os.path.join(d, "o.gcode")
        subprocess.run(["prusa-slicer", "--export-gcode", "--dont-arrange", "-o", gc, os.path.join(MR.OUT, "reprint_i.3mf")],
                       capture_output=True, text=True, timeout=1800)
        txt = open(gc, errors="ignore").read() if os.path.exists(gc) else ""
    t = re.search(r"estimated printing time \(normal mode\) = (.+)", txt)
    g = re.search(r"; total filament used \[g\] = ([\d.]+)", txt) or re.search(r"filament used \[g\] = ([\d.]+)", txt)
    print(f"reprint_i: {t.group(1) if t else '?'}, {g.group(1) if g else '?'} g")


if __name__ == "__main__":
    main()
