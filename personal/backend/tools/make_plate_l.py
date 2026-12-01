"""Plate l: the horn spacer of plate k on its own (9.54 mm, 2026-11-29 measurements), for the turret plate you already have.

    python3.13 personal/backend/tools/make_plate_l.py  ->  cad/print/stl/CA-108_horn_spacer_9.54mm.stl, cad/print/reprint/reprint_l.3mf
Ø24.8 x 7.4 (inside the hub recess) + Ø20.4 x 2.14 step at the bottom (clears the old base servo blocks), 4 recessed clearance holes
at 16 mm on the straight lines (horn screws from the top, heads down in Ø5 bores, 3 mm above the horn), 4 pilots on the diagonals from the top (optional screws through
the turret plate holes, or just epoxy). Printed big face down.
"""
import os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools")); sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "cad"))
import cadquery as cq
import make_plate_k as K
from model import cyl, TOL
H, LOW = K.BOSS_H, K.SEAT_Z - K.HUB_BOTTOM_Z          # 9.54 total, 7.4 of it inside the recess
s = cyl(0, 0, K.LOW_R, 0, H - LOW).union(cyl(0, 0, K.BOSS_R, H - LOW, H))                    # step down at the bottom
for x, y in ((8, 0), (-8, 0), (0, 8), (0, -8)):
    # horn screws from the TOP, heads sunk below the surface (2026-11-29: heads standing proud kept the spacer from
    # sitting flat): clearance through (prints ~2.4 for a ~2 mm servo-bag screw) + a deep recess: the head sits 3 mm above the horn,
    # so a servo-bag screw (3 mm spacer + 2.25 horn) is long enough; a precision screwdriver fits the Ø5 bore
    s = s.cut(cyl(x, y, (2.4 + 1.0) / 2, -1, H + 1)).cut(cyl(x, y, (5.0 + 1.0) / 2, 3.0, H + 1))   # head 3 mm above the horn: bag screws reach
for x, y in ((5.66, 5.66), (-5.66, 5.66), (-5.66, -5.66), (5.66, -5.66)):
    s = s.cut(cyl(x, y, TOL["servo_pilot"] / 2, H - 4.0, H + 1))                            # optional: plate screws from above
s = s.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, H))                                # big face on the bed
cq.exporters.export(s, os.path.join(ROOT, "cad", "print", "stl", "CA-108_horn_spacer_9.54mm.stl"), tolerance=0.02, angularTolerance=0.1)
import make_reprint as MR
pl = [p for p in MR.PLATES if p[0][0] == "l"]
MR.I.main(pl, MR.OUT); MR.F.main((), MR.OUT, pl, MR.OUT, {k: dict(v) for k, v in MR.PER_PART.items()})
for ext in ("3mf", "ini", "stl"):
    src = os.path.join(MR.OUT, f"plate_l.{ext}")
    if os.path.exists(src): shutil.move(src, os.path.join(MR.OUT, f"reprint_l.{ext}"))
MR.E.render([(t, MR.E.COLOURS[0]) for t in MR.E.plate_layout(pl[0][3])], os.path.join(MR.OUT, "reprint_l.png"), bed=MR.E.PL.BED)
with tempfile.TemporaryDirectory() as d:
    gc = os.path.join(d, "o.gcode")
    subprocess.run(["prusa-slicer", "--export-gcode", "--dont-arrange", "-o", gc, os.path.join(MR.OUT, "reprint_l.3mf")], capture_output=True, text=True, timeout=900)
    txt = open(gc, errors="ignore").read() if os.path.exists(gc) else ""
t = re.search(r"estimated printing time \(normal mode\) = (.+)", txt)
print("reprint_l:", t.group(1) if t else "?")
