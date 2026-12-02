"""Reprint of the parts that need accurate fits, with easier supports, walls-over-infill and faster speeds.

    python3.13 personal/backend/tools/make_reprint.py
      -> hardware/print_plates/reprint_1..3.3mf (+ .ini, .stl, .png)  open in PrusaSlicer (Ctrl+O, "Yes"), slice, print

RUN IT AGAIN AFTER `TOL` IN personal/backend/cad/model.py IS CORRECTED FROM THE TOLERANCE GAUGE (and after print_prep.py):
the STLs come from hardware/stl/, which carry the hole sizes.

Rules (docs/19_reprint_strategy.md, with sources):
  supports  organic ("tree"), from the build plate only, top contact Z distance 0.25 mm, 2 interface layers
  strength  more walls, less infill; nothing at 100 %: the fingers get 5 walls + 30 % gyroid (the teeth are all wall)
  speed     faster perimeters / infill within the stock hotend's PETG flow (8 mm3/s), cubic infill (faster than gyroid)
            where only stiffness matters, 0.28 mm layers on the big base (its pocket accuracy is in X-Y, set by TOL)
"""
import math
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "tools"))
import make_plate_files as F  # noqa: E402
import make_plate_inis as I  # noqa: E402
import print_economy as E  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "print_plates")
# easy-to-remove supports (docs/19; plus the "thin + hollow" guide: support lines ~half the normal width, sparse base,
# spaced interface): organic tree from the bed, 0.2 top / 0.2 bottom gap. Round 2 (after reprint_5's stringy, saggy
# underside): interface 0.7 -> 0.35 mm apart and top gap 0.25 -> 0.2 (flatter underside), support lines 0.25 -> 0.3
EASY_SUP = {"support_material": "1", "support_material_auto": "1", "support_material_buildplate_only": "1",
            "support_material_style": "organic", "support_material_contact_distance": "0.2",
            "support_material_bottom_contact_distance": "0.2", "support_material_interface_layers": "3",
            "support_material_bottom_interface_layers": "2", "support_material_interface_spacing": "0.35",
            "support_material_spacing": "2.5", "support_material_extrusion_width": "0.3",
            "support_material_xy_spacing": "60%", "support_material_threshold": "50"}
BRIM = {"brim_width": "3", "brim_separation": "0.3", "brim_type": "outer_only"}   # outer only, 0.3 gap: peels off
FAST = {"fan_always_on": "1",   # the spool says "Fan: ON": 30-50 % on every layer (was only on short layers), 100 % bridges
        "perimeter_speed": "50", "external_perimeter_speed": "35", "infill_speed": "80", "solid_infill_speed": "60",
        "top_solid_infill_speed": "40", "support_material_speed": "60", "gap_fill_speed": "35", "travel_speed": "150",
        "only_retract_when_crossing_perimeters": "1", "thick_bridges": "1"}
FAST_DRAFT = {**FAST, "perimeter_speed": "60", "external_perimeter_speed": "45", "infill_speed": "90"}   # 0.28 mm: keep the draft speeds

# (name, profile, plate settings, parts, why). The leading digit names the file (reprint_N).
# base, time-optimised (sliced 2026-11-24): 0.28 mm + 12 % cubic 7 h 22 -> 0.32 mm + lightning 10 % 5 h 45.
# 3 walls kept: at 2 the middle of the 3 mm walls would be left hollow by lightning infill (4 h 33 but weak walls).
# 0.32 mm = 80 % of the 0.4 nozzle (the max); the 8 mm3/s volumetric cap of the stock hotend is in the profile.
BASE_FAST = {"layer_height": "0.32", "support_material_extrusion_width": "0.38", "perimeters": "3",
             "fill_pattern": "lightning", "fill_density": "10%", "top_solid_layers": "3", "bottom_solid_layers": "3"}
PLATES = [   # round 2 (2026-11-24). Round 1 plates 1, 4, 5, 6, 7, 9: archive/reprint_2026-11-23/
    ("3  Base", "DRAFT",
     {**FAST_DRAFT, **EASY_SUP, **BASE_FAST},
     ["CA-101"],
     "time-optimised: 0.32 mm layers, lightning infill (only under top faces), 3 walls = the 3 mm walls print solid"),
    ("8  Gripper frame + right finger", "DETAIL",
     {**FAST, **EASY_SUP, "perimeters": "5", "top_solid_layers": "5", "bottom_solid_layers": "5", "fill_density": "30%",
      "fill_pattern": "gyroid", "external_perimeter_speed": "25", "perimeter_speed": "35"},
     ["CA-402", "CA-401"], "frame with the 16 mm horn opening (screwdriver reaches the horn screws) + right finger"),
    ("a  Carriage arm, on its side (stronger arm)", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-301", "CA-302"], "on its +X side: the arm's layers run along it; teardrop pockets (no support inside), side gussets"),
    ("b  Carriage arm + gripper frame + right finger, one go", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-301", "CA-402", "CA-401", "CA-302"], "a + 8 + lift link on one plate, all 0.2 mm; the claw parts keep their settings per part"),
    ("c  Base + carriage arm, one go (base at its own 0.32 mm layers)", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-101", "CA-301", "CA-302"], "3 + a (+ lift link) on one plate: the carriage at 0.2 mm (its holes), the base keeps its fast settings per part"),
    ("d  Base + carriage arm + gripper frame, one go", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-101", "CA-301", "CA-401", "CA-302"], "c + the gripper frame + the new lift link (14 mm crank); old right finger reused"),
    ("e  Base + carriage arm + gripper frame + right finger, one go", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-101", "CA-301", "CA-401", "CA-302", "CA-402"], "d + a new right finger"),
    ("f  Carriage arm + gripper frame + lift link (the base is reused: sand its 2 servo blocks)", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-301", "CA-401", "CA-302"], "everything that must be reprinted, nothing that can be reused"),
    ("g  Carriage arm + lift link + horn spacer: the Fixed build from your original parts", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-301", "CA-302", "CA-104"], "only what can't be fixed by hand: the snapped carriage, the new lift link (14 mm crank horn), "
     "the 5 mm horn spacer (old base: no sanding). Base, turret plate, spine, top cap, gripper frame, fingers: reused"),
    ("h  g + gripper frame", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-301", "CA-401", "CA-302", "CA-104"], "g + a new gripper frame, if the old claw is already built (instead of opening its horn hole)"),
    ("i  FINAL one run: carriage arm + top cap (rods through) + 3 lift links + 3 horn spacers", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-301", "CA-204", "CA-303", "CA-304", "CA-305", "CA-105", "CA-106", "CA-107"],
     "the Fixed build from the original parts (2026-11-28 measurements); per-part settings: carriage strong, the rest light"),
    ("j  Claw v2: frame + both fingers (deep gears, SG90 straight into the left gear) + socket test rings", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "20%", "fill_pattern": "grid"},
     ["CA-411", "CA-412", "CA-413", "CA-914"], "the improvised claw done properly: servo on both tabs, no horn, 12-tooth gears 3.4 mm deep"),
    ("k  Turret plate with the horn spacer built in (CA-205)", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "15%", "fill_pattern": "cubic", "top_solid_layers": "4", "bottom_solid_layers": "3"},
     ["CA-205"], "CA-201 + a 9.54 mm boss inside the hub (2026-11-29 measurements): the horn screws straight to the plate"),
    ("l  Horn spacer 9.54 mm (the boss of plate k on its own: keep your turret plate)", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "25%", "fill_pattern": "grid"},
     ["CA-108"], "Ø24.8 x 7.4 in the hub + Ø20.4 x 2.14 step (clears the old servo blocks); 4 recessed holes at 16 mm: horn screws from the top, heads below the surface"),
    ("m  Claw v3 (horn in the left gear) + turret plate with the horn boss", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-205", "CA-421", "CA-423", "CA-412"], "everything for the claw and the turret base in one run"),
    ("n  Left finger v3 + turret plate with the horn boss (if plate j is printed: snip the frame's front strip)", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-205", "CA-423"], "only the 2 new parts"),
    ("o  Left finger v4 (single-arm horn, whole) + turret plate with the horn boss", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-205", "CA-424"], "replaces n: the SG90 single-arm horn goes in uncut"),
    ("p  Left finger v4 alone", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "20%", "fill_pattern": "gyroid"},
     ["CA-424"], "if the turret plate is sorted another way (plate l spacer)"),
    ("q  Whole claw v4 (frame v3 + both fingers) + turret plate with the horn boss", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-205", "CA-421", "CA-424", "CA-412"], "everything for the claw and the turret base in one run"),
    ("r  Whole claw v4: frame v3 + both fingers", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-421", "CA-424", "CA-412"], "the claw only (turret plate done another way)"),
    ("s  EVERYTHING left, one run: carriage, top cap (rods through), 3 lift links, turret plate with the horn boss, whole claw v4", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-301", "CA-205", "CA-421", "CA-424", "CA-412", "CA-204", "CA-303", "CA-304", "CA-305"],
     "plate i (without the spacers: the turret plate has the boss) + plate q"),
    ("t  Everything left EXCEPT the carriage: top cap, 3 lift links, turret plate with the horn boss, whole claw v4", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "15%", "fill_pattern": "cubic"},
     ["CA-205", "CA-421", "CA-424", "CA-412", "CA-204", "CA-303", "CA-304", "CA-305"],
     "plate s without the carriage arm (if the new one is already printed, or the old one is repaired)"),
    ("u  Gripper frame v4 alone (tab posts on solid ribs: no support under them)", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "3", "fill_density": "20%", "fill_pattern": "cubic"},
     ["CA-425"], "replaces frame v3 (CA-421) if its outer tab post snapped while removing the support"),
    ("v  Replacements: gripper frame (strong outer post) + spine (stiff lift-servo bracket)", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "25%", "fill_pattern": "gyroid"},
     ["CA-426", "CA-202"], "the two parts that broke / bent (2026-11-30), redesigned; 4 walls for the screw posts"),
    ("w  Test-day spare kit: gripper frame, spine, both fingers, lift link", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "4", "fill_density": "25%", "fill_pattern": "gyroid"},
     ["CA-426", "CA-202", "CA-412", "CA-424", "CA-304"], "one box of spares for the demo: everything that can break or wear"),
    ("x  Spare carriage arm (it snapped once)", "STANDARD",
     {**FAST, **EASY_SUP, "perimeters": "5", "fill_density": "30%", "fill_pattern": "gyroid"},
     ["CA-301"], "strong settings, printed on its side"),
    ("2  Whole claw: gripper frame + both fingers", "DETAIL",
     {**FAST, **EASY_SUP, "perimeters": "5", "top_solid_layers": "5", "bottom_solid_layers": "5", "fill_density": "30%",
      "fill_pattern": "gyroid", "external_perimeter_speed": "25", "perimeter_speed": "35"},
     ["CA-402", "CA-403", "CA-401"], "only if the left finger is printed again too"),
]
PER_PART = {"CA-301_carriage_arm": {"perimeters": "5", "fill_density": "30%", "fill_pattern": "gyroid"},   # the arm snapped: more walls
            "CA-302_lift_link": {"perimeters": "3", "fill_density": "0%", **BRIM},       # tiny: walls fill it
            "CA-204_top_cap_through": {"layer_height": "0.28", "perimeters": "3", "fill_density": "10%", "fill_pattern": "grid",
                                       "top_solid_layers": "3", "bottom_solid_layers": "3"},        # just holds the rods: fast
            **{f"CA-30{k}_lift_link_r{r}": {"perimeters": "3", "fill_density": "0%", **BRIM} for k, r in ((3, 13), (4, 14), (5, 15))},
            **{f"CA-10{k}_horn_spacer_{t}mm": {"perimeters": "3", "fill_density": "20%", "fill_pattern": "grid",
                                               "top_solid_layers": "4", "bottom_solid_layers": "4"} for k, t in ((5, "6.2"), (6, "7.2"), (7, "8.2"))},
            **{n: {"perimeters": "3", "fill_density": "20%", "fill_pattern": "gyroid", "external_perimeter_speed": "30",
                   "perimeter_speed": "45", "support_material": "0"} for n in ("CA-412_finger_R_v2", "CA-413_finger_L_v2")},   # flat, no supports; teeth: slower outer wall
            "CA-411_gripper_frame_v2": {"perimeters": "3", "fill_density": "20%"},
            "CA-421_gripper_frame_v3": {"perimeters": "3", "fill_density": "20%"},
            "CA-425_gripper_frame_v4": {"perimeters": "3", "fill_density": "20%"},
            "CA-426_gripper_frame_strong": {"perimeters": "4", "fill_density": "30%", "fill_pattern": "gyroid"},
            "CA-202_spine": {"perimeters": "4", "fill_density": "30%", "fill_pattern": "gyroid"},
            "CA-424_finger_L_v4": {"perimeters": "3", "fill_density": "20%", "fill_pattern": "gyroid", "external_perimeter_speed": "30",
                                   "perimeter_speed": "45", "support_material": "0"},
            "CA-423_finger_L_v3": {"perimeters": "3", "fill_density": "20%", "fill_pattern": "gyroid", "external_perimeter_speed": "30",
                                   "perimeter_speed": "45", "support_material": "0"},
            "CA-914_spline_socket_test": {"perimeters": "3", "fill_density": "100%"},
            "CA-104_horn_spacer": {"perimeters": "3", "fill_density": "40%", "fill_pattern": "gyroid"},   # small disc, takes 4 screws
            "CA-101_base": {**BASE_FAST, "external_perimeter_speed": "45", "perimeter_speed": "60", "infill_speed": "90"},
            "CA-402_finger_R": {"perimeters": "5", "top_solid_layers": "5", "bottom_solid_layers": "5", "fill_density": "30%",
                                "fill_pattern": "gyroid", "external_perimeter_speed": "25", "perimeter_speed": "35"},
            "CA-401_gripper_frame": {"perimeters": "4", "fill_density": "20%", "external_perimeter_speed": "35", "perimeter_speed": "50"},   # no gear teeth: normal speed
            "CA-403_finger_L": {"perimeters": "5", "top_solid_layers": "5", "bottom_solid_layers": "5", "fill_density": "30%",
                                "fill_pattern": "gyroid", "external_perimeter_speed": "25", "perimeter_speed": "35"}}


def stability():
    """Every reprint part, every way it can lie on the bed: contact area, height, tip ratio. The orientation used is
    print_prep's choice (stable footprint first, then press fits vertical, then least overhang). Parts that sit on a
    small area or stand tall for their footprint get a 5 mm brim. Writes hardware/print_plates/STABILITY.md."""
    sys.path.insert(0, os.path.join(ROOT, "personal", "backend", "cad"))
    import drawings as D
    import model as M
    import print_prep as PP
    import csv
    chosen = {r["part_no"]: r["bed_face"] for r in csv.DictReader(open(os.path.join(ROOT, "hardware", "print", "print_table.csv")))}
    parts = {p["name"]: p for p in M.build_parts()}
    pn_of = {v[0]: k for k, v in D.PN.items()}
    lines = ["# Bed stability of the reprint parts", "",
             "Contact = flat area touching the bed. Tip ratio = height / √contact (above ~2.5 a part can rock or get knocked",
             "over by the nozzle). Overhang = flat area printed in the air (needs support). The chosen side is the one in the STL.", ""]
    brims = {}
    for _, _, _, pns, _ in PLATES:
        for pn in pns:
            if pn not in pn_of:                               # parts made outside the main model (CA-104 horn spacer)
                continue
            nm = pn_of[pn]
            lines += [f"## {pn} {D.PN[nm][1]}", "", "| Side on the bed | Contact (mm²) | Height (mm) | Tip ratio | Overhang (mm²) | Press fits vertical | |",
                      "|---|---:|---:|---:|---:|---|---|"]
            for label, rot in PP.CANDIDATES.items():
                e = PP.evaluate(PP.orient(parts[nm]["shape"].val(), rot), nm)
                tip = e["h"] / math.sqrt(max(e["contact"], 1))
                use = label == chosen.get(pn)
                lines.append(f"| {label} | {e['contact']:.0f} | {e['h']:.0f} | {tip:.1f} | {e['overhang']:.0f} | {e['press_v']} of {e['press_all']} | {'**used**' if use else ''} |")
                if use and (e["contact"] < 300 or tip > 2.5):
                    brims[f"{pn}_{nm}"] = f"contact {e['contact']:.0f} mm², tip {tip:.1f}"
            lines.append("")
    lines += ["## Brims added", ""] + ([f"- {k}: {v} → 3 mm brim (0.3 mm gap)" for k, v in brims.items()] or ["- none needed"]) + [""]
    open(os.path.join(OUT, "STABILITY.md"), "w").write("\n".join(lines))
    return brims


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f != "README.md":
            os.remove(os.path.join(OUT, f))
    brims = stability()
    per_part = {k: dict(v) for k, v in PER_PART.items()}
    for k in brims:
        per_part.setdefault(k, {}).update(BRIM)
    I.main(PLATES, OUT)
    F.main((), OUT, PLATES, OUT, per_part)
    for name, prof, over, pns, why in PLATES:
        n = name[0]
        for ext in ("3mf", "ini", "stl"):
            src = os.path.join(OUT, f"plate_{n}.{ext}")
            if os.path.exists(src):
                shutil.move(src, os.path.join(OUT, f"reprint_{n}.{ext}"))
        E.render([(t, E.COLOURS[i % len(E.COLOURS)]) for i, t in enumerate(E.plate_layout(pns))],
                 os.path.join(OUT, f"reprint_{n}.png"), bed=E.PL.BED)
    print("wrote hardware/print_plates/")


if __name__ == "__main__":
    main()
