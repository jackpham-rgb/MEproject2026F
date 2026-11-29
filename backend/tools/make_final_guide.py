"""Tab "★ Build now": the robot exactly as it will be after printing plates i + j, step by step.

    python3.13 backend/tools/make_final_guide.py  ->  viewer/data/final.json  (viewer/assembly.html?data=final)

Parts: the ORIGINAL base + MG996R + bearing (from the 23 Nov guide), horn + spacer drawn at the 28 Nov measurements,
turret plate / spine / rods / lift servo / wrist (unchanged), carriage + lift link + top cap with through holes (plate i),
claw v2 (plate j). Order changed on purpose: the base goes first, because the spacer is chosen on the bare turret plate
sitting on the real servo; the claw v2 fingers go in BEFORE the SG90 (its spline drops into the left gear from above).
"""
import json
import math
import os
import sys

import cadquery as cq

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "backend", "cad"))
sys.path.insert(0, os.path.join(ROOT, "backend", "tools"))
import claw_v2 as C  # noqa: E402
import make_plate_i as PI  # noqa: E402
from model import P, cyl, cyl_dir  # noqa: E402

A = json.load(open(os.path.join(ROOT, "viewer", "data", "assembly.json")))
O = json.load(open(os.path.join(ROOT, "viewer", "data", "original.json")))
OUT = os.path.join(ROOT, "viewer", "data", "final.json")

GONE_A = {"gripper_frame", "finger_L", "finger_R", "gripper_horn", "gripper_servo_SG90", "top_cap", "base",
          "turntable_servo_MG996R", "turntable_horn", "screw_26", "screw_27", "screw_28", "screw_29",
          "screw_00", "screw_01", "screw_02", "screw_03", "screw_05", "screw_06", "screw_07", "screw_08"}
FROM_O = {"base", "turntable_servo_MG996R", "screw_00", "screw_01", "screw_02", "screw_03"}
SPACER_T, HORN_TOP = 7.2, 53.0 - 7.2                 # the measured guess; the guide picks 6.2 / 7.2 / 8.2


def mesh(owner, shape, kind, color):
    v, t = shape.tessellate(0.1, 0.3)
    return dict(owner=owner, kind=kind, color=color, v=[round(c, 2) for vv in v for c in (vv.x, vv.y, vv.z)], f=[i for x in t for i in x])


def screw_mesh(s):
    ax = cq.Vector(*s["axis"])
    return cq.Solid.makeCylinder(0.8 if s["kind"] == "sb" else 1.0, s["length"], cq.Vector(*s["head"]), ax).fuse(
        cq.Solid.makeCylinder(s["head_r"], s["head_h"], cq.Vector(*s["head"]), -ax))


def main():
    meshes = [m for m in A["meshes"] if m["owner"] not in GONE_A]
    meshes += [m for m in O["meshes"] if m["owner"] in FROM_O]
    screws = [s for s in A["screws"] if s["name"] not in GONE_A] + [s for s in O["screws"] if s["name"] in FROM_O]
    names = {**A["names"], **{k: v for k, v in O["names"].items() if k in FROM_O}}
    printed = set(A["printed"]) - {"gripper_frame", "finger_L", "finger_R", "top_cap"}

    # horn (measured: 2.25 disc Ø20.75 + 3.10 hub below) + spacer, at the 7.2 mm guess
    horn = cyl(0, 0, 20.75 / 2, HORN_TOP - 2.25, HORN_TOP).union(cyl(0, 0, 4.5, HORN_TOP - 2.25 - 3.10, HORN_TOP - 2.25))
    for a in (0, 90, 180, 270):
        horn = horn.cut(cyl(8 * math.cos(math.radians(a)), 8 * math.sin(math.radians(a)), 0.8, 30, 60))
    spacer = cyl(0, 0, 12.4, HORN_TOP, 53.0).cut(cyl(0, 0, 2.0, 40, 60))
    meshes += [mesh("turntable_horn", horn.val(), "bought", "#f4f4f4"), mesh("horn_spacer", spacer.val(), "printed", "#2f72e0")]
    names.update(turntable_horn="MG996R round horn (yours, Ø20.75)", horn_spacer="Horn spacer (plate i: 6.2 / 7.2 / 8.2)")
    printed |= {"horn_spacer"}
    new_screws = []
    for k, a in enumerate((0, 90, 180, 270)):
        new_screws.append(dict(name=f"fs_h{k}", owner="turntable_horn", kind="sb", length=6, head_r=2.2, head_h=1.2,
                               head=[round(8 * math.cos(math.radians(a)), 2), round(8 * math.sin(math.radians(a)), 2), round(HORN_TOP - 2.25, 2)],
                               axis=[0, 0, 1], hole="horn's middle holes (16 apart) → spacer pilots, from below"))
    # top cap with through holes (plate i), in place
    rx, ry = P["rod_x"], P["rod_y"]
    from model import box
    cap = box(-27, 27, -24, 20, P["rod_top"] - 6, P["rod_top"])
    from model import TOL
    for sx in (-1, 1):
        cap = cap.cut(cyl(sx * rx, ry, TOL["rod_press"] / 2, P["rod_top"] - 7, P["rod_top"] + 1)).cut(
            cyl(sx * 15, -21, TOL["n6_clear"] / 2, P["rod_top"] - 7, P["rod_top"] + 1))
    meshes.append(mesh("top_cap_through", cap.val(), "printed", "#2f72e0"))
    names["top_cap_through"] = "Top cap, rod holes through (plate i)"
    printed |= {"top_cap_through"}
    for s in screws:
        if s["owner"] == "top_cap":
            s["owner"] = "top_cap_through"
    # claw v2
    parts, info, tab_z = C.build()
    cols = {"gripper_frame_v2": ("printed", "#2f72e0"), "finger_L_v2": ("printed", "#2f72e0"), "finger_R_v2": ("printed", "#2f72e0"),
            "gripper_servo_SG90": ("bought", "#22346e")}
    for n, (k, c) in cols.items():
        meshes.append(mesh(n, parts[n][1].val(), k, c))
    names.update(gripper_frame_v2="Gripper frame v2 (plate j)", finger_L_v2="Left finger v2: spline socket (plate j)",
                 finger_R_v2="Right finger v2 (plate j)", gripper_servo_SG90="SG90 gripper servo")
    printed |= {"gripper_frame_v2", "finger_L_v2", "finger_R_v2"}
    hx_c = -C.PVX - C.M.MICRO_HOLES_X
    for k, hx in enumerate((hx_c - 13.75, hx_c + 13.75)):
        new_screws.append(dict(name=f"fs_t{k}", owner="gripper_servo_SG90", kind="sb", length=8, head_r=2.2, head_h=1.2,
                               head=[round(hx, 2), C.PVY, round(tab_z + 2.5, 2)], axis=[0, 0, -1], hole="SG90 tab → post pilot"))
    new_screws.append(dict(name="fs_c", owner="finger_L_v2", kind="M3", length=4, head_r=2.1, head_h=1.2,
                           head=[-C.PVX, C.PVY, C.CB[0] + 1.2], axis=[0, 0, 1], hole="SG90 centre screw from below, through the bottom plate's hole"))
    for s in new_screws:
        meshes.append(mesh(s["name"], screw_mesh(s), "screw", "#d4d8de"))
    screws += new_screws

    groups = dict(A["motion"]["groups"])
    groups.update(gripper_frame_v2="wrist", gripper_servo_SG90="wrist", finger_L_v2="finger_L", finger_R_v2="finger_R",
                  top_cap_through="turret", horn_spacer="turret", turntable_horn="turret", fs_c="finger_L", fs_t0="wrist", fs_t1="wrist")
    for k in range(4):
        groups[f"fs_h{k}"] = "turret"
    for s in screws:
        groups.setdefault(s["name"], groups.get(s["owner"], "fixed"))

    st = {s["n"]: s for s in A["steps"]}
    so = {s["title"]: s for s in O["steps"]}
    steps = []

    def step(title, new, show, how, screws_=(), glue=(), level="easy", dir_=(0, 0, 1), dist=40, hw=(), fit="", note="", badge=None, per=None):
        steps.append(dict(n=len(steps) + 1, title=title, new=list(new), show=sorted(set(show) | set(new) | set(screws_) | set(glue)),
                          dir=list(dir_) if dir_ else None, per_part_dir=per or {}, dist=dist, hw=[list(h) for h in hw],
                          badge=list(badge) if badge else None, note=note, screws=list(screws_), glue=list(glue), fit=fit, how=how,
                          glue_text="", level=level, callouts=[]))
    base = ["base", "bearing_6807"]
    step("Bearing into the base", ["bearing_6807"], ["base"], st[16]["how"], level="precise", fit=st[16]["fit"], note=st[16]["note"])
    base += ["turntable_servo_MG996R", "screw_00", "screw_01", "screw_02", "screw_03"]
    step("Turntable servo (no sanding)", ["turntable_servo_MG996R"], base, so["Turntable servo"]["how"] +
         " <b>Leave the 2 blocks as they are:</b> the spacer in step 4 makes up the 5 mm.",
         screws_=["screw_00", "screw_01", "screw_02", "screw_03"], dir_=(0, 0, -1), dist=60, hw=[[4, "#8-32 × ½″"]])
    base += ["ballast", "glue_00", "glue_01"]
    step("Weight + feet", ["ballast"], base, st[18]["how"], glue=st[18]["glue"], dir_=None, dist=0)
    step("Horn on the spline, choose the spacer", ["turntable_horn", "horn_spacer", "turret_plate"], base, level="precise",
         badge=["MG996R", "135°"], dir_=(0, 0, 1), dist=45,
         hw=[[3, "horn spacers from plate i: 6.2 / 7.2 / 8.2 mm (1 / 2 / 3 notches)"], [1, "turret plate (yours, bare)"]],
         note="Dry fit only: horn on the spline, a spacer on it, the bare turret plate on top",
         how="Servo at 135° (laptop panel). 1) Press your round horn onto the spline, no screw. 2) Lay the <b>7.2 mm spacer</b> (2 notches) "
             "on it. 3) Lower the bare turret plate so its hub goes into the bearing's inner ring, over the spacer. <b>The right "
             "spacer:</b> the plate presses the spacer onto the horn and the horn is fully down on the spline, <b>while the plate "
             "still turns freely</b> without rubbing the bearing. If it rubs the bearing, use the 6.2. If the horn isn't fully on, or "
             "there's a gap above the spacer, use the 8.2. Sand the chosen one on flat sandpaper to fine-tune. 4) Turn it by hand: "
             "the horn must not touch the servo blocks (trim its rim to Ø20 only if it does). 5) Lift everything off again: the "
             "horn just pulls off the spline.",
         fit="Your horn: Ø20.75, 2.25 mm disc + 3.10 mm hub, flat top. The spline sat ~7.2 mm below the bearing top, so the 7.2 should be "
             "close. Drawn here at 7.2.")
    turret = ["turret_plate", "horn_spacer", "turntable_horn", "fs_h0", "fs_h1", "fs_h2", "fs_h3"]
    step("Turret plate + spacer + horn (on the table)", ["horn_spacer", "turntable_horn"], ["turret_plate"], level="easy",
         screws_=["fs_h0", "fs_h1", "fs_h2", "fs_h3"], dir_=(0, 0, -1), dist=25,
         hw=[[1, "superglue or 5-minute epoxy"], [4, "servo-bag screws (MG996R bag)"]],
         note="Glue the chosen spacer under the plate, then screw the horn to it from below",
         how="Turret plate upside down on the table. 1) Glue the chosen spacer centred in the hub, flat top on the plate. 2) Lay the "
             "horn on it, flat face to the spacer. 3) Drive 4 servo-bag screws through the horn's <b>4 middle holes</b> (16 mm apart) "
             "into the spacer's pilots. Plate, spacer and horn are now one piece. No centre screw: the plate covers it, and the hub "
             "in the bearing holds it down.")
    col = list(turret)
    for n_ in (1, 2):
        s = st[n_]
        col_show = (["carriage_arm", "LM6UU_L1", "LM6UU_L2", "LM6UU_R1", "LM6UU_R2"] + (["lift_link", "screw_15"] if n_ == 2 else []))
        how = s["how"]
        if n_ == 2:
            how = ("<b>Pick the link first:</b> measure your MG90S single-arm horn, centre to its <b>last hole</b> (step R, row R12). 13 mm → "
                   "the link with 1 notch, 14 mm → 2 notches, 15 mm → 3 notches (all on plate i). " + how)
        step(s["title"] + (" (plate i carriage)" if n_ == 1 else ""), s["new"], col_show, how, screws_=s["screws"], level=s["level"],
             dir_=s["dir"], dist=s["dist"], hw=s["hw"], fit=s["fit"], note=s["note"], per=s["per_part_dir"])
    column = ["carriage_arm", "LM6UU_L1", "LM6UU_L2", "LM6UU_R1", "LM6UU_R2", "lift_link", "screw_15"]
    s = st[3]
    step(s["title"], s["new"], ["spine"] + column, s["how"], screws_=s["screws"], level=s["level"], dir_=s["dir"], dist=s["dist"], hw=s["hw"], fit=s["fit"], note=s["note"])
    column += ["spine", "lift_servo_MG90S", "screw_13", "screw_14"]
    s = st[4]
    step(s["title"], s["new"], column, s["how"], screws_=s["screws"], level=s["level"], dir_=s["dir"], dist=s["dist"], hw=s["hw"],
         fit=s["fit"] + " <b>LIFT_UP:</b> 102 for the 1-notch link, 98 for 2 notches, 94 for 3 notches.", note=s["note"], badge=s["badge"])
    column += ["lift_crank", "screw_16", "screw_17"]
    s = st[6]
    step(s["title"], s["new"], turret + column, s["how"], screws_=s["screws"], level=s["level"], dir_=s["dir"], dist=s["dist"], hw=s["hw"], fit=s["fit"], note=s["note"])
    column = turret + column + ["screw_09", "screw_11"]
    s = st[7]
    step(s["title"], s["new"], column, s["how"] + " <b>Uncut rods are fine:</b> the new top cap's holes go all the way through, so the rods "
         "can stick out of the top.", level=s["level"], dir_=s["dir"], dist=s["dist"], hw=s["hw"], fit=s["fit"], note=s["note"])
    column += ["rod_L", "rod_R"]
    s = st[8]
    step("Top cap (rod holes through)", ["top_cap_through"], column, s["how"], screws_=s["screws"], level=s["level"], dir_=s["dir"],
         dist=s["dist"], hw=s["hw"], fit="Press fit on the rods (holes print ~6.0); slide it down over the rods until it sits on the spine.", note=s["note"])
    column += ["top_cap_through", "screw_10", "screw_12"]
    # claw v2 on the table
    claw = ["gripper_frame_v2", "wrist_horn", "screw_21", "screw_22", "screw_23", "screw_24"]
    s = st[9]
    step("Claw v2: frame onto the wrist horn (on the table)", ["gripper_frame_v2", "wrist_horn"], claw, s["how"].replace("frame's", "frame v2's"),
         screws_=s["screws"], dir_=None, dist=25, hw=s["hw"], per=s["per_part_dir"], note="Same flange as before: the wrist horn bolts on the same way")
    step("Socket test, then both fingers in, open, meshed", ["finger_L_v2", "finger_R_v2"], claw, level="try", dir_=(0, 1, 0), dist=60,
         hw=[[3, "socket test rings from plate j (5.4 / 5.6 / 5.8)"]],
         note="Fingers go in BEFORE the servo: the spline drops into the left gear from above",
         how="1) <b>Socket test:</b> push the SG90's spline into the 3 test rings. The finger's socket is the 2-notch size: snug on the "
             "2-notch ring is right. Too tight: twist a 3/16″ bit by hand in the left finger's socket. Too loose: a drop of superglue goes "
             "in the socket at step 16. 2) Slide both fingers in between the plates from the front, <b>wide open</b> (pads apart), gears "
             "meshed so they open by the same angle. The left finger's socket goes under the round hole in the top plate.",
         fit="Deep 12-tooth gears (3.4 mm): they mesh easily. Turn one finger by hand; the other must follow without skipping.")
    claw += ["finger_L_v2", "finger_R_v2"]
    s = st[11]
    step("Right finger axle", ["axle_R"], claw, s["how"], level="try", dir_=s["dir"], dist=s["dist"], hw=s["hw"], fit=s["fit"],
         note=s["note"])
    claw += ["axle_R"]
    step("SG90 down into the left gear, both tabs screwed", ["gripper_servo_SG90"], claw, level="try", screws_=["fs_t0", "fs_t1"],
         badge=["SG90", "20° (open)"], dir_=(0, 0, 1), dist=35, hw=[[2, "servo-bag screws (SG90 bag)"]],
         note="Servo at its OPEN angle, fingers wide open: press the spline straight down into the socket",
         how="Set the SG90 to its open angle (laptop panel: 20°). Fingers wide open. Lower the servo through the top plate's window so the "
             "spline goes into the left gear's socket, and press it down until both tabs sit on the posts. Then <b>2 servo-bag screws, "
             "one in each tab</b>: this is what stops it pivoting away and the gears skipping.")
    claw += ["gripper_servo_SG90", "fs_t0", "fs_t1"]
    step("Centre screw from below", [], claw, level="easy", screws_=["fs_c"], dir_=None, dist=0, hw=[[1, "SG90 centre screw (bag)"]],
         note="Up through the bottom plate's hole, into the spline",
         how="Turn the claw over. Through the round hole in the bottom plate under the left finger, drive the SG90's small centre screw up "
             "through the finger into the spline. Its head sits in the recess. It clamps the finger onto the spline. Test: run open/close; "
             "both fingers must move together.")
    claw += ["fs_c"]
    s = st[13]
    step(s["title"], s["new"], column + column_tail(), s["how"], screws_=s["screws"], dir_=s["dir"], dist=s["dist"], hw=s["hw"], badge=s["badge"], note=s["note"])
    column += ["wrist_servo"] + s["screws"]
    s = st[14]
    claw_parts = ["gripper_frame_v2", "wrist_horn", "finger_L_v2", "finger_R_v2", "axle_R", "gripper_servo_SG90"]
    step("Claw v2 onto the wrist servo", claw_parts, column + claw, s["how"], dir_=s["dir"], dist=s["dist"], badge=s["badge"], note=s["note"])
    column += claw
    s = st[15]
    step(s["title"], s["new"], column, s["how"], glue=s["glue"], dir_=s["dir"], dist=s["dist"], hw=s["hw"], note=s["note"])
    column += ["can_bumper", "glue_bumper"]
    s = st[19]
    step("Column onto the turntable servo", [n for n in column if not n.startswith(("screw", "glue", "fs_"))], base + column, level="precise",
         dir_=(0, 0, 1), dist=60, badge=["MG996R", "135°"],
         note="The horn under the turret plate goes onto the spline; the hub into the bearing",
         how="Servo at 135°. Lower the whole column so the hub enters the bearing's inner ring and the horn (under the plate) meets the "
             "spline, column facing the can position. Press down evenly. With the spacer you chose in step 4, the plate floats just "
             "above the bearing and turns freely.", fit="Turn the column by hand ±90°: nothing rubs, the horn clears the servo blocks.")
    allp = base + column
    for k in (20, 21, 22):
        s = st[k]
        step(s["title"], s["new"], allp, s["how"], screws_=s["screws"], glue=s["glue"], level=s["level"], dir_=s["dir"], dist=s["dist"],
             hw=s["hw"], fit=s["fit"], note=s["note"])
        allp = allp + s["new"] + s["screws"] + s["glue"]

    data = dict(meshes=meshes, screws=screws, glue=A["glue"], steps=steps, printed=sorted(printed), names=names,
                screw_names=A["screw_names"], levels=A["levels"], while_waiting=[], final=True,
                title="★ Build now: your parts + plates i and j",
                motion=dict(A["motion"], groups=groups))
    json.dump(data, open(OUT, "w"), separators=(",", ":"))
    print(f"wrote viewer/data/final.json ({os.path.getsize(OUT) // 1024} KB), {len(steps)} steps")


def column_tail():
    return []


if __name__ == "__main__":
    main()
