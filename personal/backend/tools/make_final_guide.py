"""Tab "★ Build now": the robot exactly as it will be after printing plates i + j, step by step.

    python3.13 personal/backend/tools/make_final_guide.py  ->  web/data/final.json  (web/assembly.html?data=final)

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

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "cad"))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
import claw_v2 as C  # noqa: E402
import claw_v3 as C3  # noqa: E402
import claw_v4 as C4  # noqa: E402
import frame_v4 as F4  # noqa: E402

CRANK_HOW = ("1) A servo-bag screw through the link's small hole into the horn's <b>17.4 mm hole</b>. 2) Press the horn onto the spline "
              "pointing toward the rods, <b>~20° below horizontal</b> (nearest tooth; one tooth higher if unsure), then the centre screw. "
              "3) After the rods (step 10), check it with the carriage resting at the bottom: the link should stand nearly vertical; re-seat "
              "the horn a tooth if not. Down / Up are found later in the control panel (the Lift test tab has the details).")
import make_plate_k as K  # noqa: E402
import make_plate_i as PI  # noqa: E402
from model import P, cyl, cyl_dir  # noqa: E402

A = json.load(open(os.path.join(ROOT, "web", "data", "assembly.json")))
O = json.load(open(os.path.join(ROOT, "web", "data", "original.json")))
OUT = os.path.join(ROOT, "web", "data", "final.json")

GONE_A = {"turret_plate", "gripper_frame", "finger_L", "finger_R", "gripper_horn", "gripper_servo_SG90", "top_cap", "base",
          "turntable_servo_MG996R", "turntable_horn", "screw_26", "screw_27", "screw_28", "screw_29",
          "screw_00", "screw_01", "screw_02", "screw_03", "screw_05", "screw_06", "screw_07", "screw_08"}
FROM_O = {"base", "turntable_servo_MG996R", "screw_00", "screw_01", "screw_02", "screw_03"}
HORN_TOP = K.SEAT_Z - K.BOSS_H                        # the horn's top on the turret plate's boss (CA-205, plate n / m)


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

    # turret plate with the horn boss (CA-205) + the horn (measured: 2.25 disc Ø20.75 + 3.10 hub below) on it
    horn = cyl(0, 0, 20.75 / 2, HORN_TOP - 2.25, HORN_TOP).union(cyl(0, 0, 4.5, HORN_TOP - 2.25 - 3.10, HORN_TOP - 2.25))
    for a in (0, 90, 180, 270):
        horn = horn.cut(cyl(8 * math.cos(math.radians(a)), 8 * math.sin(math.radians(a)), 0.8, 30, 60))
    meshes += [mesh("turntable_horn", horn.val(), "bought", "#f4f4f4"), mesh("turret_plate", K.build()[0].val(), "printed", "#2f72e0")]
    names.update(turntable_horn="MG996R round horn (yours, Ø20.75)", turret_plate="Turret plate with the horn boss (plate n / m)")
    printed |= {"turret_plate"}
    new_screws = []
    for k, a in enumerate((0, 90, 180, 270)):
        new_screws.append(dict(name=f"fs_h{k}", owner="turntable_horn", kind="sb", length=6, head_r=2.2, head_h=1.2,
                               head=[round(8 * math.cos(math.radians(a)), 2), round(8 * math.sin(math.radians(a)), 2), round(HORN_TOP - 2.25, 2)],
                               axis=[0, 0, 1], hole="horn's middle holes (16 apart) → the boss's pilots, from below"))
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
    # claw v4: servo -> finger -> horn (single-arm, whole)
    parts, info, tab_z = F4.build()                       # claw v4 + gripper frame v4 (plate u: tab posts on ribs)
    cols = {"gripper_frame_v2": ("printed", "#2f72e0"), "finger_L_v2": ("printed", "#2f72e0"), "finger_R_v2": ("printed", "#2f72e0"),
            "gripper_servo_SG90": ("bought", "#22346e"), "gripper_horn": ("bought", "#f4f4f4")}
    for n, (k, c) in cols.items():
        meshes.append(mesh(n, parts[n][1].val(), k, c))
    names.update(gripper_frame_v2="Gripper frame v4 (plate u: tab posts on solid ribs)",
                 finger_L_v2="Left finger v4: single-arm horn pocket (plate o / p)", finger_R_v2="Right finger (plate j / m)",
                 gripper_servo_SG90="SG90 gripper servo", gripper_horn="SG90 single-arm horn (whole)")
    printed |= {"gripper_frame_v2", "finger_L_v2", "finger_R_v2"}
    hx_c = -C.PVX - C.M.MICRO_HOLES_X
    for k, hx in enumerate((hx_c - 13.75, hx_c + 13.75)):
        new_screws.append(dict(name=f"fs_t{k}", owner="gripper_servo_SG90", kind="sb", length=8, head_r=2.2, head_h=1.2,
                               head=[round(hx, 2), C.PVY, round(tab_z + 2.5, 2)], axis=[0, 0, -1], hole="SG90 tab → post pilot"))
    new_screws.append(dict(name="fs_c", owner="finger_L_v2", kind="M3", length=4, head_r=2.1, head_h=1.2,
                           head=[-C.PVX, C.PVY, C4.H_Z0], axis=[0, 0, 1], hole="SG90 centre screw from below, through the horn into the spline"))
    for s in new_screws:
        meshes.append(mesh(s["name"], screw_mesh(s), "screw", "#d4d8de"))
    screws += new_screws

    groups = dict(A["motion"]["groups"])
    groups.update(gripper_frame_v2="wrist", gripper_servo_SG90="wrist", finger_L_v2="finger_L", finger_R_v2="finger_R",
                  top_cap_through="turret", turntable_horn="turret", gripper_horn="finger_L", fs_c="finger_L", fs_t0="wrist", fs_t1="wrist")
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
         " <b>Leave the 2 blocks as they are:</b> the turret plate's boss makes up the gap.",
         screws_=["screw_00", "screw_01", "screw_02", "screw_03"], dir_=(0, 0, -1), dist=60, hw=[[4, "#8-32 × ½″"]])
    base += ["ballast", "glue_00", "glue_01"]
    step("Weight + feet", ["ballast"], base, st[18]["how"], glue=st[18]["glue"], dir_=None, dist=0)
    turret = ["turret_plate", "turntable_horn", "fs_h0", "fs_h1", "fs_h2", "fs_h3"]
    step("Horn onto the turret plate's boss (on the table)", ["turntable_horn"], ["turret_plate"], level="easy",
         screws_=["fs_h0", "fs_h1", "fs_h2", "fs_h3"], dir_=(0, 0, -1), dist=25, hw=[[4, "servo-bag screws (MG996R bag)"]],
         note="4 screws from below through the horn's middle holes into the boss",
         how="Turret plate (plate n / m) upside down on the table. Lay your round horn on the boss in the hub, flat face down. Drive 4 "
             "servo-bag screws through the horn's <b>4 middle holes</b> (16 mm apart, on the straight lines) into the boss's pilots. No "
             "spacer, no glue: the boss is exactly your measured 9.54 mm (7.6 horn depth + 1.94 seat height).",
         fit="Pilots tight from the first layers: twist a 1/16″ bit through by hand first.")
    col = list(turret)
    for n_ in (1, 2):
        s = st[n_]
        col_show = (["carriage_arm", "LM6UU_L1", "LM6UU_L2", "LM6UU_R1", "LM6UU_R2"] + (["lift_link", "screw_15"] if n_ == 2 else []))
        how = s["how"]
        if n_ == 2:
            how = ("<b>Link:</b> your horn's hole is <b>17.4 mm</b> from the centre (measured): use the <b>2-notch link (CA-304)</b>; "
                   "the 1- and 3-notch links also work with the horn at 16° / 24°. " + how)
        step(s["title"] + (" (plate i carriage)" if n_ == 1 else ""), s["new"], col_show, how, screws_=s["screws"], level=s["level"],
             dir_=s["dir"], dist=s["dist"], hw=s["hw"], fit=s["fit"], note=s["note"], per=s["per_part_dir"])
    column = ["carriage_arm", "LM6UU_L1", "LM6UU_L2", "LM6UU_R1", "LM6UU_R2", "lift_link", "screw_15"]
    s = st[3]
    step(s["title"], s["new"], ["spine"] + column, s["how"], screws_=s["screws"], level=s["level"], dir_=s["dir"], dist=s["dist"], hw=s["hw"], fit=s["fit"], note=s["note"])
    column += ["spine", "lift_servo_MG90S", "screw_13", "screw_14"]
    s = st[4]
    step(s["title"], s["new"], column, CRANK_HOW, screws_=s["screws"], level=s["level"], dir_=s["dir"], dist=s["dist"], hw=s["hw"],
         fit="<b>The link must turn on the crank screw</b> (open the link's small hole to 3/32″ so the screw bites the horn only). "
             "With your <b>17.4 mm</b> hole the horn sits <b>~20° below horizontal</b> with the carriage at the bottom (CA-304), the link "
             "nearly vertical. <b>10 mm of lift ≈ 34° of servo swing</b>; the knee locks at ~51° below, so never a tooth lower than 20°.",
         note="Link's free end onto the horn's 17.4 mm hole FIRST, then the horn onto the spline ~20° below horizontal + centre screw",
         badge=["MG90S lift", "60 → carriage resting at the bottom, horn ~20° below horizontal (bigger numbers lift; 10 mm ≈ 94)"])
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
    step("Claw: frame onto the wrist horn (on the table)", ["gripper_frame_v2", "wrist_horn"], claw, s["how"],
         screws_=s["screws"], dir_=None, dist=25, hw=s["hw"], per=s["per_part_dir"], note="Same flange as before: the wrist horn bolts on the same way")
    unit = ["finger_L_v2", "gripper_horn", "gripper_servo_SG90", "fs_c"]
    step("Servo + left finger + horn (on the table)", ["gripper_horn", "finger_L_v2", "gripper_servo_SG90"], ["fs_c"], level="try",
         screws_=["fs_c"], badge=["SG90 gripper", "20 → fingers wide open (bigger numbers close; pads on the can ≈ 95)"], dir_=(0, 0, 1), dist=30, hw=[[1, "SG90 single-arm horn (whole, not cut)"], [1, "SG90 centre screw (bag)"]],
         note="Servo → finger → horn: the horn in the finger's pocket grips the spline with its own teeth",
         how="1) Take the SG90's <b>single-arm horn</b>, whole: no cutting. 2) Press it into the pocket in the left finger's underside, "
             "hub pointing up into the hole, arm along the pocket (it points forward and outward, away from the right finger). 3) SG90 at its open angle (20°). Push its spline "
             "down through the finger's top into the horn's hub, with the finger pointing to its <b>wide-open</b> position. 4) Drive the "
             "centre screw up from below through the horn into the spline. Servo, finger and horn are now one unit.",
         fit="The arms carry the torque in the pocket; the centre screw holds it all on. Loose: a wrap of tape round the arms. Won't go in: "
             "file the pocket's sides. Pocket drawn from your horn: hub Ø7.0, arm 5.3 → 4.24 wide, 16.15 long, 1.4 thick.")
    step("Slide the unit into the frame, both tabs screwed", ["finger_L_v2", "gripper_horn", "gripper_servo_SG90"], claw, level="try",
         screws_=["fs_t0", "fs_t1"], dir_=(0, 1, 0), dist=45, hw=[[2, "servo-bag screws (SG90 bag)"]],
         note="From the front: the finger between the plates, the servo over the posts",
         how="Slide the unit in from the front: the finger goes between the plates, the servo's body through the top plate's open window, "
             "its tabs onto the 2 ribbed posts (frame v4, plate u). (Frame v3 works too; plate j's frame: snip the thin strip in front of the "
             "servo window first.) Then <b>one servo-bag screw in each tab</b>, so it can't pivot away.")
    claw += unit + ["fs_t0", "fs_t1"]
    step("Right finger in, meshed, open", ["finger_R_v2"], claw, level="try", dir_=(0, 1, 0), dist=60,
         note="Slide it in from the front; it rolls into mesh with the left gear",
         how="With the left finger wide open, slide the right finger in between the plates from the front. Its gear rolls into mesh; "
             "both fingers should open by the same angle.", fit="Deep 12-tooth gears (3.4 mm): turn the servo horn side by hand, the "
             "right finger must follow without skipping.")
    claw += ["finger_R_v2"]
    s = st[11]
    step("Right finger axle", ["axle_R"], claw, s["how"], level="try", dir_=s["dir"], dist=s["dist"], hw=s["hw"], fit=s["fit"], note=s["note"])
    claw += ["axle_R"]
    s = st[13]
    step(s["title"], s["new"], column + column_tail(), s["how"], screws_=s["screws"], dir_=s["dir"], dist=s["dist"], hw=s["hw"], badge=["MG90S wrist", "0 → can upright (measured; flipped = 169)"], note=s["note"])
    column += ["wrist_servo"] + s["screws"]
    s = st[14]
    claw_parts = ["gripper_frame_v2", "wrist_horn", "finger_L_v2", "finger_R_v2", "axle_R", "gripper_servo_SG90", "gripper_horn"]
    step("Claw v4 onto the wrist servo", claw_parts, column + claw, s["how"], dir_=s["dir"], dist=s["dist"], badge=["MG90S wrist", "0 → can upright (measured; flipped = 169)"], note=s["note"])
    column += claw
    s = st[15]
    step(s["title"], s["new"], column, s["how"], glue=s["glue"], dir_=s["dir"], dist=s["dist"], hw=s["hw"], note=s["note"])
    column += ["can_bumper", "glue_bumper"]
    s = st[19]
    step("Column onto the turntable servo", [n for n in column if not n.startswith(("screw", "glue", "fs_"))], base + column, level="precise",
         dir_=(0, 0, 1), dist=60, badge=["MG996R turntable", "180 → arm over the start spot (measured; target = 87)"],
         note="The horn under the turret plate goes onto the spline; the hub into the bearing",
         how="Servo at 180 (your measured start). Lower the whole column so the hub enters the bearing's inner ring and the horn (under the plate) meets the "
             "spline, column facing the can position. Press down evenly. With the boss at your measured 9.54 mm, the plate floats "
             "just above the bearing and turns freely.", fit="Turn the column by hand ±90°: nothing rubs, the horn clears the servo blocks.")
    allp = base + column
    for k in (20, 21, 22):
        s = st[k]
        step(s["title"], s["new"], allp, s["how"], screws_=s["screws"], glue=s["glue"], level=s["level"], dir_=s["dir"], dist=s["dist"],
             hw=s["hw"], fit=s["fit"], note=s["note"])
        allp = allp + s["new"] + s["screws"] + s["glue"]

    data = dict(meshes=meshes, screws=screws, glue=A["glue"], steps=steps, printed=sorted(printed), names=names,
                screw_names=A["screw_names"], levels=A["levels"], while_waiting=[], final=True,
                title="★ Build now: your parts + plates i and o",
                motion=dict(A["motion"], groups=groups))
    json.dump(data, open(OUT, "w"), separators=(",", ":"))
    print(f"wrote web/data/final.json ({os.path.getsize(OUT) // 1024} KB), {len(steps)} steps")


def column_tail():
    return []


if __name__ == "__main__":
    main()
