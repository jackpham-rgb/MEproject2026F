# Reprint: the parts with fits that matter

**Hole sizes corrected from the measurements of 2026-11-23** (docs/17: holes printed ~1.05 mm small). Print these
with the settings inside the 3MF: the correction is only right for the same layer height, speeds and temperatures.

| File | Parts | Time | PETG | When |
|---|---|---|---|---|
| `reprint_3.3mf` | **base**, time-optimised: 0.32 mm layers, lightning infill, 3 walls | 5 h 45 | ~113 g | (was 7 h 40) |
| `reprint_a.3mf` | **carriage arm, on its side** (stronger arm, side gussets, teardrop pockets: no support inside; the link's pivot boss notched so the upper bearing goes in) | 5 h 09 | ~52 g | the old one snapped at the arm |
| `reprint_8.3mf` | **gripper frame + right finger** (frame: 16 mm horn opening, unused plate wings cut off: −27 % plastic) | 4 h 05 | ~30 g | goes with the new left finger you printed |
| `reprint_b.3mf` | a + 8 on one plate | 9 h 20 | ~81 g | only if a 10 h window; PrusaSlicer's command line crashed AFTER slicing it once: if your slicer crashes, print a and 8 separately |
| `reprint_c.3mf` | **base + carriage arm** on one plate (base keeps 0.32 mm layers, carriage 0.2 mm) | 10 h 50 | ~164 g | only with an 11 h window: same time as 3 + a apart |
| **`reprint_t.3mf`** | Plate s **without the carriage arm** (if the new carriage is already printed or the old one is repaired): top cap (rods through), 3 lift links, turret plate with the horn boss, whole claw v4 | **7 h 35** | | if you already have a good carriage |
| **`reprint_u.3mf`** | **Gripper frame v4 alone**: frame v3 with both servo-tab posts grown into solid ribs from the print bed (no support under them, outer strip ~12x stiffer). Same fingers, servo and screws | **1 h 52** | | if frame v3's outer tab post snapped removing the support |
| **`reprint_s.3mf`** | **EVERYTHING still to print, one run**: carriage arm (strong), top cap with the rod holes through, 3 lift links (13 / 14 / 15 mm: keep the one that matches R12), turret plate with the horn boss, gripper frame v3, right finger, left finger v4 (single-arm horn whole). Per-part settings kept (carriage 5 walls 30 %, top cap 0.28 mm, fingers flat without supports) | **12 h 38** | | **the one-run plate (≤ 13 h)** |
| **`reprint_q.3mf`** | **Whole claw v4 + turret plate**: gripper frame v3 (servo window open to the front, both tabs on posts), right finger, left finger v4 (single-arm horn whole), turret plate with the horn boss | **6 h 52** | | everything new, one run |
| **`reprint_r.3mf`** | **Whole claw v4 only**: frame v3 + both fingers | **3 h 49** | | if the turret plate is done another way |
| **`reprint_o.3mf`** | **Left finger v4 + turret plate with the horn boss** (2026-11-29 horn measurements): the SG90 **single-arm horn goes in whole** (hub Ø7, arm 5.3 → 4.24 wide, 16.15 long, 1.4 thick) in a pocket pointing away from the right gear, so the meshing teeth stay whole; spline grips 3 mm of its hub. Plate j's frame with its front strip snipped (or frame v3) and right finger | **4 h 06** | | **print this** |
| `reprint_p.3mf` | Left finger v4 alone | 1 h 02 | | if the turret plate is done another way |
| `reprint_n.3mf` | **Left finger v3 + turret plate with the horn boss** (if plate j is already printed). Claw v3 = servo → finger → horn: the SG90's double-arm horn (arms cut to 5.8 mm from the centre) sits in a pocket in the left gear's underside and grips the spline with its own teeth (v2's printed socket couldn't). Snip plate j's frame's thin front strip in front of the servo window so the servo + finger slide in assembled | 4 h 05 | | superseded by o (double-arm horn, cut) |
| `reprint_m.3mf` | Claw v3 complete (frame v3 with the servo window open to the front, left finger v3, right finger) + the turret plate with the horn boss | 6 h 51 | | everything in one run |
| **`reprint_l.3mf`** | **Horn spacer 9.54 mm on its own** (plate k's boss, for the turret plate you already have): Ø24.8 in the hub + Ø20.4 step at the bottom (clears the old servo blocks). Horn screws go in **from the top**: 4 clearance holes at 16 mm with Ø5 bores, so the heads sit **below the surface** (3 mm above the horn: servo-bag screws reach) and the top stays flat against the plate. 4 pilots on the diagonals from the top for optional #2 × 3/8″ screws through the plate's holes. No glue | **~33 min** | ~4 g | **quick fix: print this instead of k** |
| **`reprint_k.3mf`** | **Turret plate with the horn spacer built in** (CA-205, 2026-11-29 measurements): CA-201 unchanged (spine + rod holes, hub fit in the bearing) + a solid boss 9.54 mm tall (7.6 horn depth + 1.94 seat height) inside the hub: Ø24.8 in the recess, Ø20.4 for its last 2.1 mm (clears the old base's servo blocks by 0.5 mm), 4 pilots on the horn's middle holes (16 mm, straight lines), blind from below: the horn screws straight to the plate. Replaces the separate spacer + glue. Checked against the base as printed: no overlap | **2 h 59** | ~35 g | if you'd rather not glue a spacer |
| **`reprint_j.3mf`** | **Claw v2** (from the improvised claw, 2026-11-28): gripper frame (SG90 lowered, held on **both tabs**, window for its body, screwdriver hole for its centre screw) + both fingers with **12-tooth deep gears** (m 1.35, 25°, 3.4 mm deep: keep meshing with up to ~2 mm of play) — the left one with a **spline socket**: the SG90 drives it directly, no horn, clamped by its centre screw from below — + 3 socket test rings (5.4 / 5.6 / 5.8, 1/2/3 notches). Fingers print flat, no supports. Checked: mesh 0–75°, no collisions, servo fit | **4 h 00** | ~45 g | after plate i |
| **`reprint_i.3mf`** | **FINAL, one run (2026-11-28 measurements):** carriage arm (strong: 5 walls, 30 % gyroid) + top cap with the rod holes **through** (uncut rods pass; 0.28 mm, 10 % infill) + **3 lift links** for a horn last hole at 13 / 14 / 15 mm (1 / 2 / 3 notches; LIFT_UP 102 / 98 / 94) + **3 horn spacers** 6.2 / 7.2 / 8.2 mm (1 / 2 / 3 notches on the rim; glue the one that lets the turret plate float level under the plate, horn screwed to it from below through its 4 middle holes) | **6 h 46** | ~70 g | **print this** |
| `reprint_g.3mf` | **carriage arm + lift link + 5 mm horn spacer: the Fixed build from your original parts.** Only what can't be fixed by hand: the snapped carriage, the new lift link (14 mm crank horn), the spacer (old base: no sanding). Reused: base, turret plate, spine, top cap, gripper frame (open its horn hole to 16 mm by hand, loose on the table), both fingers | 5 h 27 | ~55 g | superseded by i |
| `reprint_h.3mf` | g + a new gripper frame (if the old claw is already built: no hole to open, no taking it apart) | 7 h 13 | ~68 g | 1 run, if you'd rather not touch the old frame |
| `reprint_f.3mf` | **carriage arm + gripper frame + lift link: everything that must be reprinted** (base reused: add the 5 mm horn spacer, `cad/print/fix/horn_spacer_5mm.stl`, 23 min; no sanding) | 6 h 52 | ~65 g | superseded by h (same parts + the horn spacer) |
| `reprint_d.3mf` | **base + carriage arm + gripper frame + new lift link** (14 mm crank) on one plate (old right finger reused) | **12 h 46** | ~179 g | **the one-go plate (≤ 13 h)** |
| `reprint_e.3mf` | d + a new right finger | 14 h 49 | ~194 g | over 13 h: print the finger separately if needed (`reprint_8` has frame + finger) |
| `reprint_2.3mf` | whole claw (frame + both fingers) | 6 h 27 | ~45 g | only if the left finger is reprinted too |

Round 1 plates (1, 4, 5, 6, 7, 9; 5 was printed): `archive/reprint_2026-11-23/`.

The top cap is not reprinted: its holes were drilled by hand. The new left finger (horn screwed onto the gear) only works
with the new gripper frame (servo 4.8 mm higher, 14 mm horn opening), so they always print together. The old right finger
still meshes with it (same gear).

Open in PrusaSlicer (Ctrl+O, "Yes" to load the settings), slice, print. Every plate has its settings inside:

- **Supports (easy to remove, round 2):** organic (tree), from the bed only, support lines 0.3 mm (0.34 on the 0.28 mm
  base), 0.2 mm top and bottom gap, 3 top interface layers 0.35 mm apart, 2 bottom ones. Round 1 (lines 0.25, interface
  0.7 mm apart, 0.25 gap, from the shared guide) came off easily but left a saggy, stringy underside on reprint_5: the
  sparse interface lets the first layer droop between the lines. **Let the part cool completely before pulling them.**
- **Brim** only where a part could tip (lift link, fingers): 3 mm, outer only, 0.3 mm gap to the part, so it peels off.
- **Strength:** walls first, nothing at 100 %: fingers 5 walls + 30 % gyroid, precision parts 4 walls + 15 %, lift link 3 walls + 0 %.
- **Speed:** perimeters 50 / infill 80 mm/s (base 60 / 90 at 0.28 mm layers), within the stock hotend's PETG limit.
- **Bed stability:** `STABILITY.md` lists every side each part could lie on (contact area, height, tip ratio,
  overhang). The side used is the most stable one with the press-fit holes vertical; parts on a small footprint
  (lift link, both fingers) get the 3 mm brim automatically.

Why and sources: `docs/19_reprint_strategy.md`.


**2026-11-25:** the lift crank now uses the single-arm horn from the servo bag (its last hole, 14 mm), so a new, longer lift link
(11.2 mm between holes) is on the carriage plates (a, b, c, d, e). Firmware LIFT_UP 75 -> 98 (68 deg swing, 15.7 mm lift).

**2026-11-25 (servo datasheets):** MG996R modelled at its real 42.9 mm overall height (the spline was 5 mm too high): the base's 2 servo blocks are 5 mm shorter. **A base printed before this: sand 5 mm off the 2 blocks' bottom faces.** MG90S/SG90 bodies modelled at 32.7 mm: the wrist servo sits 3.5 mm further out on the arm (it reached the base tower), so the carriage arm is 3.5 mm longer and the gripper frame 3.5 mm shorter (both on plate d).

**Reuse, don't reprint:** base (print the 5 mm horn spacer, `cad/print/fix/`, instead of sanding the blocks), turret plate, spine (file 2 screw-head notches), top cap, both fingers. The carriage now has a lightening window between its bearing pockets (−8 % plastic); the gripper frame is already trimmed (−27 %).
