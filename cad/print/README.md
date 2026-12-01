# What to print

## Replacements and test-day spares (start here)

| File | What | Time | Why |
|---|---|---|---|
| **`reprint/reprint_v.3mf`** | **Gripper frame (strong outer post)** + **spine (stiff lift-servo bracket)** | **4 h 45** | The two parts that broke / bent. Frame: the outer tab post's wall is 6.8 mm (was 2.3 mm). Spine: the servo bracket is 8 mm thick (was 4 mm), taller bars, gusset at the wall |
| **`reprint/reprint_w.3mf`** | **Test-day spare kit**: gripper frame, spine, right finger, left finger, lift link (2 notches) | **6 h 54** | One box of spares for the demo |
| `reprint/reprint_x.3mf` | Spare carriage arm (strong settings) | 5 h 04 | It snapped once |

Open the 3MF in PrusaSlicer (Ctrl+O, "Yes" to load the settings), slice, print. 4 walls, 25–30 % gyroid on the screw posts.
**Fitting the new spine:** slide the lift servo in from the left, **plug end first** through the bracket window (the window is
open at the front, so the lead never has to bend), 2 tab screws. **If the frame's outer post ever breaks on the day:** one
screw in the inner tab still holds the gripper servo.

Old reprint plates (a–u) are in `archive/retired_2026-11-30/reprints_old/`.


| Folder | What | How |
|---|---|---|
| `tolerance_test/` | **Print first.** One-piece gauge for the bearing and claw fits (~1 h 20) | Open `tolerance_gauge.3mf` (Ctrl+O, "Yes"), slice, print; read `tolerance_test/README.md` |
| `plates/` | **Plates A–E**: every robot part, grouped by print quality, settings inside. `plate_R` = reprint of the turret plate, top cap and lift link | Open `plate_X.3mf`, delete parts you already have, slice |
| `stl/` | Single parts (already turned to their best side); `stl/finger_variants/` = looser / tighter gear pairs | Import into any slicer |
| `settings/` | `plates/plate_A..E.ini` (settings only, Ctrl+L), PETG base profile, `printer_settings.txt` | |
| `calibration/` | Printer tune-up kit, PLA + PETG: profiles, SD-card G-code (PID, e-steps), test prints | Follow `archive/retired_2026-11-30/docs/18_cr6se_tuneup.md` |

Which settings each plate uses and why: `archive/retired_2026-11-30/docs/16_print_economy.md` (and the manual's plate pages).
Printer problems: `archive/retired_2026-11-30/docs/15_cr6se_print_troubleshooting.md`.

![Print orientations](print_orientations.png)

Regenerate after changing `personal/backend/cad/model.py`: `python3.13 personal/backend/cad/export.py && python3.13 personal/backend/cad/print_prep.py`,
then `personal/backend/tools/make_plate_inis.py` and `personal/backend/tools/make_plate_files.py`.
