# How to build a Can Flipping Robot Arm (Arduino + 4 servos)

*A step-by-step guide, Instructable style. The story behind it, with everything that went wrong, is in
[blog.md](blog.md).*

![Photo: the finished robot](images/01_finished_robot.jpg)

One button press and the robot picks up an empty soda can, turns it upside down, and stands it back on the table
90° around, 5 in out. Then it goes home on the second press.

**Time:** about 2–3 days of printing, 3 hours of assembly, 1 hour of wiring and calibration.
**Skills:** basic soldering-free wiring, using the Arduino IDE, a 3D printer.

---

## Step 1: Gather the parts

![Photo: all the parts laid out](images/11_parts_laid_out.jpg)

Full list with why each part is there: [BOM.md](../BOM.md).

**Electronics**
- Arduino Uno R3 + USB cable
- 1 × MG996R servo (turntable), 2 × MG90S (lift, wrist), 1 × SG90 (gripper)
- Adjustable wall adapter, 3.5–24 V 2 A (I used a LIZVOR) + a 5.5 × 2.1 mm terminal-block tip
- 9 V battery + snap clip with a 5.5 × 2.1 mm barrel plug (Arduino only)
- Half-size breadboard, about 17 male-to-male jumpers, servo extension leads (3 × 300 mm, 1 × 500 mm)
- 12 mm push button, 5 mm LED + 220 Ω resistor, 1000 µF ≥ 10 V capacitor

**Mechanical**
- 6807-2RS ball bearing (35 × 47 × 7 mm), 4 × LM6UU linear bearings, 6 mm steel rod (cut 2 × 112 mm)
- Screws: 8 × #6-32 × ½″, 4 × #8-32 × ½″, the screws that come with the servos
- Silicone sheet (finger pads, can bumper), ~100 g of washers for ballast, removable tape, zip ties
- PETG filament, about 0.35 kg

**Tools:** screwdrivers, multimeter, calipers, hacksaw + file (rods), flush cutters, laptop with Chrome or Edge.

## Step 2: Print the parts

![Photo: parts on the print bed](images/12_printing.jpg)

All files are in [`cad/print/stl/`](../cad/print/stl). Ready-made plates with the settings inside:
[`cad/print/reprint/`](../cad/print/reprint).

| Part | File |
|---|---|
| Base | `CA-101_base.stl` |
| Electronics tray | `CA-102_electronics_tray.stl` |
| Turret plate (with horn boss) | `CA-205_turret_plate_boss.stl` |
| Spine | `CA-202_spine.stl` |
| Top cap | `CA-204_top_cap_through.stl` |
| Carriage + arm | `CA-301_carriage_arm.stl` |
| Lift link | `CA-304_lift_link_r14.stl` |
| Gripper frame | `CA-426_gripper_frame_strong.stl` |
| Right finger / left finger | `CA-412_finger_R_v2.stl`, `CA-424_finger_L_v4.stl` |

**Tips:**
- PETG, 0.4 mm nozzle, **4 walls** on anything with a screw post.
- **Print a small fit test first.** Small holes print undersized on most printers (mine were ~1 mm small).
  Sand or drill press fits until they slide in with a firm push.
- Print the carriage **on its side** so the arm's layers run along it (it snapped once printed flat).
- Print a **spare kit** for demo day (gripper frame, spine, fingers, lift link): `reprint_w.3mf`.

## Step 3: Bench-test the electronics first

![Photo: Uno and one servo on the bench](images/13_bench_test.jpg)

Do this while the parts print. Full checklist: [docs/13_electronics_bench_test.md](../docs/13_electronics_bench_test.md).

1. **Set the adapter to 5.8 V** with the multimeter *before* anything is connected. **Tape the knob.**
2. Adapter → terminal block → breadboard **+ / −** rail. Capacitor across the rails: **long leg to +**, striped
   short leg to −.
3. Uno on **its own 9 V battery** (barrel jack). Join **Uno GND → rail −**. This is required: without it the
   servos twitch or do nothing.
4. Upload `personal/firmware/bench_test`, plug in **one servo at a time**, and check it moves smoothly and doesn't
   reset the Uno.

> **Never** connect the 5.8 V rail to the Uno's 5V pin.

## Step 4: Wire it (one table)

![Wiring diagram](../docs/wiring/wiring_diagram.png)

| Tag | Servo | Signal (orange) | + (red) | − (brown) |
|---|---|---|---|---|
| **L** | Lift MG90S | row a3 → jumper b3 → **D10** | rail L+3 | rail L−3 |
| **W** | Wrist MG90S | row a5 → jumper b5 → **D6** | rail L+5 | rail L−5 |
| **G** | Gripper SG90 | row a7 → jumper b7 → **D5** | rail L+7 | rail L−7 |
| **T** | Turntable MG996R | row a9 → jumper b9 → **D9** | **adapter terminal +** | **adapter terminal −** |

- **START button** straddles the middle gap (rows 16–18): a16 → **D4**, a18 → rail −.
- **LED:** the 220 Ω resistor goes in **D13**, its other leg twisted to the LED's **long leg**. The LED's **short
  leg** (flat side) goes in the **GND** right next to D13. No breadboard needed.
- Servo plugs are **female**, so push a male-to-male jumper into each socket.
- **Label every servo cable** with a tape flag (T / L / W / G) and print the
  [service card](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/labels.html) for the tray.

Hole-by-hole layout: [breadboard page](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/breadboard.html).

## Step 5: Assemble the mechanics

![Photo: column assembly](images/14_column.jpg)

Follow [Assembly_Manual.pdf](../Assembly_Manual.pdf), PART M, 22 steps with a picture each. The order that works:

1. LM6UU bearings into the carriage, lift link onto the carriage.
2. **Lift servo into the spine**: slide it in from the side, **plug end first**, so the cable doesn't bend. 2 tab
   screws.
3. Turntable horn on the turret plate's **boss**, 4 screws. Spine onto the plate, rods down through the carriage,
   top cap.
4. Claw: gripper frame on the wrist horn, both fingers in with the gears meshed, right axle, single-arm horn in
   the left finger's pocket, gripper servo, wrist servo into the arm.
5. Bearing into the base, turntable servo from underneath, ~100 g of washers in the back pockets.
6. Column onto the turntable servo, electronics **taped** onto the tray, tray onto the base.

**Leave the horns off the lift and gripper for now.** They go on in Step 6.

## Step 6: Fit the horns (the trick that makes it work)

![Photo: horn setup page on the laptop next to the robot](images/06_horn_setup.jpg)

A horn can go on the spline at ~20 different angles. On the wrong one, the servo pushes into a stop: it stalls,
gets hot, and looks like it "only goes one way". So fit each horn **to a known number**:

1. Upload `firmware/calibrate/calibrate.ino`. Open
   [horn setup](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/horn_setup.html) (gripper) or
   [lift calibration](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/lift_cal.html) (lift) in Chrome / Edge
   and click **Connect**.
2. **Horn off**, mechanism at rest by hand (carriage at the bottom / claw wide open).
3. **Send the reference:** **90** for the lift (the middle of the range), **20** for the gripper (fully open).
4. **Press the horn on** to match the picture (lift: toward the rods, about 20° below horizontal). Centre screw.
5. **Direction test:** press "+5" a few times. Wrong way? Click ✘: the page flips the direction. Don't re-horn.
6. **Find the end points** in 1° steps and **Save**. Lift **Down** is where it rests on the bottom and is quiet
   (no hum). Lift **Up** is at a tape mark 10–12 mm higher.

> If a servo hums or gets warm at rest, it's pushing into something: back off 1–2°.

## Step 7: Calibrate all four servos

![Photo: quick calibration page](images/15_calibration.jpg)

Open [quick calibration](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/control.html) (still with
`calibrate.ino`). For each servo, move it to the spot and press **Save here**:

| Servo | Save | My numbers |
|---|---|---|
| Turntable | over the start can / over the target (90° round) | 180 / 87 |
| Lift | resting at the bottom / up at the mark | 139 / 52 |
| Wrist | can upright / upside down | 7 / 180 |
| Gripper | open / closed on the can (+3–5° squeeze) / release (wrist flipped) | 20 / 100 / 60 |

Yours will be different: **don't assume 0, 90 or 180**, use what you measure. Click **Walk through the sequence**
to try it one move at a time, then **Copy the 9 lines**.

## Step 8: Upload the run program

1. Paste the 9 lines over the same lines at the top of `firmware/robot/robot.ino`.
2. Upload it (Arduino IDE, board: Uno).
3. Unplug the USB. The robot now runs on the button alone.

## Step 9: Run it

![Photo / GIF: the full sequence](images/16_sequence.gif)

1. Can on the start mark, 5 in from the turntable centre.
2. **Press START.** The LED flashes while it works: grip → lift → turn 90° → flip → lower → release → raise → open.
3. LED off = done. Take the can away.
4. **Press again** to go home (LED steady on), then it's ready for the next can.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| A servo only goes one way / gets hot | Horn on the wrong tooth, pushing into a stop | Redo Step 6 for that servo |
| Servos twitch or do nothing | No common ground | Uno GND → rail − |
| Uno restarts mid-run | Uno sharing the servo supply | Uno on its own 9 V battery |
| Wrist stops short of 180° | MG90S pulse range | `WRIST_MIN_US` / `WRIST_MAX_US` 500 / 2500 (already set) |
| Rail drops below ~5.5 V | Weak adapter / no capacitor | Check 5.8 V under load, fit the 1000 µF |
| Can drops instead of being set down | Lift Down too high | Lower `LIFT_DOWN` a little |
| Claw scrapes the base at the end of the flip | Lift too low | Raise `LIFT_UP` 1–2 mm |

## Files

- **3D model of the whole robot, every cable drawn:** [robot.html](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/robot.html)
- **Why every part is the way it is:** [design story](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/design.html)
- **CAD (STEP, opens in SolidWorks / Fusion):** [`cad/step/`](../cad/step)
- **2D drawings:** [Drawings.pdf](../Drawings.pdf)
- **Code:** [`firmware/robot/robot.ino`](../firmware/robot/robot.ino), [`firmware/calibrate/`](../firmware/calibrate)
