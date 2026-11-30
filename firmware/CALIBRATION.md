# Servo calibration record (raw values)

Raw servo angles measured on the assembled robot with `firmware/calibrate/calibrate.ino` + `viewer/control.html`.
These are the numbers the servos actually need. They are not the nominal design angles (0 / 90 / 180), because each
horn sits on its own spline tooth. They are copied into `concept_a.ino`, `calibrate.ino` and `control.html` as defaults.

| Constant | Raw value | Measured | Notes |
|---|---|---|---|
| TURN_START | **180** | 2026-11-30 | arm over the start spot (at the servo's end of travel) |
| TURN_TARGET | **87** | 2026-11-30 | arm over the target spot: 93° of servo travel |
| WRIST_UP | **0** | 2026-11-30 | can upright |
| WRIST_FLIP | **169** | 2026-11-30 | can upside down: 169° of servo travel |
| LIFT_DOWN | 30 (default) | pending | lift servo dead (overheated); LFD-01 replacing it |
| LIFT_UP | 80 (default) | pending | ~34° above LIFT_DOWN for 10 mm (17.4 mm horn hole) |
| GRIP_OPEN | 20 (default) | pending | gripper SG90 only opens: being bench-tested / replaced |
| GRIP_CLOSED | 95 (default) | pending | pads touching + 3–5° |
| GRIP_RELEASE | 70 (default) | pending | with the wrist flipped |
