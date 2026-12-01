# Can Flipping Robot Arm

An Arduino Uno robot picks up an empty can standing 5 in away, **turns it upside down and sets it down
free-standing 90° around the robot**, from one button press:
grip → lift 0.4 in → turntable turns 90° → wrist flips 180° → lower → release → raise → open (9.2 s).
Press again (can removed) to go home. LED: off at home, flashing during the action, off at DONE, steady on going home.

Live site: **https://jackpham-rgb.github.io/MEproject2026F/**

## Use it

| I want to… | Open |
|---|---|
| **See it** | [3D robot](https://jackpham-rgb.github.io/MEproject2026F/web/robot.html): every cable, the sequence animated · [Design story](https://jackpham-rgb.github.io/MEproject2026F/web/design.html) |
| **Build / wire it** | [Assembly manual (PDF)](Assembly_Manual.pdf) · [Wiring](docs/04_wiring.md) · [Breadboard layout](https://jackpham-rgb.github.io/MEproject2026F/web/breadboard.html) · [Service card + cable labels](https://jackpham-rgb.github.io/MEproject2026F/web/labels.html) |
| **Test the electronics** | [Bench test](docs/13_electronics_bench_test.md) (`personal/firmware/bench_test/`) |
| **Calibrate** | Upload `firmware/calibrate/calibrate.ino`, then [Quick calibration](https://jackpham-rgb.github.io/MEproject2026F/web/control.html) · [Lift calibration](https://jackpham-rgb.github.io/MEproject2026F/web/lift_cal.html) · [Horn setup](https://jackpham-rgb.github.io/MEproject2026F/web/horn_setup.html) · [Calibration record](firmware/CALIBRATION.md) |
| **Run it** | Upload `firmware/concept_a/concept_a.ino` (Arduino IDE, board Uno), press START · [Laptop control panel](https://jackpham-rgb.github.io/MEproject2026F/web/control_panel.html) |
| **Test day** | [Requirement check](https://jackpham-rgb.github.io/MEproject2026F/web/final_check.html): recalibration, every requirement measured, trial runs |
| **Print parts / spares** | [cad/print/README.md](cad/print/README.md) |

## Deliverables (per the assignment)

| Part | Asked for | Where |
|---|---|---|
| A · PDR | 3+ concepts, decision matrix | [Concepts + decision matrix](docs/01_concepts_and_decision_matrix.md) · [matrix (xlsx)](docs/decision_matrix_and_bom.xlsx) |
| A · PDR | Preliminary CAD, load-bearing function resolved | [CAD model (STEP)](cad/step/concept_a_assembly.step) · [engineering checks](cad/check/mech_report.txt) · [collision check](cad/check/check_report.txt) |
| B · Demo | Live functional test | [Assembly manual](Assembly_Manual.pdf) · [Requirement check + trial runs](https://jackpham-rgb.github.io/MEproject2026F/web/final_check.html) |
| C · Package | Detailed CAD | [Assembly STEP](cad/step/concept_a_assembly.step) + part STEPs in `cad/step/parts/` · [3D robot](https://jackpham-rgb.github.io/MEproject2026F/web/robot.html) |
| C · Package | 2D dimensioned drawings | [All drawings (PDF)](Drawings.pdf) |
| C · Package | Top-level BOM | [BOM](BOM.md) · [bom.csv](BOM.csv) |
| C · Package | Engineering report + RTM | [Engineering report (docx)](Engineering_Report.docx) · [RTM](docs/06_rvtm.md) |
| C · Package | Wiring diagram | [Wiring diagram](docs/wiring/wiring_diagram.png) · [Schematic](docs/wiring/schematic.png) · [Wiring](docs/04_wiring.md) |
| C · Package | Code + discussion | [`firmware/concept_a/concept_a.ino`](firmware/concept_a/concept_a.ino) (report section 7) |
| C · Package | Test results | Report section 10, from the [requirement check](https://jackpham-rgb.github.io/MEproject2026F/web/final_check.html) after the demo |

## Folders

| | |
|---|---|
| `Engineering_Report.docx` · `Drawings.pdf` · `BOM.md` · `Assembly_Manual.pdf` | The hand-in documents |
| `firmware/` | `concept_a/` (what the robot runs), `calibrate/`, calibration record |
| `web/` | The pages above (3D robot, calibration, requirement check, service card…) |
| `cad/` | `step/` (CAD model), `print/` (print plates, spares), `check/` (engineering checks) |
| `docs/` | Concepts + decision matrix, wiring, RTM, bench test, per-part drawings, images |
| `personal/` | Generators (`backend/`, `EE/`), bench-test sketch, journal + media for a later Instructable |
| `archive/` | Old or replaced material |
