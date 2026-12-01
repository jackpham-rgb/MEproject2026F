# Can Flipping Robot Arm

An Arduino Uno robot picks up an empty can standing 5 in away, **turns it upside down and sets it down
free-standing 90° around the robot**, from one button press:
grip → lift 0.4 in → turntable turns 90° → wrist flips 180° → lower → release → raise → open (9.2 s).
Press again (can removed) to go home. LED: off at home, flashing during the action, off at DONE, steady on going home.

Live site: **https://jackpham-rgb.github.io/MEproject2026F/**

## Use it

| I want to… | Open |
|---|---|
| **See it** | [3D robot](viewer/robot.html): every cable, the sequence animated · [Design story](viewer/design.html) |
| **Build / wire it** | [Assembly manual (PDF)](docs/12_assembly_manual.pdf) · [Wiring](docs/04_wiring.md) · [Breadboard layout](viewer/breadboard.html) · [Service card + cable labels](viewer/labels.html) |
| **Test the electronics** | [Bench test](docs/13_electronics_bench_test.md) (`firmware/bench_test/`) |
| **Calibrate** | Upload `firmware/calibrate/calibrate.ino`, then [Quick calibration](viewer/control.html) · [Lift calibration](viewer/lift_cal.html) · [Horn setup](viewer/horn_setup.html) · [Calibration record](firmware/CALIBRATION.md) |
| **Run it** | Upload `firmware/concept_a/concept_a.ino` (Arduino IDE, board Uno), press START · [Laptop control panel](viewer/control_panel.html) |
| **Test day** | [Requirement check](viewer/final_check.html): recalibration, every requirement measured, trial runs |
| **Print parts / spares** | [cad/print/README.md](cad/print/README.md) |

## Deliverables (per the assignment)

| Part | Asked for | Where |
|---|---|---|
| A · PDR | 3+ concepts, decision matrix | [Concepts + decision matrix](docs/01_concepts_and_decision_matrix.md) · [matrix (xlsx)](docs/decision_matrix_and_bom.xlsx) |
| A · PDR | Preliminary CAD, load-bearing function resolved | [CAD model (STEP)](cad/step/concept_a_assembly.step) · [engineering checks](cad/check/mech_report.txt) · [collision check](cad/check/check_report.txt) |
| B · Demo | Live functional test | [Assembly manual](docs/12_assembly_manual.pdf) · [Requirement check + trial runs](viewer/final_check.html) |
| C · Package | Detailed CAD | [Assembly STEP](cad/step/concept_a_assembly.step) + part STEPs in `cad/step/parts/` · [3D robot](viewer/robot.html) |
| C · Package | 2D dimensioned drawings | [All drawings (PDF)](docs/drawings/all_drawings.pdf) |
| C · Package | Top-level BOM | [BOM](docs/05_bom.md) · [bom.csv](docs/bom.csv) |
| C · Package | Engineering report + RTM | [Engineering report (docx)](docs/Engineering_Report_ConceptA.docx) · [RTM](docs/06_rvtm.md) |
| C · Package | Wiring diagram | [Wiring diagram](docs/wiring/wiring_diagram.png) · [Schematic](docs/wiring/schematic.png) · [Wiring](docs/04_wiring.md) |
| C · Package | Code + discussion | [`firmware/concept_a/concept_a.ino`](firmware/concept_a/concept_a.ino) (report section 7) |
| C · Package | Test results | Report section 10, from the [requirement check](viewer/final_check.html) after the demo |

## Folders

| Folder | What's in it |
|---|---|
| `firmware/` | `concept_a/` (the robot), `calibrate/`, `bench_test/`, calibration record |
| `viewer/` | Web pages: 3D robot, design story, breadboard, calibration, lift calibration, horn setup, control panel, requirement check, service card |
| `docs/` | Report, RTM (06), BOM (05), concepts + decision matrix (01), drawings, wiring (04), assembly manual (12), bench test (13) |
| `cad/` | `step/` (the CAD model, open in SolidWorks / Fusion), `print/` (print plates, STL, spares), `check/` (collision + engineering checks) |
| `EE/` | Circuit (LTspice) and power simulation |
| `backend/` | The code that generates everything ([backend/README.md](backend/README.md)) |
| `personal/` | For later (an Instructable / journal): design notes, animations, wiring videos |
| `archive/` | Old or replaced material, kept for reference |
