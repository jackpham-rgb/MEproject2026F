"""The robot AS BUILT (2026-12-01): one parts list for the STEP export, the 2D drawings, the checks and the BOM.

    import as_built; parts = as_built.build_parts()      # same dict format as model.build_parts()

What differs from model.build_parts() (the original detail design):
  * base + MG996R          : the base as printed (model at git 674829a, built once and cached in build/old_base.step)
  * turret plate CA-201    : with the horn boss (CA-205, personal/backend/tools/make_plate_k.py)
  * turntable horn         : the real round horn (Ø20.75) on the boss
  * top cap CA-203         : rod holes through (plate i)
  * claw                   : claw v4 (single-arm horn, fingers v4) + gripper frame v5 (outer tab post widened)
  * spine CA-202           : model.py's current spine (8 mm lift-servo bracket + gusset)
  * no buck converter (the LIZVOR adapter at 5.8 V feeds the servos), no tolerance coupon (printer-specific);
    START button and LED off the panel (button on the breadboard, LED in the Uno header)
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # repo root (backend lives in personal/)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
import model as M  # noqa: E402
from model import P, TOL, box, cyl  # noqa: E402

OLD_COMMIT = "674829a"            # the CAD the base was printed from (23 Nov)
CACHE = os.path.join(HERE, "build", "old_base.step")
CACHE_SERVO = os.path.join(HERE, "build", "old_mg996r.step")
SERVO_DROP = 5.0                  # measured: the real MG996R spline sits 5 mm lower than the 23 Nov CAD (original_fixes.py)
DROP = {"buck_XL4015", "tolerance_coupon", "start_button", "status_led"}   # button + LED now on the breadboard / Uno


def _old_base():
    """Base + MG996R from the CAD the base was printed from, built once in a temp folder and cached as STEP."""
    if not (os.path.exists(CACHE) and os.path.exists(CACHE_SERVO)):
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        tmp = tempfile.mkdtemp()
        subprocess.run(f"git archive {OLD_COMMIT} backend/cad | tar -x -C {tmp}", shell=True, cwd=ROOT, check=True)
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import model as M, cadquery as cq\n"
                "ps = {p['name']: p['shape'] for p in M.build_parts()}\n"
                "cq.exporters.export(ps['base'], sys.argv[2]); cq.exporters.export(ps['turntable_servo_MG996R'], sys.argv[3])\n")
        subprocess.run([sys.executable, "-c", code, os.path.join(tmp, "backend", "cad"), CACHE, CACHE_SERVO], cwd=tmp, check=True)
        shutil.rmtree(tmp, ignore_errors=True)
    return cq.importers.importStep(CACHE), cq.importers.importStep(CACHE_SERVO)


def _horn_and_cap():
    import make_plate_k as K
    plate, _ = K.build()
    top = K.SEAT_Z - K.BOSS_H                                   # the horn's top on the boss
    horn = cyl(0, 0, 20.75 / 2, top - 2.25, top).union(cyl(0, 0, 4.5, top - 2.25 - 3.10, top - 2.25))
    for a in (0, 90, 180, 270):
        horn = horn.cut(cyl(8 * math.cos(math.radians(a)), 8 * math.sin(math.radians(a)), 0.8, 30, 60))
    rx, ry = P["rod_x"], P["rod_y"]
    cap = box(-27, 27, -24, 20, P["rod_top"] - 6, P["rod_top"])
    for sx in (-1, 1):
        cap = cap.cut(cyl(sx * rx, ry, TOL["rod_press"] / 2, P["rod_top"] - 7, P["rod_top"] + 1)).cut(
            cyl(sx * 15, -21, TOL["n6_clear"] / 2, P["rod_top"] - 7, P["rod_top"] + 1))
    return plate, horn, cap


def build_parts():
    parts = [p for p in M.build_parts() if p["name"] not in DROP]
    by = {p["name"]: p for p in parts}
    base, servo = _old_base()
    plate, horn, cap = _horn_and_cap()
    import frame_v5 as F5
    claw = F5.build()[0]

    def put(name, shape, note=None):
        p = by[name]
        p["shape"] = p["collide"] = shape
        if note:
            p["note"] = note
    put("base", base, "Base as printed (CAD of 23 Nov).")
    horn_top = horn.val().BoundingBox().zmax                     # the real spline ends inside the horn hub, not above it
    put("turntable_servo_MG996R", servo.translate((0, 0, -SERVO_DROP)).cut(cyl(0, 0, 5.0, horn_top, horn_top + 10)))   # old CAD: MG996R 5 mm too tall
    put("turret_plate", plate, "Turret plate with the horn boss (CA-205): the horn screws straight to the plate.")
    put("turntable_horn", horn)
    put("top_cap", cap, "Top cap, rod holes through.")
    put("gripper_frame", claw["gripper_frame_v2"][1], "Gripper frame v5: claw v4 frame with the outer tab post widened (6.8 mm wall).")
    put("finger_L", claw["finger_L_v2"][1], "Left finger v4: single-arm horn pocket.")
    put("finger_R", claw["finger_R_v2"][1], "Right finger v4.")
    put("gripper_servo_SG90", claw["gripper_servo_SG90"][1])
    put("gripper_horn", claw["gripper_horn"][1])
    # bought parts in the same detail and place as the 3D robot page (servo lead exits, horns, bearings, axle screw)
    import visual as V
    for name, shape in V.bought_shapes(drop_mg996r=SERVO_DROP, horn_top=horn_top).items():
        wp = cq.Workplane("XY").add(shape.val() if hasattr(shape, "val") else shape)
        if name.endswith("_lead"):              # the servo's lead where it leaves the body: flexible, rides with its servo
            srv = by[name[:-5]]
            parts.append(dict(name=name, group=srv["group"], shape=wp, material="buy", mass=0.5, collide=wp,
                              note="Servo lead (flexible): drawn where it leaves the body"))
        else:
            put(name, wp)
    return parts


if __name__ == "__main__":
    for p in build_parts():
        print(f"{p['name']:24s} {p['group']:9s} {p['material']:8s} {p['shape'].val().Volume():10.0f} mm3")
