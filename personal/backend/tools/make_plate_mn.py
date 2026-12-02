"""Plates m and n (2026-11-29): claw v3 + the turret plate with the built-in horn boss.

    python3.13 personal/backend/tools/make_plate_mn.py  ->  hardware/print_plates/reprint_m.3mf, reprint_n.3mf
(run personal/backend/cad/claw_v3.py and personal/backend/tools/make_plate_k.py first: they write the STLs)
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "cad"))
import make_reprint as MR  # noqa: E402

for L in (sys.argv[1] if len(sys.argv) > 1 else "mn"):
    pl = [p for p in MR.PLATES if p[0][0] == L]
    MR.I.main(pl, MR.OUT)
    MR.F.main((), MR.OUT, pl, MR.OUT, {k: dict(v) for k, v in MR.PER_PART.items()})
    for ext in ("3mf", "ini", "stl"):
        src = os.path.join(MR.OUT, f"plate_{L}.{ext}")
        if os.path.exists(src):
            shutil.move(src, os.path.join(MR.OUT, f"reprint_{L}.{ext}"))
    MR.E.render([(t, MR.E.COLOURS[i % len(MR.E.COLOURS)]) for i, t in enumerate(MR.E.plate_layout(pl[0][3]))],
                os.path.join(MR.OUT, f"reprint_{L}.png"), bed=MR.E.PL.BED)
    with tempfile.TemporaryDirectory() as d:
        gc = os.path.join(d, "o.gcode")
        subprocess.run(["prusa-slicer", "--export-gcode", "--dont-arrange", "-o", gc, os.path.join(MR.OUT, f"reprint_{L}.3mf")],
                       capture_output=True, text=True, timeout=2400)
        txt = open(gc, errors="ignore").read() if os.path.exists(gc) else ""
    t = re.search(r"estimated printing time \(normal mode\) = (.+)", txt)
    print(f"reprint_{L}:", t.group(1) if t else "?")
