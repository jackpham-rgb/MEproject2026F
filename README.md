# Can Flipping Robot Arm

One button press: the robot picks up an empty soda can, turns it upside down, and stands it back on the table 90 degrees around, 5 inches out. Press again to go home. Arduino Uno, four hobby servos, a 3D-printed body, about $60.

[See it in 3D, every cable drawn](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/robot.html)

<!-- photo: assets/01_finished_robot.jpg -->
![The robot flipping the can over the target](docs/report_img/cad_flip.png)

**Sequence (9.2 s):** grip, lift 10 mm, turn 90 degrees, flip 180 degrees, lower, release, raise, open.
**LED:** off at home, flashing while working, off when done, steady while going home.

## Supplies

<!-- photo: assets/11_parts_laid_out.jpg -->

- Arduino Uno R3, 9 V battery + barrel-plug clip
- Servos: 1 MG996R (turntable), 2 MG90S (lift, wrist), 1 SG90 (gripper)
- Adjustable wall adapter, 3.5 to 24 V, 2 A, with a screw-terminal tip
- Half breadboard, 17 male-to-male jumpers, servo extension leads
- Push button, 5 mm LED + 220 ohm resistor, 1000 µF capacitor
- 6807 ball bearing, 4 LM6UU linear bearings, 6 mm steel rod (2 x 112 mm)
- #6-32 and #8-32 screws, silicone sheet, ~100 g of washers, removable tape
- PETG filament (~0.35 kg), multimeter, calipers

Full list: [hardware/BOM.md](hardware/BOM.md)

## Step 1: Print the parts

<!-- photo: assets/12_printing.jpg -->

Tune the printer first: my checklist for the Bambu Lab A1 (also works for any used printer) is [hardware/printer_a1.md](hardware/printer_a1.md). It covers the used-printer checks, automatic and manual calibration, swapping parts and troubleshooting.

STL files: [hardware/stl](hardware/stl). Ready-made plates: [hardware/print_plates](hardware/print_plates). PETG, 0.4 mm nozzle, 4 walls on screw posts. Print the carriage on its side.

> **What went wrong:** my first prints didn't fit at all. Every hole came out about 1 mm small. Print a small fit test first and adjust the hole sizes before a long plate.

> **Also:** the gripper frame's outer screw post split (only 2.3 mm of wall), and the spine's servo bracket bent (4 mm thick). The files here are the fixed versions: 6.8 mm wall, and an 8 mm bracket with a gusset.

## Step 2: Wire the circuit

![Wiring diagram](docs/wiring/wiring_diagram.png)

| Servo | Signal | + / - |
|---|---|---|
| Lift MG90S | breadboard row 3, jumper to D10 | rail |
| Wrist MG90S | row 5, jumper to D6 | rail |
| Gripper SG90 | row 7, jumper to D5 | rail |
| Turntable MG996R | row 9, jumper to D9 | adapter terminals (too much current for the breadboard) |

- START button: D4 to GND
- LED: 220 ohm resistor in D13, LED long leg on the resistor, short leg in the GND next to D13
- Capacitor across the rail: long leg +, striped leg -
- Uno on its own 9 V battery. **Join Uno GND to the rail's minus.**

Tag each servo cable (T, L, W, G) and tape the electronics down so every part can be swapped. Printable card: [service card](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/labels.html). Hole by hole: [breadboard layout](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/breadboard.html).

<!-- photo: assets/07_tray.jpg -->

## Step 3: Check the power in LTspice

![Schematic](docs/wiring/schematic.png)

I simulated the circuit before wiring it. Open [docs/ltspice/robot_power.asc](docs/ltspice/robot_power.asc) in LTspice (keep the `pwl/` folder next to it), or one of the `.cir` netlists. The servo currents come from the real firmware sequence.

![LTspice / ngspice result](docs/ltspice/power_asbuilt.png)

| Case | Servo rail | Uno 5 V |
|---|---|---|
| Normal run + homing | 5.72 V min, 0.55 A | 5.00 V |
| Turntable blocked | collapses while blocked | 5.00 V |
| Power-up away from home | brief dip | 5.00 V |

> **Why no buck converter:** I planned 12 V into a buck converter. My adapter is adjustable, so I set it to 5.8 V and fed the servos directly. A supply has two limits, voltage *and* current: 5.8 V is right for the servos, and 2 A is plenty for a normal run. The buck would only help in a stall. Tape the adapter's knob so it can't drift.

> **Why the Uno has its own battery:** a servo stall can't reset it (the Uno line stays at 5.00 V in every case above). A 9 V battery can't run the servos, though: it sags past about 1 A.

## Step 4: Bench-test the electronics

<!-- photo: assets/13_bench_test.jpg -->

1. Set the adapter to 5.8 V with a multimeter before connecting anything.
2. Upload `personal/firmware/bench_test` and plug in one servo at a time.
3. Never connect the 5.8 V rail to the Uno's 5V pin.

Checklist: [docs/13_electronics_bench_test.md](docs/13_electronics_bench_test.md)

## Step 5: Assemble

<!-- photo: assets/14_column.jpg -->

Follow [hardware/Assembly_Manual.pdf](hardware/Assembly_Manual.pdf), 22 steps with a picture each.

- Slide the lift servo into the spine plug end first, so the cable doesn't bend.
- Leave the horns off the lift and gripper for now.

> **What went wrong:** the turntable servo sat 5 mm lower than my CAD said. The turret plate now has a built-in horn boss, so the horn screws straight to it.

## Step 6: Fit the horns

<!-- photo: assets/06_horn_setup.jpg -->

A horn fits the spline at about 20 angles. On the wrong one, the servo pushes into a stop: it stalls, gets hot, and looks like it only goes one way. I thought my servos were broken. On the bench they worked perfectly.

My method: **set a number first, then fit the horn.**

1. Upload `firmware/calibrate/calibrate.ino`, open [horn setup](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/horn_setup.html) or [lift calibration](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/lift_cal.html) in Chrome, click Connect.
2. Horn off, mechanism at rest (carriage down, claw open).
3. Send the reference: **90** for the lift (middle of the range), **20** for the gripper (open).
4. Press the horn on to match the picture. Centre screw.
5. Nudge +5. Wrong way? Click "pushed down" and the page flips the direction. Don't re-horn.
6. Step 1 degree at a time to the end points and save them.

> **Servo lessons:** 0 to 180 are pulse widths, not true angles, so use your measured numbers, not 90 or 180. "Up" can be the smaller number. A servo that hums at rest is pushing into something: back off 1 to 2 degrees.

## Step 7: Calibrate

![First test run after manual calibration](assets/first_test_run.webp)

*First test run after manual calibration, with the quick calibration page open on the laptop.*

In [quick calibration](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/control.html), move each servo to its spot and save it.

| Servo | Positions | Mine |
|---|---|---|
| Turntable | start, target | 180, 87 |
| Lift | down, up | 139, 52 |
| Wrist | upright, flipped | 7, 180 |
| Gripper | open, closed, release | 20, 100, 60 |

Testing the calibration, one move at a time:

![Gripping the can](assets/gripping_the_can.gif)

*Gripping the can.*

![Lifting the can](assets/lifting_the_can.gif)

*Lifting it up.*

![Turning 90 degrees](assets/turning_90.gif)

*Turning 90 degrees.*

![Flipping 180 degrees](assets/flipping_180.gif)

*Flipping 180 degrees.*

![Lowering and releasing the can](assets/lower_and_release.gif)

*Lowering and releasing: the can stands upside down.*

## Step 8: Upload and run

<!-- video: assets/full_run (the finished robot, one full run) -->

1. Paste the 9 numbers into the top of `firmware/robot/robot.ino` and upload it.
2. Can on the start mark, press START.
3. Take the can away, press again to go home.

> **Found in CAD:** opening the claw fully while flipped hits the base, so it releases part way, raises, then opens. Homing closes the claw before turning the wrist back.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Servo only goes one way or gets hot | Horn on the wrong tooth: redo step 6 |
| Servos twitch or do nothing | Join Uno GND to the rail |
| Uno restarts mid-run | Uno on its own 9 V battery |
| Can drops instead of being set down | Lower `LIFT_DOWN` a little |
| Claw scrapes the base at the end of the flip | Raise `LIFT_UP` 1 to 2 mm |

## Files

```
firmware/    robot/ (the run program), calibrate/ (setup), calibration record
hardware/    step/ (CAD for SolidWorks or Fusion), stl/, print_plates/, Drawings.pdf, BOM, Assembly_Manual.pdf
web/         the interactive pages
docs/        wiring, LTspice circuit, bench test
assets/      photos, videos, animations
personal/    school hand-in, design notes, generator scripts, old prints
```

## Credits

[three.js](https://threejs.org/) for the 3D pages, [CadQuery](https://github.com/CadQuery/cadquery) for the CAD, [ngspice](https://ngspice.sourceforge.io/) / LTspice for the circuit.
