# Servo calibration record (raw values)

Raw servo angles measured on the assembled robot with `firmware/calibrate/calibrate.ino` + `viewer/control.html`.
These are the numbers the servos actually need, not nominal design angles: each horn sits on its own spline tooth.
They are the defaults in `concept_a.ino`, `calibrate.ino`, `control.html` and `horn_setup.html`.

| Constant | Raw value | Notes |
|---|---|---|
| TURN_START | **180** | arm over the start spot (servo's end of travel) |
| TURN_TARGET | **87** | arm over the target spot (93° of travel) |
| LIFT_DOWN | **30** | carriage resting at the bottom |
| LIFT_UP | **0** | up = SMALLER numbers on this robot; 30° of swing, at the servo's end of travel (lift still being tuned) |
| WRIST_UP | **7** | can upright |
| WRIST_FLIP | **180** | can upside down (173° of travel) |
| GRIP_OPEN | **20** | fingers open |
| GRIP_CLOSED | **95** | pads on the can + a little squeeze |
| GRIP_RELEASE | **60** | with the wrist flipped |

History: 2026-11-30 first pass (turntable 180 / 87, wrist 0 / 169); 2026-11-30 full pass (all 9, above).
