// Shared design story: museum cards (3D page clicks + design page) and the circuit Q&A.
const SCREW = { t: "Screws", what: "#6-32 and #8-32 machine screws, M2 servo screws", why: "Machine screws straight into printed pilot holes: they cut their own thread in PETG.", not: "No nuts or heat-set inserts: fewer parts, nothing to melt in, and every screw can be reached with a screwdriver in the build order (checked in CAD)." };
const INFO = {
  base: { t: "Base with bearing tower", what: "Printed PETG, 152 mm wide, ballast pockets in the corners",
    why: "Holds the turntable servo AND a 6807 ball bearing in a 28 mm tower. The sector where the arm and can sweep is cut away so nothing collides.",
    not: "A flat plate with the servo carrying the arm was rejected: the MG996R's output shaft would take the bending load of the whole column.",
    also: "Holes: a cable hole beside the tower and a cable exit in the front wall, so the wires go inside instead of around." },
  bearing_6807: { t: "6807 ball bearing (35 × 47 × 7)", what: "Bought", why: "Carries the turret's weight and tipping moment, so the turntable servo only has to turn it.",
    not: "A lazy-Susan bearing is bigger and wobblier; a printed bushing would add friction and play at 127 mm reach.", also: "It's why a single horn screw pattern can drive the turret without breaking the servo." },
  turntable_servo_MG996R: { t: "Turntable servo: MG996R", what: "Metal gears, ~10 kg·cm, signal D9", why: "Turns the whole column ~90° (TURN_START 180 → TURN_TARGET 87). Its torque swings the column's inertia smoothly and holds it against the can's reach.",
    not: "An MG90S here would be at its limit; a stepper would need a driver board and homing; a DC motor + encoder needs feedback code.", also: "It's powered straight from the buck terminals, not the breadboard: it draws the most current." },
  turntable_horn: { t: "MG996R round horn", what: "From the servo bag, screwed to the turret plate's boss", why: "The turret plate has a 9.54 mm boss built in, so the horn sits flat at the right height: no separate spacer, no glue.",
    not: "Printing a spline into the plate: printed teeth this small don't grip." },
  turret_plate: { t: "Turret plate", what: "Printed, D-shaped", why: "Joins everything that turns: hub in the bearing, horn underneath, rods and spine on top.",
    also: "The notch at the back is the cable path: the bundle drops through it and loops to the base hole, so the 90° turn bends the loop instead of pulling the plugs." },
  spine: { t: "Spine", what: "Printed column behind the rods · 8 mm servo bracket with a gusset", why: "Holds the lift servo and the top cap, and ties the rod tops together so they stay parallel. The servo bracket is open at the front (the carriage passes 2 mm in front of it) so the servo slides in plug first; the first 4 mm bracket bent, so it is now 8 mm thick (~8× stiffer) with a gusset into the wall.",
    also: "The rectangular window in its back wall is for the lift servo's lead and the other bundles: they go through it and down the back.", not: "A spine-less design (rods only) would let the rods splay and the carriage bind." },
  rod_L: { t: "Guide rods (6 mm steel, uncut)", what: "Two rods, ~10 cm sticking out above the cap", why: "Steel rods + linear bearings give a straight, low-friction lift with almost no play.",
    not: "Cutting them to length needs a hacksaw and deburring: the top cap's holes go all the way through instead, so the uncut rods just poke out.", also: "Tape or foam on the tops for transport." },
  top_cap_through: { t: "Top cap (through holes)", what: "Printed", why: "Clamps the rod tops to the spine. Its holes go through so the rods don't have to be cut.",
    not: "Blind holes (the first version) needed rods cut to exactly 112 mm." },
  carriage_arm: { t: "Carriage arm", what: "Printed on its side for strength, 5 walls, gussets", why: "Slides on the rods and holds the wrist servo out over the can.",
    not: "The first carriage snapped at the arm: this one is printed on its side so the layers run along the arm, not across it.", also: "Bearings: 3 of 4 is fine: keep a full pair (top + bottom) on one rod so it can't tip." },
  LM6UU_L1: { t: "LM6UU linear bearings", what: "Bought, pressed into the carriage", why: "Rolling balls on the rods: friction ~10× lower than a printed slide.",
    not: "A printed slide was analysed and rejected: with the arm's load 41 mm in front of the rods it would jam (drawer effect, 2μe/L = 0.55 vs 0.018).", also: "One lost? Keep the pair on one rod, one on the other." },
  lift_servo_MG90S: { t: "Lift servo: MG90S", what: "Metal gears, signal D10", why: "Small enough to sit in the spine, metal gears for the constant load of the carriage.",
    not: "A rack and pinion would need a printed rack and more height; a leadscrew + stepper is slow and needs a driver.", also: "It overheated once: the horn was on a tooth that drove the carriage into the top. The fix was the horn position, not a new servo." },
  lift_crank: { t: "Lift crank (single-arm horn)", what: "Bagged horn, link in the 17.4 mm hole", why: "Servo + crank + link = a slider-crank: the servo's rotation becomes the carriage's straight lift.",
    not: "Too far down (past ~51° below horizontal) the crank and link line up and lock like a straight knee: that's why it sits ~20° below at the bottom.", also: "~34° of servo swing = ~10 mm of lift: enough to flip the can (~6 mm needed)." },
  lift_link: { t: "Lift link", what: "Printed, 2 notches = the 11.2 mm one", why: "Connects the crank to the carriage; turns freely on both screws.",
    not: "Three lengths were printed because the horn hole hadn't been measured; with the 17.4 mm hole all three work at a slightly different horn angle." },
  wrist_servo: { t: "Wrist servo: MG90S", what: "Signal D6, on the carriage", why: "Rolls the whole claw 180° about the can's centre line: upright → upside down (WRIST_UP 7 → WRIST_FLIP 180).",
    not: "Flipping with the turntable or a second arm would need far more parts; a 360° servo can't hold a position.", also: "Its lead has a loop over to the spine so the lift can move it." },
  wrist_horn: { t: "Wrist horn", what: "Cross horn, long arms cut to 11 mm", why: "Bolts the claw frame's flange to the wrist servo." },
  gripper_frame_v2: { t: "Gripper frame", what: "Printed · outer tab post widened (6.8 mm wall round the screw)", why: "Holds the gripper servo over the left finger and the axle for the right finger.",
    not: "An earlier frame's outer tab post snapped when its support was pried off: this one grows both posts from solid ribs so no support is needed.", also: "The servo window is open to the front so servo + finger slide in as one unit." },
  gripper_servo_SG90: { t: "Gripper servo: SG90", what: "Signal D5", why: "The squeeze needed is tiny (~0.4 N per arm to hold an empty can): an SG90 is plenty and light.",
    not: "An MG90S is stronger than needed and more likely to dent the can; a solenoid can't hold a partial position for the release." },
  gripper_horn: { t: "Single-arm horn in the finger", what: "SG90 bag horn, whole", why: "Servo → finger → horn: the horn's own moulded teeth grip the spline, and the arm sits in a pocket in the left finger that carries the torque.",
    not: "A printed spline socket (an earlier try) didn't grip: the spline's 0.3 mm teeth are smaller than the printer can make." },
  finger_L_v2: { t: "Left finger (driven)", what: "Printed flat, deep 12-tooth gear", why: "Driven by the servo; its gear drives the right finger so both close together.",
    not: "Two servos (one per finger) would double the wiring and need synchronising; a single moving finger pushes the can off-centre." },
  finger_R_v2: { t: "Right finger (follower)", what: "Printed flat, deep gear, #6 axle", why: "Deep 3.4 mm teeth stay meshed even with play; the first shallow gears skipped.",
    not: "Rubber-band linkages: no fixed opening, can't be calibrated." },
  axle_R: { t: "Right finger axle", what: "#6-32 screw", why: "A screw as an axle: cheap, and the finger's bore is printed oversize so it turns freely." },
  can_bumper: { t: "Can bumper", what: "Silicone strip", why: "The can is placed against it, so every grip starts from the same spot." },
  test_can: { t: "The can", what: "12 oz Coke can, empty (122 × 66 mm)", why: "Start upright at the start mark, end upside down at the target ~90° away at ~5 in.",
    also: "New can? The calibration page works out the grip height and lift for any can size." },
  electronics_tray: { t: "Electronics tray", what: "Printed, slides under the base", why: "Everything electrical in one tray: Arduino, buck, breadboard, battery. Lifts out for fixing, two screws.",
    not: "Electronics on top of the base would be inside the arm's sweep." },
  arduino_uno: { t: "Arduino Uno", what: "Runs concept_a.ino · powered by the 9 V battery on its barrel jack", why: "Required by the assignment (Uno or similar). The Servo library drives 4 servos from any pins. Pins: D9 turntable, D10 lift, D6 wrist, D5 gripper (servo signals plugged straight in), D4 button, D13 LED; D0/D1 left free for USB serial.",
    not: "A servo driver board (PCA9685) isn't needed for 4 servos; an ESP32 adds Wi-Fi nobody asked for.", also: "Calibration numbers are pasted into the code and flashed once: then it runs on the button alone." },
  buck_XL4015: { t: "Buck converter (XL4015)", what: "12 V in → 5.8 V out, 5 A · stands on its edge next to the power rails", why: "Steady 5.8 V for the servos even when they stall (SPICE: servos stay ≥ 5.5 V).",
    not: "A 5 V 4 A adapter direct scored 6/9 vs 7/9; AA packs and 9 V batteries sag under servo current. The LIZVOR set to 5.8 V works for testing, the buck is safer for the demo." },
  mini_breadboard: { t: "Breadboard + power rails", what: "Half-size 400-point (82.5 × 54.6 mm): rows 1–30, columns a–j, + / − rails on both sides", why: "Power only: + rail = 5.8 V, − rail = GND; each servo's red / brown jumper goes in the rails, the capacitor across them, and the START button is the one part in the middle. Signals skip the board and go straight to the Uno. 13 jumpers in all.",
    not: "A panel-mounted button was the first plan: on the breadboard it's one less part. A soldered perfboard is neater but can't be changed while calibrating.", also: "The MG996R's power skips the breadboard (2.5 A stall > ~1 A per contact): only its orange signal comes here." },
  capacitor_1000uF: { t: "1000 µF capacitor", what: "Across the servo rail: long leg (+) in L+23, short striped leg (−) in L−23", why: "A local reservoir: servo start-up spikes last milliseconds, faster than the buck reacts, so the capacitor supplies them and the rail doesn't dip and twitch the other servos.", not: "Bigger isn't better here: 1000 µF covers the spikes; a 100 µF would be too small for the MG996R. Optional while testing, fitted for the final runs." },
  dc_jack: { t: "12 V power jack", what: "On the front panel", why: "Servo power in, to the buck. Unplug it for transport." },
  battery: { t: "9 V battery (Arduino only)", what: "With a snap clip + 5.5 × 2.1 mm barrel plug", why: "The Arduino gets its own supply, so a servo stall can never brown it out or reset it mid-run. ~9 h of use.",
    not: "Running the Uno from the servo supply: a stall drops the rail and resets the sequence. USB only: then it can't run away from the laptop.", also: "Grounds are still joined (rail − to Arduino GND): the servo signals need a common reference." },
  button: { t: "START button", what: "12 mm tactile switch on the breadboard, D4 → GND", why: "The assignment allows one start and no other human input: one press runs everything, a second press (can removed) goes home.",
    not: "An IR remote needs a receiver, a library and a battery, and stray IR could start it; a timer start can't be controlled at the demo." },
  led: { t: "Status LED + 220 Ω", what: "Plugged straight into the Uno's header: resistor in D13 → LED long leg (+); LED short leg (−, flat side) in the GND next to it", why: "Off = waiting, blinking = moving, on = done: you see the state without a laptop. D13 and GND are neighbours on the header, so it needs no jumper and no breadboard space.", not: "On the breadboard it would need a jumper from D13 and a spot in the middle; the Uno's own 'L' LED shows the same thing but is small and under the arm." },
  cable: { t: "Servo cables", what: "Orange signal, red +, brown −", why: "Each lead goes through the holes made for it: spine window → turret notch → base hole → inside the base → front exit → tray.",
    not: "Running them outside the robot: they snag on the arm's sweep and get pulled during transport.", also: "Loops at every moving joint; zip ties on the spine." },
  tie: { t: "Zip ties", what: "Small, black", why: "Hold the bundle to the back of the spine and at the tray so a tug can't pull a plug." },
};
["LM6UU_L2", "LM6UU_R1", "LM6UU_R2"].forEach(k => INFO[k] = INFO.LM6UU_L1); INFO.rod_R = INFO.rod_L;

const CIRCUIT_QA = [
 {
  "q": "Why not plug the robot straight into the wall outlet?",
  "a": "The outlet is 120 V AC; servos need 4.8–6.0 V DC and the Arduino 7–12 V DC on its jack. The 12 V adapter does the dangerous part (isolates mains, rectifies to DC) in a closed, certified box, so nothing on the robot ever carries mains."
 },
 {
  "q": "Why a buck converter, not the 12 V straight to the servos?",
  "a": "12 V would burn the servos (rated 6.0 V max). A buck steps it down efficiently (~90 %): at 2 A it wastes ~1 W. A linear regulator (7805) would burn (12 − 5.8) × 2 A ≈ 12 W as heat and is limited to ~1 A. The buck is adjustable, so it's set to exactly 5.8 V, and it holds that under load (simulated: servos stay ≥ 5.5 V during a stall)."
 },
 {
  "q": "A power source isn't just a voltage: why does current matter too?",
  "a": "Every supply has two limits: the <b>voltage</b> it holds and the <b>current</b> it can deliver before that voltage collapses. The servos need 5–6 V <i>and</i> up to ~1.7 A (one MG996R stalled) plus millisecond start-up spikes. A source with the right voltage but too little current (a 9 V battery, the Arduino's 5 V pin, a weak USB port) sags as soon as the servos pull: they jitter, lose torque, and the Arduino may reset. So pick a supply by both numbers: voltage within the servos' rating, current rating above the worst case with margin (2–3 A here)."
 },
 {
  "q": "Do we still need the buck if the LIZVOR adapter is adjustable?",
  "a": "Not strictly. The buck was added when the plan was a fixed 12 V adapter. The LIZVOR (3.5–24 V, 2 A) can be set straight to 5.8 V. Without the buck: fewer parts, but only 2 A for the servos (worst case 1.7 A: tight) and a bumped knob sends the new voltage straight to every servo. With the buck from 12 V: ~3.5 A available (12 V × 2 A at ~85 %) and the buck keeps 5.8 V out even if the adapter knob moves anywhere from ~7 to 24 V. Test for dropping it: LIZVOR at 5.8 V, knob taped, 1000 µF cap on the rail, 5 full runs with a meter on the rail: never below ~5.5 V and no jitter or reset."
 },
 {
  "q": "Is the buck there to smooth out the adapter's fluctuation?",
  "a": "Only as a side effect. A buck regulates its output, so slow drift or ripple on its input is removed as long as the input stays ~2 V above the output. But the LIZVOR is already a regulated switching adapter. The fluctuation that actually causes trouble is the millisecond dip when a servo starts or stalls, which is faster than either the buck or the adapter can react: the <b>1000 µF capacitor</b> handles that, so it stays in every version of the circuit."
 },
 {
  "q": "If we buy a fixed adapter, which one?",
  "a": "With the buck: <b>12 V DC, 2 A minimum (3 A better)</b>, UL/ETL listed, either with bare 'pigtail' leads (CCTV / LED-strip supplies) or a normal 5.5 × 2.1 mm barrel plug + a $1–3 female barrel-to-screw-terminal adapter (easier to swap). Check polarity and ~12 V with the meter before connecting. Without the buck: a fixed <b>6 V 3 A</b> (or 5 V 3 A) adapter straight to the servo rail: no buck, no knob to bump."
 },
 {
  "q": "Can a 9 V battery power the servos through the buck?",
  "a": "No: it has the voltage but not the current. A 9 V (PP3) battery is comfortable at ~0.1 A and gives 0.5–1 A only briefly with big sag; the servos need 1.7 A worst case plus spikes. Under load it drops to 6–7 V, below the ~7.5 V the buck needs to hold 5.8 V, so the rail sags and the servos jitter; it would also be flat in minutes (~500 mAh). Sharing the Uno's 9 V battery is worse: every servo spike would reset the Arduino. Cordless options that work: a USB power bank (5 V 2–3 A, cut cable red + / black − straight to the rail, no buck), 4× AA NiMH (4.8 V, no buck), or 6× AA → buck."
 },
 {
  "q": "Why 5.8 V and not 5.0 or 6.0?",
  "a": "Servo torque and speed rise with voltage, so near the 6.0 V top is best, but 6.0 leaves no margin for ripple or a knob drifting. 5.8 V gives almost full torque with 0.2 V of headroom. Below ~4.8 V the servos get weak and jittery."
 },
 {
  "q": "Why not power the servos from the Arduino's 5 V pin?",
  "a": "That pin can give ~0.5 A on USB (~0.8 A from its regulator). One MG996R can pull 2.5 A when it stalls; four servos starting together pull more. The 5 V line would sag, the Arduino would reset mid-run, and its regulator or the laptop's USB port could be damaged."
 },
 {
  "q": "Why a separate 9 V battery for the Arduino?",
  "a": "So a servo stall can never brown out the brain. If the Arduino shared the servo supply, a dip during a stall restarts the sequence half-way. The battery is also why it runs without the laptop (assignment: operated by the microcontroller). ~9 h of use."
 },
 {
  "q": "Why the barrel jack, not the 5 V or VIN pins?",
  "a": "9 V must go through the Arduino's on-board regulator, which needs ≥ 7 V: the barrel jack (or VIN) feeds it, with reverse-polarity protection on the jack. The 5 V pin bypasses the regulator: 9 V there destroys the board. The jack + snap-clip plug can't be put in backwards."
 },
 {
  "q": "Why join the grounds if the supplies are separate?",
  "a": "A servo signal is a voltage measured against ground. Without a shared ground the servo can't read the Arduino's pulses: they twitch or ignore commands. Only the grounds are joined; the + sides stay separate."
 },
 {
  "q": "Why the 1000 µF capacitor?",
  "a": "When a servo starts it pulls a big current spike for milliseconds, faster than the buck can react, and the wires add resistance. The capacitor is a small local reservoir right on the servo rail: it supplies the spike so the rail doesn't dip and make the other servos twitch. Striped leg to −; 16 V+ rating for the 5.8 V rail."
 },
 {
  "q": "Why does the MG996R go straight to the buck terminals?",
  "a": "It's the biggest load (up to 2.5 A stalled). Breadboard contacts are rated ~1 A and have resistance; that current through them drops voltage and heats the contacts. The small servos (≤ 0.7 A each) are fine on the breadboard rail."
 },
 {
  "q": "Why those pins: D9, D10, D6, D5, D4, D13?",
  "a": "The Servo library can drive any digital pin. D0/D1 are avoided: they're the USB serial line to the laptop. D9/D10 lose analogWrite when Servo runs (same timer), which this robot doesn't need. D13 has the on-board LED, so the status LED is mirrored on the board. D4 is a plain input for the button. D5/D6 are spare digital pins next to each other for the claw servos."
 },
 {
  "q": "Why is the button wired D4 → button → GND with no resistor?",
  "a": "The code turns on the Arduino's internal pull-up (INPUT_PULLUP): D4 reads HIGH when idle and LOW when pressed. No external resistor, no floating input, and it's debounced in software so one press = one start."
 },
 {
  "q": "Why 220 Ω for the LED?",
  "a": "(5 V − ~2 V LED drop) / 220 Ω ≈ 14 mA: bright, under the LED's 20 mA and the pin's 20 mA comfort limit. Without it the LED and the pin would be overloaded."
 },
 {
  "q": "Why do the servos switch on one at a time?",
  "a": "At power-up each servo jumps to its start angle at full current. All four at once ≈ 4.7 A, over the 2 A adapter. The firmware attaches them 0.3 s apart (≈ 1.5 A peak), and the moves are eased (slow start/stop) so the current stays low and the can isn't shaken."
 },
 {
  "q": "Why a breadboard and jumpers, no soldering?",
  "a": "Everything can be changed or fixed at school with no tools: swap a servo, move a wire, replace the button. The rails make the servo power bus; tape and zip ties keep it from shaking loose in the car."
 },
 {
  "q": "What wasn't added, and why?",
  "a": "<b>Fuse:</b> the 2 A adapter limits current itself. <b>Servo driver board (PCA9685):</b> not needed for 4 servos. <b>Power switch:</b> unplugging the jack and clip does the same, one less part. <b>Wireless start:</b> rejected (see the START button card)."
 }
];

// Groups for the design page (museum rooms)
const ROOMS = [
  ["Motion: turn", ["base", "bearing_6807", "turntable_servo_MG996R", "turntable_horn", "turret_plate"]],
  ["Motion: lift", ["spine", "rod_L", "top_cap_through", "carriage_arm", "LM6UU_L1", "lift_servo_MG90S", "lift_crank", "lift_link"]],
  ["Motion: flip + grip", ["wrist_servo", "wrist_horn", "gripper_frame_v2", "gripper_servo_SG90", "gripper_horn", "finger_L_v2", "finger_R_v2", "axle_R", "can_bumper", "test_can"]],
  ["Electronics", ["electronics_tray", "arduino_uno", "buck_XL4015", "dc_jack", "battery", "mini_breadboard", "capacitor_1000uF", "button", "led"]],
  ["Wiring", ["cable", "tie"]],
];

// ---------------- breadboard: the circuit's nets placed hole by hole (same data for the 2D mock-up and the 3D tray)
// Board: HALF-SIZE 400-point breadboard (82.5 x 54.6 mm, like the user's): rows 1-30, columns a-e | gap | f-j
// (each half-row of 5 holes is one node), + / - rails down both long sides (25 holes each, in groups of 5).
// Nets from the circuit (EE/ltspice/concept_a.asc, docs/04_wiring.md): 5V8 (servo +), GND, D4, D5, D6, D9, D10, D13.
const BB = {
  rowsN: 30, cols: "abcdefghij", pitch: 2.54, railN: 25,
  // 3D placement on the tray (mm): long side along y, row 1 nearest the base. ONE rail pair only (the far one is snapped off):
  // the L rails on the Uno + buck side, − on the outside edge (nearest the arm's centre line), + inside it. Outline x 15.5..59.3
  cx: 42.8, y1: -86.0, z: 12.6, outline: [15.5, 59.3, -164.0, -81.5],
  rails: { "L-": -20.3, "L+": -17.8 },                                // x offset from the centre line
  parts: [
    { id: "button", holes: ["e16", "f16", "e18", "f18"], label: "START button, straddles the gap (rows 16-18)" },
    { id: "cap", holes: ["L+23", "L-23"], label: "1000 µF capacitor across the power rails: long leg (+) L+23, short leg / stripe (−) L−23" },
  ],
  // [net, from, to, colour, how]   holes: a1..j30, L+1..L+25 / L-1..L-25 (the one rail pair), or a terminal / pin name
  // Each servo plug is FEMALE: a male-to-male jumper goes into each of its 3 sockets (red → + rail, brown → − rail,
  // orange → a row next to it); a short jumper takes the signal from that row to the Uno. The LED + 220 Ω plug straight into the Uno.
  wires: [
    ["5V8", "buck OUT+", "L+1", "r", "short wire from the screw terminal"], ["GND", "buck OUT−", "L-1", "k", "short wire from the screw terminal"],
    ["5V8", "lift red", "L+3", "r", "M-M jumper"], ["GND", "lift brown", "L-3", "b", "M-M jumper"], ["D10", "lift orange", "a3", "o", "M-M jumper"], ["D10", "b3", "Uno D10", "o", "short M-M jumper"],
    ["5V8", "wrist red", "L+5", "r", "M-M jumper"], ["GND", "wrist brown", "L-5", "b", "M-M jumper"], ["D6", "wrist orange", "a5", "o", "M-M jumper"], ["D6", "b5", "Uno D6", "o", "short M-M jumper"],
    ["5V8", "gripper red", "L+7", "r", "M-M jumper"], ["GND", "gripper brown", "L-7", "b", "M-M jumper"], ["D5", "gripper orange", "a7", "o", "M-M jumper"], ["D5", "b7", "Uno D5", "o", "short M-M jumper"],
    ["D9", "turntable orange", "a9", "o", "M-M jumper"], ["D9", "b9", "Uno D9", "o", "short M-M jumper"],
    ["D4", "a16", "Uno D4", "g", "M-M jumper"], ["GND", "a18", "L-15", "k", "M-M jumper"],
    ["GND", "L-25", "Uno GND (power header)", "k", "M-M jumper"],
  ],
  offboard: [
    "LED + 220 Ω straight in the Uno's header (D13 and the GND beside it are neighbours): one resistor leg in D13 (a resistor has no direction), its other leg twisted to the LED's LONG leg (+, anode); the LED's SHORT leg (−, cathode, the flat side of the rim) in GND. LED backwards = it just stays dark, no damage: turn it round. No jumper, no breadboard.",
    "1000 µF capacitor: LONG leg (+) → L+23, SHORT leg (−, the side with the stripe of − signs) → L−23. Backwards it heats up and can bulge or pop: check before power-on.",
    "START button (4 legs): straddles the gap, legs in e16 / e18 / f16 / f18. The legs on the same side are always connected; if it reads as always pressed, turn it 90°.",
    "Turntable MG996R red / brown → buck OUT+ / OUT− screw terminals (its lead is cut for this); only its orange gets a jumper (row 9 → D9).",
    "9 V battery (lying flat behind the Uno) → snap → barrel plug in the Uno's jack.",
  ],
  notes: [
    "17 male-to-male jumpers in all (3 per small servo + 1 turntable signal into the board, 4 short signal jumpers board → Uno, 2 for the button, 1 ground link) + 2 wires from the buck terminals.",
    "Signals go through the board, not straight to the Uno: every servo plug ends on the board (L, W, G, T in rows 3, 5, 7, 9) and 4 short, equal jumpers (b3 → D10, b5 → D6, b7 → D5, b9 → D9) run side by side to the Uno. Neater, a servo swaps at the board only, and a moving cable never pulls on the Uno header. Electrically the same: the signal draws < 1 mA, so 2 extra contacts drop < 0.05 mV.",
    "Each servo's plug is female, so a male-to-male jumper goes into each socket: red → + rail, brown → − rail, orange → column a of its row (3 lift, 5 wrist, 7 gripper, 9 turntable).",
    "One rail pair only (the far pair is snapped off to save space), on the Uno side, right next to the buck; − is the outer line: + = 5.8 V, − = GND. The buck stands on its edge between the Uno and the breadboard, so its OUT terminals are ~2 cm from the rails. Nothing from the Arduino's 5 V goes on the board; only GND is shared (rail − → Uno GND on the power header).",
    "Only the START button uses the middle: it straddles the gap; D4 on row 16, GND on row 18 → − rail (both jumpers on the Uno side).",
    "The MG996R's red / brown go to the buck terminals (2.5 A stall > ~1 A per breadboard contact).",
  ],
};
function bbHole(h) {                       // hole name -> 3D position on the tray (x, y, z)
  const P = BB.pitch;
  if (/^(L?[+-])\d+$/.test(h)) { const m = h.match(/^(L?[+-])(\d+)$/), k = +m[2], row = k + Math.floor((k - 1) / 5);   // groups of 5, one row gap
    return [BB.cx + BB.rails[m[1]], BB.y1 - (row - 1) * P * 30 / 29, BB.z]; }
  const ci = BB.cols.indexOf(h[0]), row = +h.slice(1);
  const dx = ci < 5 ? -3.81 - (4 - ci) * P : 3.81 + (ci - 5) * P;
  return [BB.cx + dx, BB.y1 - (row - 1) * P, BB.z];
}
