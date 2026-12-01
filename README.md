# Can Flipping Robot Arm

An Arduino Uno robot picks up an empty Coke can standing 5 in away, **turns it upside down and sets it
down free-standing 90° around the robot**: grip → lift 0.4 in → turntable turns 90° → wrist flips 180° →
lower → release → open (8.2 s, one button press).

![Robot](viewer/gifs/conceptA_detail_cad.gif)

Live site: **https://jackpham-rgb.github.io/MEproject2026F/** (all the pages below, also on a phone).

## Start here

| I want to… | Open |
|---|---|
| **See it** | [3D robot, as built](viewer/robot.html): every cable, the one-button sequence animated · [Assembly manual (PDF)](docs/12_assembly_manual.pdf) |
| **Calibrate / run it** | [Lift calibration (horn → numbers)](viewer/lift_cal.html) · [Quick calibration + new can](viewer/control.html) → paste 9 lines into `firmware/concept_a/concept_a.ino` → flash → START button · [Final check](viewer/final_check.html) · [Calibration record](firmware/CALIBRATION.md) |
| **Wire and test the electronics** | [Wiring](docs/04_wiring.md) · [Bench test](docs/13_electronics_bench_test.md) · [Laptop control panel](viewer/control_panel.html) |
| **Upload the code** | `firmware/concept_a/concept_a.ino` (Arduino IDE, board Uno) |
| **See it meets the assignment** | [Requirements page](viewer/requirements.html) · [RVTM](docs/06_rvtm.md) |
| **Hand in / report** | [Engineering report](docs/Engineering_Report_ConceptA.docx) · [2D drawings](docs/drawings/all_drawings.pdf) · [BOM](docs/05_bom.md) |
| **Buy parts** | [Prototype BOM: have / buy / find at home](docs/11_bom_prototype_v1.md) |

## Folders

| Folder | What's in it |
|---|---|
| `docs/` | Everything to read: design (01–03, 09), wiring (04, 10), BOMs (05, 11), RVTM (06), build guide (08), manual (12), bench test (13), report, drawings (printing docs: `archive/retired_2026-11-30/`) |
| `cad/` | CAD: `step/` (open in SolidWorks / Fusion), `check/` (collision + engineering checks) |
| `firmware/` | Arduino code: `concept_a/` (the robot), `servo_setup/`, `bench_test/` |
| `viewer/` | Web pages: 3D robot with cables, quick calibration, final check, horn setup, control panel, CAD and wiring viewers, requirements |
| `EE/`, `sim/` | Electronics simulation (power, LTspice) and design-calc results |
| `backend/` | The code that generates all of the above ([backend/README.md](backend/README.md)) |
| `archive/` | Old or replaced material, kept for reference. `retired_2026-11-30/`: plans, the 3D build guide, printing (plates, reprints, STLs, print docs) |

## Docs

| # | Doc | # | Doc |
|---|---|---|---|
| 00 | [Laptop setup](docs/00_local_setup.md) | 10 | [Wire routing in 3D](docs/10_wiring_3d.md) |
| 01 | [Concepts + decision matrix](docs/01_concepts_and_decision_matrix.md) | 11 | [Prototype BOM](docs/11_bom_prototype_v1.md) |
| 02 | [Design analysis](docs/02_design_analysis.md) | 12 | [Assembly manual (PDF)](docs/12_assembly_manual.pdf) |
| 03 | [Detail design](docs/03_detail_design.md) | 13 | [Electronics bench test](docs/13_electronics_bench_test.md) |
| 04 | [Wiring](docs/04_wiring.md) | — | [Calibration record](firmware/CALIBRATION.md) |
| 05 | [BOM](docs/05_bom.md) | | |
| 06 | [RVTM](docs/06_rvtm.md) | | |
| 08 | [Build guide](docs/08_build_guide.md) | | |
| 09 | [How the motors and claw work](docs/09_how_it_moves.md) | | |

## Status

- Design, CAD, engineering checks, firmware and electronics: done; firmware runs on the Uno, all servos move.
- Now (built): re-horn the lift → final calibration → flash `concept_a.ino` → final check (trial runs) → bring to school.

Regenerating files, checks and the order to run them: [backend/README.md](backend/README.md).
