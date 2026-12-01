"""Plate k: turret plate CA-201 with the horn spacer built in (CA-205), from the 2026-11-29 measurements.

    python3.13 personal/backend/tools/make_plate_k.py  ->  cad/print/stl/CA-205_turret_plate_boss.stl, cad/print/reprint/reprint_k.3mf

Measured: horn top 7.6 mm below the bearing top (on the base); the plate's underside inside the hub 1.94 mm above the
bearing top (CAD 1.0); hub recess 7.33 deep (CAD 7.40). So a solid boss 7.6 + 1.94 = 9.54 mm tall from the plate's
underside down to the horn, Ø24.8 inside the recess, with 4 pilots on the horn's middle holes (16 mm apart, on the
straight lines), blind from below: the horn screws straight to the plate.
One change from the brief, on purpose: the boss reaches 2.2 mm below the hub's bottom edge, where the old base's 2 servo
blocks start 10.7 mm from the centre with their tops 0.4 mm under the horn's top face. That last 2.2 mm is Ø20.4 (inside
the horn's own Ø20.75), so it can't touch them whatever the heights. Everything else is CA-201 unchanged.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import cadquery as cq

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "cad"))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
import model as M  # noqa: E402
from model import TOL, cyl  # noqa: E402

HORN_BELOW = 7.6          # horn top below the bearing top
SEAT_ABOVE = 1.94         # plate underside (inside the hub) above the bearing top
SEAT_Z, HUB_BOTTOM_Z, BEAR_TOP_Z = 53.0, 45.6, 52.0     # CAD
BOSS_H = HORN_BELOW + SEAT_ABOVE                         # 9.54
BOSS_R, LOW_R = 24.8 / 2, 20.4 / 2
PILOT_DEPTH = 6.0


def build():
    tp = next(p["shape"] for p in M.build_parts() if p["name"] == "turret_plate")
    z_bot = SEAT_Z - BOSS_H
    boss = cyl(0, 0, BOSS_R, HUB_BOTTOM_Z, SEAT_Z + 0.5).union(cyl(0, 0, LOW_R, z_bot, HUB_BOTTOM_Z + 0.01))
    for x, y in ((8, 0), (-8, 0), (0, 8), (0, -8)):
        boss = boss.cut(cyl(x, y, TOL["servo_pilot"] / 2, z_bot - 1, z_bot + PILOT_DEPTH))
    return tp.union(boss), z_bot


def old_base_check(plate):
    """The new plate placed at the MEASURED height (seat 1.94 above the bearing top) against the base as printed."""
    real = plate.translate((0, 0, (BEAR_TOP_Z + SEAT_ABOVE) - SEAT_Z))
    tmp = tempfile.mkdtemp()
    subprocess.run(f"git archive da6e43b personal/backend/cad | tar -x -C {tmp}", shell=True, cwd=ROOT, check=True)
    f = os.path.join(tmp, "plate.step")
    cq.exporters.export(real, f)
    code = (f"import sys, json; sys.path.insert(0, {os.path.join(tmp, 'backend', 'cad')!r}); import model as M\n"
            "import cadquery as cq\nfrom model import cyl\n"
            "ps = {p['name']: p['shape'].val() for p in M.build_parts()}\n"
            f"pl = cq.importers.importStep({f!r}).val()\n"
            "out = {n: round(pl.intersect(ps[n]).Volume(), 2) for n in ('base', 'bearing_6807')}\n"
            "low = pl.intersect(cyl(0, 0, 30, 0, 52).val())\n"
            "bb = low.BoundingBox()\n"
            "blk_top = cyl(0, 0, 16, 20, 45).intersect(ps['base']).val().BoundingBox().zmax\n"
            "print(json.dumps(dict(out=out, boss_bottom=round(bb.zmin, 2), block_top=round(blk_top, 2))))\n")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=tmp)
    shutil.rmtree(tmp, ignore_errors=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


def main():
    plate, z_bot = build()
    chk = old_base_check(plate)
    print(f"boss {BOSS_H:.2f} mm tall (Ø24.8 in the recess, Ø20.4 for the last {HUB_BOTTOM_Z - z_bot:.2f} below the hub), "
          f"4 pilots Ø{TOL['servo_pilot']} x {PILOT_DEPTH} deep at 16 mm")
    print(f"vs the base as printed, plate at the measured height: overlap {chk['out']}; boss bottom z {chk['boss_bottom']} "
          f"(= horn top {BEAR_TOP_Z - HORN_BELOW}); servo block tops z {chk['block_top']}")
    # print orientation: least overhang among the 6 faces (print_prep's evaluation)
    import print_prep as PP
    best = None
    for label, rot in PP.CANDIDATES.items():
        o = PP.orient(plate.val(), rot)
        e = PP.evaluate(o, "turret_plate")
        print(f"  {label:<34} contact {e['contact']:6.0f}  overhang {e['overhang']:6.0f}  h {e['h']:5.1f}  press fits vertical {e['press_v']}/{e['press_all']}")
        key = (e["contact"] >= 300, e["press_v"], -e["overhang"], -e["h"])
        if best is None or key > best[0]:
            best = (key, label, o)
    print("orientation:", best[1])
    cq.exporters.export(cq.Workplane().add(best[2]), os.path.join(ROOT, "cad", "print", "stl", "CA-205_turret_plate_boss.stl"),
                        tolerance=0.02, angularTolerance=0.1)
    import make_reprint as MR
    plate_def = [p for p in MR.PLATES if p[0][0] == "k"]
    per_part = {k: dict(v) for k, v in MR.PER_PART.items()}
    MR.I.main(plate_def, MR.OUT)
    MR.F.main((), MR.OUT, plate_def, MR.OUT, per_part)
    for ext in ("3mf", "ini", "stl"):
        src = os.path.join(MR.OUT, f"plate_k.{ext}")
        if os.path.exists(src):
            shutil.move(src, os.path.join(MR.OUT, f"reprint_k.{ext}"))
    MR.E.render([(t, MR.E.COLOURS[i % len(MR.E.COLOURS)]) for i, t in enumerate(MR.E.plate_layout(plate_def[0][3]))],
                os.path.join(MR.OUT, "reprint_k.png"), bed=MR.E.PL.BED)
    with tempfile.TemporaryDirectory() as d:
        gc = os.path.join(d, "o.gcode")
        subprocess.run(["prusa-slicer", "--export-gcode", "--dont-arrange", "-o", gc, os.path.join(MR.OUT, "reprint_k.3mf")],
                       capture_output=True, text=True, timeout=1800)
        txt = open(gc, errors="ignore").read() if os.path.exists(gc) else ""
    t = re.search(r"estimated printing time \(normal mode\) = (.+)", txt)
    g = re.search(r"filament used \[g\] = ([\d.]+)", txt)
    print("reprint_k:", t.group(1) if t else "?", (g.group(1) + " g") if g else "")


if __name__ == "__main__":
    main()
