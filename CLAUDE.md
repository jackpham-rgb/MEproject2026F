# Project notes for Claude

ME 2331/L Project 2, Concept A can-flipping robot. Push only to the session's `claude/...` branch.

## Standing rules from the team

- **Repo layout (2026-12-01):** top level = what gets submitted / used: `Engineering_Report.docx`, `Drawings.pdf`,
  `BOM.md`/`BOM.csv`, `Assembly_Manual.pdf`, `firmware/` (only the running code + calibration), `web/` (pages),
  `cad/` (model, print, checks), `docs/` (supporting). `personal/` = generators (`personal/backend`, `personal/EE`),
  bench-test sketch, journal + media for a later Instructable. `archive/` = old or replaced material.
- **Commits are authored as Jack Pham** (git config set); never as Claude.

- **The assembly manual (`Assembly_Manual.pdf`) must contain everything needed to build and
  wire the robot**, not only the mechanical steps: the circuit connections (PART E, E1: wire list +
  diagram) and the full electronics bench test (E2–E5), before the mechanical steps (PART M).
  PART E is generated from `docs/04_wiring.md` ("Wire list") and `docs/13_electronics_bench_test.md`.
  Whenever wiring, power, pins or the bench test change, update those docs and re-run
  `node personal/backend/tools/render_manual.js` so the manual stays complete.
- Any CAD change: re-run the checks (`personal/backend/cad/check.py`, `personal/backend/mech/mech_checks.py`,
  `personal/backend/tools/make_manual.py` assembly check, `personal/backend/cad/wiring.py`) and regenerate the print
  plates (`print_prep.py`, then `personal/backend/tools/make_plate_inis.py` + `make_plate_files.py` -> `cad/print/plates/`),
  drawings and manual. Old or replaced material goes to `archive/`, not the main folders.
- Any firmware change: run `python3 personal/backend/tools/arduino_build_check.py` (compiles every sketch the way the
  Arduino IDE does, with its auto-prototypes) and `personal/backend/tools/firmware_test/run.sh` before pushing.
  Keep every struct/enum above the first function in a sketch.
- When the user asks to "just answer in chat", don't edit files.
- **No collaboration / attribution lines anywhere**: no `Co-Authored-By`, no `Claude-Session`, no "Generated with Claude Code" in commits or PRs (also set in `.claude/settings.json`).
