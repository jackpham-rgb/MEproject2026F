# Retired 2026-11-30: plans, build guide, printing

The robot is built. Everything about choosing a plan, printing parts and assembling them moved here:

- `viewer/`: the 3D build guide (`assembly.html` with all plan tabs), the lift test bench, the servo bench test, and their data
  (plan JSONs, measurement pictures). The new 3D page is `viewer/robot.html` (it reuses `viewer/data/final.json`).
- `print/`: everything that was `cad/print/` (plates, reprint 3MFs, STLs, slicer settings, tolerance gauge).
- `docs/`: printing / reprint / fallback docs (15–20), print plates, Plan B templates.

Pages here are kept for reference and may have broken links (their data moved with them). The CAD scripts in
`backend/` still exist; scripts that wrote print files now point at a folder that is no longer there.
