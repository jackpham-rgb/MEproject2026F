# Can Flipping Robot Arm

An Arduino Uno robot that picks up an empty soda can standing upright, turns it upside down, and stands it back on the table 90 degrees around the robot, 5 inches out, from one button press. Four hobby servos, a 3D-printed body, about $60 of parts. [3D model with every cable](https://jackpham-rgb.github.io/MEproject2026F/web/robot.html)

I built it for ME 2331/L in fall 2026 (final grade A+). This repo holds the code, the CAD, the print files, the wiring, the setup pages I made for calibrating it, and the story of what went wrong on the way.

<!-- photo: photos/01_finished_robot.jpg (the whole robot with a can) -->
![The robot in CAD, flipping the can over the target](docs/report_img/cad_flip.png)

*The robot halfway through the flip. Every cable in the 3D page moves with the arm.*

| | |
|---|---|
| Sequence | grip, lift 10 mm, turn 90 degrees, flip 180 degrees, lower, release, raise, open (9.2 s). Press again with the can removed to go home |
| Controller | Arduino Uno R3 |
| Servos | MG996R turntable, MG90S lift, MG90S wrist, SG90 gripper |
| Power | Uno on its own 9 V battery, servos on an adjustable adapter set to 5.8 V |
| Status LED | off at home, flashing during the action, off when done, steady while going home |

## How it works

The robot is a small crane on a turntable. From the bottom up:

- A printed **base** holds a 6807 ball bearing, so the turntable servo only turns the arm and never carries its weight.
- The **MG996R** turns a printed **turret plate**. The servo horn screws straight to a boss under the plate.
- A **spine** holds two 6 mm steel rods. A **carriage** rides them on LM6UU linear bearings, lifted 10 mm by an **MG90S** through a small crank and link.
- An **MG90S wrist** on the carriage rolls the whole claw 180 degrees about the can's centre.
- A **geared claw**: one **SG90** turns the left finger, and the gears close the right one by the same amount, so the can is always centred.

I sketched four ideas and animated each one before printing anything (a claw on a turntable, a cradle that drags the can, a multi-joint arm, and a see-saw flip). The claw won because every move is one servo that can be tested on its own.

The first motion study already showed one thing: you have to lift before you flip. Rolling the can about its own centre swings its corners below the table. The CAD showed the can dipping about 6 mm mid-flip, so the carriage lifts 10 mm first.

![Without the lift, the can hits the table](photos/motion_study_no_lift.gif)

## What went wrong, and what I changed

### The first prints didn't fit

<!-- photo: photos/02_first_prints.jpg -->

The first batch came off the printer and nothing pressed together: the rods wouldn't go in, the bearings wouldn't seat, screws wouldn't start. I measured every hole with calipers and they all printed about 1.05 mm smaller than the CAD. That is normal for FDM printing, and every printer is a bit different. I printed a small one-piece fit gauge (about 1 h 20), measured it, and corrected the hole sizes in the CAD once, so every part regenerated with the right holes.

### The turntable servo sat 5 mm too low

<!-- photo: photos/03_horn_boss.jpg -->

With the base printed, the MG996R's spline stopped 5 mm short of where the turret plate expected the horn. The servo model in my CAD was taller than the real servo. Sanding 5 mm off the blocks inside a finished base was not an option. The first fix was a printed 5 mm spacer under the horn. The better fix: I measured the real stack (horn top 7.6 mm below the bearing top) and gave the turret plate a built-in 9.54 mm horn boss. The horn now screws straight to the plate.

### Parts that broke

<!-- photo: photos/04_broken_vs_new.jpg -->

| Part | What happened | Fix |
|---|---|---|
| Carriage arm | Snapped at the arm | Printed on its side so the layers run along the arm, gussets, 4 walls |
| Gripper frame | The outer screw post for the SG90 split along its layers; only 2.3 mm of plastic around the screw | Outer strip widened to a 6.8 mm wall. The inner post alone still holds the servo if it ever breaks again |
| Spine bracket | The lift servo's top bracket bent: a 4 mm arm pulled sideways by the tab screw | 8 mm thick, taller bars, a gusset to the spine wall. Open at the front so the servo slides in plug first and the cable never bends |
| Claw horn | A full round horn hit the servo post | The SG90 single-arm horn, dropped into a pocket in the left finger |

I also lost one of the four carriage bearings. With three, keep a pair on one rod and one on the other; it still slides fine.

### The servos that "didn't work"

<!-- photo: photos/05_bench_servos.jpg -->

On the robot, the lift went up whatever number I sent, the gripper only ever opened, and the lift servo got too hot to touch. I swapped servos and nothing changed. Then I took the lift and gripper off and ran them on the bench with only the horn on: every servo went to every angle perfectly.

The cause was the horn. A horn goes on a splined shaft, so it can be pressed on at about 20 different angles. Mine were on the wrong tooth, so the angles the code asked for were past where the mechanism hits its stop. The servo pushed against the stop, stalled, drew full current and heated up, and because it never reached the target it looked like it ignored the number.

Other things I learned about hobby servos:

- The numbers 0 to 180 are pulse widths, not true angles, and each horn sits on its own tooth. So the code uses the raw numbers I measured on this robot, not 90 or 180.
- "Up" can be the smaller number. On my lift, up is 52 and down is 139. It depends on how the servo is mounted.
- The MG90S wrist only reached a full 180 degrees with a 500 to 2500 µs pulse range (the Arduino default is 544 to 2400).
- A limp servo can be pushed by hand, and when it is powered again it jumps back to its last commanded angle. So the code attaches the servos one at a time, 0.3 s apart, and the calibration sketch goes limp after 8 seconds without a command, so nothing sits stalled.

### Horn setup: a reference number first, then the horn

<!-- photo: photos/06_horn_setup.jpg -->

This is the method that made everything repeatable. Send the servo to a known number, then put the horn on to match a picture, then check which way it turns:

1. Horn off. Push the mechanism to its rest position by hand (carriage at the bottom, claw wide open).
2. Send a reference number from the laptop. I use the middle of the range (90) for the lift, so there is room both ways, and fully open (20) for the gripper.
3. Press the horn on at the tooth closest to the picture (lift: toward the rods, about 20 degrees below horizontal) and fit the centre screw.
4. Direction test: nudge +5 a few times. If it goes the wrong way, note that "up" is the other sign. Don't re-horn.
5. Find the real end points in 1 degree steps and save them. Down is where the carriage rests on the bottom and the servo is quiet. Up is a tape mark 10 to 12 mm higher.

I made two pages to do this from the laptop over USB, with a live picture of where the horn should be: [horn setup](https://jackpham-rgb.github.io/MEproject2026F/web/horn_setup.html) and [lift calibration](https://jackpham-rgb.github.io/MEproject2026F/web/lift_cal.html). The lift's link hole turned out to be 17.4 mm from the horn centre, not the 14 mm I designed for, which gives 10 mm of lift for about 34 degrees of horn swing.

### Power: skipping the buck converter

<!-- photo: photos/07_tray.jpg -->

The plan was a 12 V adapter and an XL4015 buck converter down to 5.8 V for the servos, which are rated about 4.8 to 6 V. Then I noticed my adapter (a LIZVOR) is adjustable from 3.5 to 24 V. Set to 5.8 V, it can feed the servos directly.

What I learned is that a supply has two limits, voltage and current:

| | Adapter at 5.8 V, no buck (built) | 12 V adapter + buck |
|---|---|---|
| Normal run | about 0.6 A, fine | fine |
| Power-up | about 1.5 A of 2 A, fine | fine |
| Turntable blocked (2.5 A stall) | over 2 A, the voltage sags until it is freed | about 3.5 A available |
| Knob bumped | every servo gets the new voltage, so the knob is taped | the buck still holds 5.8 V |

The buck only buys headroom in a stall, so I left it out. A few other lessons:

- A 9 V battery cannot run servos. It has the voltage but only about 0.5 to 1 A before it sags.
- The Uno has its own 9 V battery, so a servo stall can never restart it mid-run. Only ground is shared between the two supplies, and that link is required.
- A 1000 µF capacitor across the servo rail covers the millisecond current spike when a servo starts.
- The turntable servo's power skips the breadboard (2.5 A stall is more than a breadboard contact should carry). Its red and brown wires screw into the adapter's terminal block.

### A collision I only found in CAD

I wrote a check that runs the real firmware sequence through the CAD parts and looks for overlaps. It found two problems before the robot did. Opening the claw fully while it is flipped at the bottom drives the fingers into the base, so the claw releases only part way, the carriage raises, and then it opens. Un-flipping the wrist with the claw open sweeps it through the base, so homing closes the claw first.

## The circuit

![Wiring diagram](docs/wiring/wiring_diagram.png)

| Tag | Servo | Signal | + | - |
|---|---|---|---|---|
| L | Lift MG90S | breadboard row 3, jumper to D10 | rail + | rail - |
| W | Wrist MG90S | row 5, jumper to D6 | rail + | rail - |
| G | Gripper SG90 | row 7, jumper to D5 | rail + | rail - |
| T | Turntable MG996R | row 9, jumper to D9 | adapter terminal + | adapter terminal - |

- START button: D4 to ground, straddling the breadboard's middle gap (the Uno's internal pull-up is used).
- Status LED: the 220 ohm resistor in D13, its other leg twisted to the LED's long leg, the LED's short leg in the GND pin right next to D13. No breadboard needed.
- Uno on its own 9 V battery (barrel jack), Uno GND joined to the rail's minus.

I snapped one rail pair off the breadboard, so the remaining + and - rails sit on the Uno side. Every servo plug ends on the board, and four short jumpers run side by side to the Uno. A servo unplugs at the board only, and a moving cable never pulls on the Uno's header. Each servo cable has a tape flag (T, L, W, G), and a printed [service card](https://jackpham-rgb.github.io/MEproject2026F/web/labels.html) on the tray lists every connection. Everything electrical is taped down, not glued or soldered, so any part lifts off and swaps.

<!-- photo: photos/08_labels.jpg -->

Hole-by-hole layout: [breadboard page](https://jackpham-rgb.github.io/MEproject2026F/web/breadboard.html). Full wire list and bench test: [docs/04_wiring.md](docs/04_wiring.md), [docs/13_electronics_bench_test.md](docs/13_electronics_bench_test.md).

## Build one

Parts: [hardware/BOM.md](hardware/BOM.md). Step-by-step pictures for every assembly step: [hardware/Assembly_Manual.pdf](hardware/Assembly_Manual.pdf).

**1. Print the parts.** STL files are in [hardware/stl](hardware/stl), and ready-made plates with the settings inside are in [hardware/print_plates](hardware/print_plates). PETG, 0.4 mm nozzle, 4 walls on anything with a screw post. Print a small fit test first; small holes print undersized on most printers. Print the carriage on its side.

**2. Bench-test the electronics while the parts print.** Set the adapter to 5.8 V with a multimeter before anything is connected, and tape the knob. Upload `personal/firmware/bench_test` and plug in one servo at a time. Never connect the 5.8 V rail to the Uno's 5V pin.

**3. Assemble.** Follow the manual's 22 steps. Slide the lift servo into the spine plug end first. Leave the horns off the lift and gripper for now.

**4. Fit the horns** with the reference method above: upload `firmware/calibrate/calibrate.ino`, open [horn setup](https://jackpham-rgb.github.io/MEproject2026F/web/horn_setup.html) or [lift calibration](https://jackpham-rgb.github.io/MEproject2026F/web/lift_cal.html) in Chrome or Edge, and click Connect.

**5. Calibrate.** In [quick calibration](https://jackpham-rgb.github.io/MEproject2026F/web/control.html), move each servo to its spot and save it. Yours will differ from mine:

| Servo | Positions | My numbers |
|---|---|---|
| Turntable | over the start can, over the target | 180, 87 |
| Lift | resting at the bottom, up at the mark | 139, 52 |
| Wrist | can upright, upside down | 7, 180 |
| Gripper | open, closed on the can, release with the wrist flipped | 20, 100, 60 |

**6. Upload and run.** Paste the 9 lines into the top of `firmware/robot/robot.ino`, upload it (board: Arduino Uno), unplug the USB. Put a can on the start mark and press START. Take the can away and press again to go home.

| Symptom | Likely cause | Fix |
|---|---|---|
| A servo only goes one way or gets hot | Horn on the wrong tooth, pushing into a stop | Redo the horn setup for that servo |
| Servos twitch or do nothing | No common ground | Uno GND to the rail's minus |
| Uno restarts mid-run | Uno sharing the servo supply | Uno on its own 9 V battery |
| The can drops instead of being set down | Lift Down too high | Lower `LIFT_DOWN` a little |

## Repository layout

```
firmware/        robot/ (what the robot runs), calibrate/ (setup sketch), calibration record
hardware/        step/ (CAD, opens in SolidWorks or Fusion), stl/, print_plates/, Drawings.pdf,
                 BOM.md, Assembly_Manual.pdf, check/ (engineering and collision checks)
web/             the interactive pages (3D robot, calibration, breadboard, service card)
docs/            wiring, bench test, figures
photos/          photos and animations
personal/        school hand-in, design notes, the scripts that generate the CAD and documents, old prints
```

## Known issues and limits

- **The claw grazes the base by about 1 mm at the end of the flip** in the CAD check, with the 10 mm lift. A 12 mm lift clears it; raise `LIFT_UP` by about 2 mm.
- **Hole fits depend on the printer.** The STL files use the sizes that fit on mine.
- **No sensors.** The robot runs open loop: it trusts the calibrated numbers and the start mark.
- **The 2 A adapter has no headroom for a stall.** If the turntable is blocked, the servo rail sags until it is freed.

## Credits

- [three.js](https://threejs.org/) for the 3D pages
- [CadQuery](https://github.com/CadQuery/cadquery) for the CAD
