# Backend: the code behind every file in this repo

Nothing here needs to be opened to use the design: the outputs are already committed in `hardware/`,
`docs/`, `personal/EE/`, `sim/` and `web/`. Run these only after changing something.

```bash
pip install -r personal/backend/requirements.txt cadquery      # CadQuery needs Python ≥ 3.10
```

| Script | Makes | Run after changing |
|---|---|---|
| `hardware/model.py` | (the parametric CAD: every part, tolerances `TOL`, kinematics) | — this is what you edit |
| `hardware/export.py` | `hardware/step/` (assembly + parts STEP, Fusion sequence), `hardware/build/viewer_mesh.json` | the model |
| `hardware/check.py` | `hardware/check/` (collisions in 289 poses, landing, tip-over, masses, servo loads), ~5 min | the model |
| `hardware/print_prep.py` | `hardware/print/` (STLs turned to their best bed face, preview, print table) | the model |
| `hardware/drawings.py` | `docs/drawings/` (13 dimensioned sheets) | the model |
| `hardware/export_claw.py` | `hardware/claw/` (claw-only STEP + arm motion file) | the model |
| `hardware/fusion_claw/` | Fusion 360 script: close-up claw animation from `hardware/claw/claw.step` | — run inside Fusion |
| `hardware/fusion_animate/` | Fusion 360 script: plays the firmware sequence on `hardware/step/robot_assembly.step` | — run inside Fusion |
| `mech/mech_checks.py` | `hardware/check/mech_report.txt` + `mech_servo_duty.png`: 43 engineering checks (servo torque/speed by inverse dynamics, lift slider-crank, gears, can friction, dynamic stability, strength, power) | the model or the firmware |
| `ee/ee_calcs.py` | `personal/EE/out/`, `personal/EE/ltspice/` (signals, current, ngspice runs if installed) | the firmware or the power design |
| `sim/concept_a.py` | `sim/` (lift clearance, grip, loads, plots) | the firmware angles or times |
| `tools/make_tables.py` | `hardware/BOM.md`, `hardware/BOM.csv`, decision matrices (CSV + xlsx) | the check (masses) |
| `tools/make_build_guide.py` | `docs/08_build_guide.md`, `hardware/README.md` | the tables, print prep |
| `tools/make_wiring_diagram.py` | `docs/wiring/wiring_diagram.svg` | the wiring |
| `tools/build_detail_viewer.py` | `archive/retired_2026-12-01/viewer/concept_a_detail.html` | export + check |
| `tools/build_concepts_viewer.py` | `web/concepts.html` | — |
| `tools/make_report.js` | `Engineering_Report.docx` (`node`, uses the `docx` package) | anything in the report |
| `tools/emulate_concept_a.sh` | compiles the firmware and runs it on an emulated Uno (`apt install gcc-avr avr-libc simavr`) | the firmware |

Full rebuild after a CAD change:

```bash
python3 personal/backend/cad/export.py && python3 personal/backend/cad/check.py && python3 personal/backend/cad/print_prep.py && python3 personal/backend/cad/drawings.py
python3 personal/backend/tools/make_tables.py && python3 personal/backend/tools/make_build_guide.py
python3 personal/backend/tools/build_detail_viewer.py && node personal/backend/tools/make_report.js
```
