# Can Flipping Robot Arm

An Arduino Uno robot that picks up an empty soda can, **turns it upside down, and stands it back on the table 90°
around, 5 in out**, from one button press. Four hobby servos, a 3D-printed body, about $60 of parts.

grip → lift → turn 90° → flip 180° → lower → release → raise → open (9.2 s) · press again to go home.

**Live site:** https://jackpham-rgb.github.io/MEproject2026F/

## Start here

| | |
|---|---|
| 📖 **The story** | [journal/blog.md](journal/blog.md): design, failed prints, broken parts, servos that "didn't work", power, lessons |
| 🛠 **Build one** | [journal/guide.md](journal/guide.md): step-by-step guide |
| 🤖 **See it in 3D** | [3D robot, every cable drawn](https://jackpham-rgb.github.io/MEproject2026F/web/robot.html) · [Design story](https://jackpham-rgb.github.io/MEproject2026F/web/design.html) |

## Build files

| | |
|---|---|
| Parts list | [BOM.md](BOM.md) · [BOM.csv](BOM.csv) |
| Print | [cad/print/](cad/print) (STL + ready-made plates and spares) |
| Assemble + wire | [Assembly_Manual.pdf](Assembly_Manual.pdf) · [Wiring](docs/04_wiring.md) · [Breadboard layout](https://jackpham-rgb.github.io/MEproject2026F/web/breadboard.html) · [Service card + cable labels](https://jackpham-rgb.github.io/MEproject2026F/web/labels.html) |
| Test the electronics | [Bench test](docs/13_electronics_bench_test.md) |
| Fit the horns | [Horn setup](https://jackpham-rgb.github.io/MEproject2026F/web/horn_setup.html) · [Lift calibration](https://jackpham-rgb.github.io/MEproject2026F/web/lift_cal.html) |
| Calibrate + run | [Quick calibration](https://jackpham-rgb.github.io/MEproject2026F/web/control.html) → paste into `firmware/robot/robot.ino` → upload → START · [Calibration record](firmware/CALIBRATION.md) · [Laptop control panel](https://jackpham-rgb.github.io/MEproject2026F/web/control_panel.html) |
| Check it | [Requirement check + trial runs](https://jackpham-rgb.github.io/MEproject2026F/web/final_check.html) |
| CAD | [cad/step/](cad/step) (STEP, opens in SolidWorks / Fusion) · [Drawings.pdf](Drawings.pdf) |

## Folders

| | |
|---|---|
| `journal/` | Blog, build guide, photo shot list, images |
| `firmware/` | `robot/` (what the robot runs), `calibrate/` (setup), calibration record |
| `web/` | The interactive pages above |
| `cad/` | `step/` (CAD model), `print/` (STL + plates), `check/` (engineering + collision checks), `wiring/` |
| `docs/` | Wiring, bench test, drawings, manual images |
| `personal/` | Everything else: school hand-in (report, RTM, decision matrices), design notes, generators, old prints, archive |
