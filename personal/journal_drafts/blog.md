# Building a Can Flipping Robot Arm: what went wrong, and what I learned

*ME 2331/L, fall 2026. Final grade: A+.*

![Photo: the finished robot next to a can](images/01_finished_robot.jpg)

The brief sounded simple: an Arduino robot has to pick up an empty soda can standing upright, turn it **upside
down**, and set it down **free-standing about 90° around the robot, 5 inches out**. One button press, no hands
after that.

This is the story of how it got built: the design, the parts that didn't fit, the servos that "didn't work"
(they did), the power supply I stopped needing, and the setup tricks that finally made it repeatable.
If you just want to build one, the step-by-step guide is in [guide.md](guide.md).

---

## 1. Picking a design

I sketched four ideas and animated each one before printing anything:

| Concept | Idea | Why not (or why) |
|---|---|---|
| **A · claw + wrist + turntable** | A small crane: grab, lift, roll the claw 180°, swing 90°, set down | **Chosen**: every move is one hobby servo, testable on its own |
| B · cradle + drag | Flip the can in a cradle, then drag it round on its rim | Dragging an upside-down can is begging for it to tip |
| C · multi-joint arm | A pincer on a 3-joint arm with inverse kinematics | Hard to tune, small errors add up at 5 in |
| D · mirror flip | Flip it over a pivot like a see-saw | Hard to make the can land standing |

![Concept animations](images/motion_study.gif)

The first motion study already taught one thing: **you have to lift before you flip.** Rolling the can about
its own centre swings its corners below the table, so it digs in. The CAD showed the can dipping about 6 mm
mid-flip, so the carriage lifts 10 mm first.

![Without the lift, the can hits the table](images/motion_study_no_lift.gif)

**The final design, from the bottom up:**

- a printed **base** with a 6807 ball bearing, so the turntable servo only turns the arm and never carries it;
- an **MG996R** turntable servo under a printed **turret plate**;
- a **spine** with two 6 mm steel rods; a **carriage** rides them on 4 LM6UU linear bearings,
  lifted by an **MG90S** through a little crank and link;
- an **MG90S wrist** on the carriage that rolls the whole claw 180°;
- a **geared claw**: one **SG90** turns the left finger, and the gears close the right finger by the same amount,
  so the can is always centred.

## 2. The first prints didn't fit

![Photo: first printed parts, holes too small](images/02_first_prints.jpg)

The first batch came off the printer and **nothing pressed together**. The rods wouldn't go into their holes,
the bearings wouldn't seat, screws wouldn't start. I measured every hole with calipers: they all printed
**about 1.05 mm smaller than the CAD**. That's normal for FDM: plastic squishes inward on small holes. Every
printer is a bit different.

**What I did:** made a one-piece **tolerance gauge**, printed it in about 1 h 20, and measured that instead of
whole parts. Then I changed the hole sizes in the CAD once, so every part regenerated with the corrected holes.

> **Lesson:** print a small fit test before a 12-hour plate. Holes print small; press fits need tuning on *your*
> printer.

## 3. The turntable servo sat 5 mm too low

![Photo: the horn boss under the turret plate](images/03_horn_boss.jpg)

With the base printed, the MG996R's spline stopped **5 mm short** of where the turret plate expected the horn.
The CAD's servo model was taller than the real one.

Sanding 5 mm off the blocks inside a finished base was not an option, so:
1. **First fix:** a printed **5 mm spacer** under the horn.
2. **Better fix:** I measured the real stack (horn top 7.6 mm below the bearing top) and gave the **turret plate
   a built-in horn boss**, 9.54 mm tall. The horn now screws **straight to the plate**: one part instead of
   horn + spacer + plate.

> **Lesson:** model bought parts from *your* parts, not the datasheet drawing. A caliper beats a PDF.

## 4. Parts that broke, and how they changed

| Part | What happened | Fix |
|---|---|---|
| **Carriage arm** | Snapped at the arm once | Reprinted on its side (layers along the arm), gussets, 4 walls |
| **Gripper frame** | The outer screw post for the SG90 split along its layers. Only **2.3 mm** of plastic around the screw | **v5**: outer strip widened, now **6.8 mm** of wall (3×). The inner post alone still holds the servo if it ever breaks again |
| **Spine bracket** | The lift servo's top bracket **bent**: a 4 mm cantilever pulled sideways by the tab screw | **8 mm thick** (about 8× stiffer), taller bars, a **gusset** to the spine wall |
| **Claw horn** | A full round horn hit the servo post | Ended on the **single-arm horn** dropped into a pocket in the left finger |

![Photo: old vs new gripper frame / spine](images/04_broken_vs_new.jpg)

**Fitting the new spine:** the bracket stays **open at the front**, so the lift servo slides in from the side,
**plug end first**, and its cable never has to bend. Small detail, but it's the difference between a 30-second
swap and pulling the whole column apart.

I also lost **one of the four carriage bearings**. With three, keep a pair on one rod and one on the other: it
still slides fine.

> **Lesson:** a screw post on the edge of a part is the weak point. Give it wall, and print it so the screw pulls
> *across* layers, not between them.

## 5. "The servo is broken" (it wasn't)

![Photo: servos off the robot on the bench](images/05_bench_servos.jpg)

This was the most confusing week. On the robot:
- the **lift** went **up whatever number I sent**;
- the **gripper** only ever **opened**;
- the lift servo got **too hot to touch**.

I swapped servos. Same thing. So I took the lift and gripper off and ran them **on the bench, horn on, nothing
attached**: every servo went to every angle perfectly. The servos were fine.

**The real cause was the horn.** A servo horn goes on a splined shaft with about 20 teeth, so you can press it
on at any of ~20 angles. Mine were on the "wrong" tooth: the angles the code asked for were past the point where
the mechanism hits its stop. The servo pushed against the stop, couldn't get there, and **stalled**. A stalled
servo draws its full current and heats up. And because it never reached the target, it *looked* like it ignored
the number.

> **Lesson:** "it only goes one way" and "it gets hot" almost always mean the servo is fighting a hard stop.
> Test the servo off the robot first.

### What else I learned about hobby servos

- **0–180 isn't 0–180°.** The numbers are pulse widths, not true angles, and each horn sits on its own tooth. So
  I stopped writing "90" and "180" in the code and used the **raw numbers I measured** on this robot:
  turntable 180 → 87, lift 139 → 52, wrist 7 → 180, gripper 20 / 100 / 60.
- **"Up" can be the smaller number.** On my lift, up is 52 and down is 139. Direction depends on how the servo is
  mounted. Test it, don't assume.
- **The wrist needed a wider pulse.** The MG90S only reached a full 180° with a 500–2500 µs pulse range (the
  Arduino default is 544–2400).
- **A limp servo can be pushed by hand,** and when it's powered again it jumps back to the last commanded angle.
  So the code attaches the servos **one at a time, 0.3 s apart**, and the calibration sketch **goes limp after
  8 seconds** of no commands. Nothing can sit stalled and cook.

## 6. My horn setup method: digital reference → physical fit

![Photo: fitting the lift horn with the laptop page open](images/06_horn_setup.jpg)

Out of that mess came the trick that made everything repeatable. **Send the servo to a known number first, then
put the horn on to match a picture, then check which way it turns.**

1. **Horn off.** Push the mechanism to its rest position by hand (carriage at the bottom, claw wide open).
2. **Send a reference number** from the laptop: the servo holds it. I use the **middle of the range (90) for the
   lift**, so there's room both ways, and **fully open (20) for the gripper**.
3. **Press the horn on** at the tooth closest to the picture (lift: pointing toward the rods, about 20° below
   horizontal). Centre screw.
4. **Direction test:** nudge +5 a few times. Does it go the way you expect? If not, the "up" direction is the other
   sign: note it, don't re-horn.
5. **Find the real end points** in 1° steps (down = resting and quiet, no hum; up = the 10 mm tape mark), and
   **save them**.

I built two little web pages to do this from the laptop over USB, with live pictures:
[horn setup](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/horn_setup.html) and
[lift calibration](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/lift_cal.html).

The lift was the last one fixed. Its horn's link hole turned out to be **17.4 mm** from the centre (not the 14 I'd
designed for), which gives **10 mm of lift for about 34° of horn swing**. I re-horned it at the middle of the
range and it's been quiet and cool ever since.

## 7. Power: do I really need a buck converter?

![Photo: the tray: Uno, breadboard, battery, terminal block](images/07_tray.jpg)

The original plan was a **12 V adapter → XL4015 buck converter → 5.8 V** for the servos. The servos (SG90 / MG90S)
are rated about **4.8–6 V**, so 12 V straight in would burn them. Then I noticed my adapter (a LIZVOR) is
**adjustable, 3.5–24 V**. Set to 5.8 V, it can feed the servos **directly**. So why the buck?

**What I learned: a supply has two limits, voltage and current.**

| | Adapter at 5.8 V, no buck (what I built) | 12 V + buck |
|---|---|---|
| Normal run | ~0.6 A, fine | fine |
| Power-up | ~1.5 A of 2 A, OK | OK |
| Turntable blocked (stall, 2.5 A) | over 2 A: the voltage sags until it's freed | ~3.5 A available |
| Knob bumped | every servo gets the new voltage, so **tape the knob** | buck still holds 5.8 V |

So the buck only buys headroom in a stall, and protection if the knob moves. Not worth the extra part. I
**skipped it**: meter-check 5.8 V, tape the knob, done.

Other things I learned on the way:
- **A 9 V battery can't run servos.** It has the voltage but only about 0.5–1 A before it sags.
- **The Arduino gets its own 9 V battery**, so a servo stall can never brown it out and restart the sequence
  half-way. Only **GND** is shared between the two supplies (required: the servo signals need a common
  reference).
- **The 1000 µF capacitor** across the servo rail covers the millisecond current spike when a servo starts:
  faster than any adapter can react.
- **The turntable servo's power skips the breadboard** (2.5 A stall > ~1 A per breadboard contact). Its red and
  brown wires screw into the adapter's terminal block.

## 8. The circuit

![Wiring diagram](../docs/wiring/wiring_diagram.png)

- **Pins:** D9 turntable, D10 lift, D6 wrist, D5 gripper, D4 START button (to GND, internal pull-up),
  D13 status LED + 220 Ω.
- **Breadboard:** I snapped off one rail pair, so the remaining **+ / −** rails sit on the Uno side.
  - Every servo plug ends on the board: red → +, brown → −, orange → its own row (3 lift, 5 wrist, 7 gripper,
    9 turntable).
  - **Short jumpers** run from those rows to the Uno, all four side by side.
  - It's neater than running signals straight to the Uno: a servo unplugs at the board only, and a moving cable
    never tugs on the Uno's header.
- **The LED + resistor plug straight into the Uno:** D13 and GND are neighbours on the header, so no jumper is
  needed.
- **Labels:** each servo cable has a tape flag (**T / L / W / G**), and a printed service card on the tray lists
  every connection. [Printable card](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/labels.html).

![Photo: tape flags on the servo cables](images/08_labels.jpg)

> **Design philosophy: repairable, replicable, easy to maintain.** Everything electrical is *taped* to the tray,
> never glued or soldered, and the answer to "which wire is this?" is written on the robot.

## 9. The sequence, and a collision I only found in CAD

![3D robot with every cable](../docs/report_img/cad_flip.png)

Final sequence, one move at a time, each eased in and out so the light can doesn't shake loose:

**grip → lift 10 mm → turn 90° → flip 180° → lower → release (part way) → raise → open**: 9.2 s.
**Press again** with the can removed to go home: **close → wrist upright → lower → turn back → open**.

The LED tells you what's happening without a laptop: **off** at home, **flashing** during the action, **off** at
done, **steady** while going home.

Two orders came straight out of a CAD collision check that runs the real firmware sequence through the parts:
- **Opening fully while flipped at the bottom drives the fingers into the base.** So the claw releases only part
  way, the carriage **raises**, *then* it opens fully.
- **Un-flipping the wrist with the claw open sweeps it through the base.** So homing **closes the claw first**.

The check also found a ~1 mm graze between the gripper frame and the base at the very end of the flip. Lifting
12 mm instead of 10 clears it.

[See it all moving in 3D](https://jackpham-rgb.github.io/can-flip-arm-arduino/web/robot.html): every cable is drawn and
moves with the arm.

## 10. What I'd do differently

1. **Print a fit gauge first**, before any real part.
2. **Measure the bought parts** (servo height, horn hole distances) before designing around them.
3. **Bench-test every servo off the robot** before blaming code or hardware.
4. **Horn setup with a reference number**, from day one.
5. **Give screw posts real wall**, and think about which way the layers run.
6. **Don't add parts "just in case":** the buck converter was a solution to a problem I no longer had.

![Photo: the can landing upside down at the target](images/10_can_landed.jpg)
