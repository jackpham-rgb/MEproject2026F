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

## Single parts (`stl/`), the robot as built

| Part | File |
|---|---|
| Base | `CA-101_base.stl` |
| Electronics tray | `CA-102_electronics_tray.stl` |
| Turret plate (with horn boss) | `CA-205_turret_plate_boss.stl` |
| Spine | `CA-202_spine.stl` |
| Top cap | `CA-204_top_cap_through.stl` |
| Carriage + arm | `CA-301_carriage_arm.stl` (print on its side) |
| Lift link | `CA-304_lift_link_r14.stl` |
| Gripper frame v5 | `CA-426_gripper_frame_strong.stl` |
| Right / left finger | `CA-412_finger_R_v2.stl`, `CA-424_finger_L_v4.stl` |

PETG, 0.4 mm nozzle, 4 walls on screw posts. Hole fits depend on the printer: print a small fit test first. Printer setup and calibration (used CR-6 SE to A1 level): [printer_cr6se.md](printer_cr6se.md).
Earlier plates, settings, the tolerance gauge and superseded STLs are in `personal/old_print/`.
