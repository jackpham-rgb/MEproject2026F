#include <Arduino.h>
// ME 2331 Project 2 - Concept A: CALIBRATE all 4 servos by hand, slowly, then print the numbers for concept_a.ino.
//
// Wiring: D9 turntable (MG996R), D10 lift (MG90S), D6 wrist (MG90S), D5 gripper (SG90). Servo power from the
// LIZVOR at 5.8 V (no buck), its minus joined to Arduino GND. Arduino on USB.
//
// SAFETY: every servo starts LIMP (no signal) and goes limp again 8 s after the last command (a stalled
// servo burns in minutes). Moves are slow: 1 degree every 20 ms. "x" makes everything limp at once.
//
// Serial Monitor, 9600 baud, line ending "Newline". Commands:
//   t 120   turntable to 120 (slowly)      l 40  lift      w 90  wrist      g 50  gripper
//   t+ t-   that servo 1 degree up / down (same for l w g);  t++ t--  5 degrees
//   x       all limp now                   h     the saved HOME pose, one servo at a time
//   SAVE the current angle of a servo under a name (type it alone):
//     ts = TURN_START    tt = TURN_TARGET    ld = LIFT_DOWN    lu = LIFT_UP
//     wu = WRIST_UP      wf = WRIST_FLIP     go = GRIP_OPEN    gc = GRIP_CLOSED   gr = GRIP_RELEASE
//   r       run the whole sequence ONE MOVE AT A TIME with the saved numbers: press Enter for each move, q to stop
//   ?       print the current angles      v ts 133  set a saved number without moving (used by web/control.html)
//   p       print the saved numbers as the lines to paste at the top of firmware/concept_a/concept_a.ino
//
// The first move of a limp servo jumps it to its last known angle (180/139/7/20 at power-up): hold the arm clear.
//
// Order that works: gripper (go, gc), wrist (wu, wf), lift (ld, lu), turntable (ts, tt), then gr with the
// wrist flipped, then r to walk through it, then p.

#include <Servo.h>

const int PINS[4] = {9, 10, 6, 5};
const char KEYS[4] = {'t', 'l', 'w', 'g'};
const char *const NAMES[4] = {"turntable", "lift", "wrist", "gripper"};
const int LO[4] = {0, 0, 0, 0}, HI[4] = {180, 180, 180, 180};     // full range on every servo (2026-11-30): watch the lift, Esc if it pushes
const unsigned long IDLE_MS = 8000;

// the 9 numbers concept_a.ino needs, starting from its current values
int TURN_START = 180, TURN_TARGET = 87, LIFT_DOWN = 139, LIFT_UP = 52, WRIST_UP = 7, WRIST_FLIP = 180;   // MEASURED 2026-11-30
int GRIP_OPEN = 20, GRIP_CLOSED = 100, GRIP_RELEASE = 60;

Servo sv[4];
int ang[4] = {180, 139, 7, 20};
unsigned long lastCmd = 0;

void attachOne(int i);
void limpAll();
void moveSlow(int i, int to);
void show();
void printConst();
bool waitStep(const __FlashStringHelper *what);
void goHome();
void runSteps();
#line 41
void attachOne(int i) {
  if (sv[i].attached()) return;
  sv[i].write(ang[i]);                                   // angle first: no jump on attach
  if (i == 2) sv[i].attach(PINS[i], 500, 2500);          // wrist: wide pulses so it reaches 180
  else sv[i].attach(PINS[i]);
  Serial.print(F("  ")); Serial.print(NAMES[i]); Serial.print(F(" holding at ")); Serial.println(ang[i]);
}

void limpAll() {
  for (int i = 0; i < 4; i++) if (sv[i].attached()) sv[i].detach();
  Serial.println(F("all limp"));
}

void moveSlow(int i, int to) {
  attachOne(i);
  to = constrain(to, LO[i], HI[i]);
  while (ang[i] != to) {
    ang[i] += (to > ang[i]) ? 1 : -1;
    sv[i].write(ang[i]);
    delay(20);
  }
}

void show() {
  Serial.print(F("NOW  turn ")); Serial.print(ang[0]); Serial.print(F("  lift ")); Serial.print(ang[1]);
  Serial.print(F("  wrist ")); Serial.print(ang[2]); Serial.print(F("  grip ")); Serial.println(ang[3]);
}

void printConst() {
  Serial.println(F("---- paste these over the same lines at the top of concept_a.ino ----"));
  Serial.print(F("const int TURN_START  = ")); Serial.print(TURN_START); Serial.println(F(";"));
  Serial.print(F("const int TURN_TARGET = ")); Serial.print(TURN_TARGET); Serial.println(F(";"));
  Serial.print(F("const int LIFT_DOWN   = ")); Serial.print(LIFT_DOWN); Serial.println(F(";"));
  Serial.print(F("const int LIFT_UP     = ")); Serial.print(LIFT_UP); Serial.println(F(";"));
  Serial.print(F("const int WRIST_UP    = ")); Serial.print(WRIST_UP); Serial.println(F(";"));
  Serial.print(F("const int WRIST_FLIP  = ")); Serial.print(WRIST_FLIP); Serial.println(F(";"));
  Serial.print(F("const int GRIP_OPEN   = ")); Serial.print(GRIP_OPEN); Serial.println(F(";"));
  Serial.print(F("const int GRIP_CLOSED = ")); Serial.print(GRIP_CLOSED); Serial.println(F(";"));
  Serial.print(F("const int GRIP_RELEASE = ")); Serial.print(GRIP_RELEASE); Serial.println(F(";"));
  Serial.println(F("---------------------------------------------------------------------"));
}

bool waitStep(const __FlashStringHelper *what) {         // Enter = do it, q = stop
  Serial.print(F("NEXT: ")); Serial.print(what); Serial.println(F("   (Enter = go, q = stop)"));
  while (Serial.available()) Serial.read();
  unsigned long t0 = millis();
  bool limp = false;
  while (!Serial.available()) if (!limp && millis() - t0 > IDLE_MS) { limpAll(); limp = true; }   // never hold a stall
  String s = Serial.readStringUntil('\n');
  s.trim();
  return !(s.length() && s.charAt(0) == 'q');
}

// HOME in the safe order (same as concept_a's homing): the claw is CLOSED while the wrist turns back and the
// lift goes down (open + flipped near the target hits the base, CAD check)
void goHome() {
  moveSlow(1, LIFT_UP); moveSlow(3, GRIP_CLOSED); moveSlow(2, WRIST_UP);
  moveSlow(1, LIFT_DOWN); moveSlow(0, TURN_START); moveSlow(3, GRIP_OPEN);
}

void runSteps() {                                        // the concept_a sequence, one move per Enter
  if (!waitStep(F("HOME: lift up, close, wrist up, lift down, turntable to start, open"))) return;
  goHome(); show();
  if (!waitStep(F("GRIP: close on the can"))) return;
  moveSlow(3, GRIP_CLOSED); show();
  if (!waitStep(F("LIFT"))) return;
  moveSlow(1, LIFT_UP); show();
  if (!waitStep(F("TURN to the target"))) return;
  moveSlow(0, TURN_TARGET); show();
  if (!waitStep(F("FLIP the wrist"))) return;
  moveSlow(2, WRIST_FLIP); show();
  if (!waitStep(F("LOWER"))) return;
  moveSlow(1, LIFT_DOWN); show();
  if (!waitStep(F("RELEASE"))) return;
  moveSlow(3, GRIP_RELEASE); show();
  if (!waitStep(F("RAISE"))) return;
  moveSlow(1, LIFT_UP); show();
  if (!waitStep(F("OPEN"))) return;
  moveSlow(3, GRIP_OPEN); show();
  Serial.println(F("Sequence done. Take the can away, then h for HOME."));
}

void setup() {
  Serial.begin(9600);
  Serial.println(F("Calibrate: all servos LIMP. t/l/w/g <angle>, t+ t- t++ t--, save: ts tt ld lu wu wf go gc gr, r, p, h, x"));
  show();
}

void loop() {
  bool any = false;
  for (int i = 0; i < 4; i++) any |= sv[i].attached();
  if (any && millis() - lastCmd > IDLE_MS) limpAll();
  if (!Serial.available()) return;
  String s = Serial.readStringUntil('\n');
  s.trim();
  if (s.length() == 0) return;
  lastCmd = millis();
  // save codes (exactly 2 letters)
  if (s.length() == 2) {
    int *dst = 0; int src = -1;
    if (s == "ts") { dst = &TURN_START; src = 0; } else if (s == "tt") { dst = &TURN_TARGET; src = 0; }
    else if (s == "ld") { dst = &LIFT_DOWN; src = 1; } else if (s == "lu") { dst = &LIFT_UP; src = 1; }
    else if (s == "wu") { dst = &WRIST_UP; src = 2; } else if (s == "wf") { dst = &WRIST_FLIP; src = 2; }
    else if (s == "go") { dst = &GRIP_OPEN; src = 3; } else if (s == "gc") { dst = &GRIP_CLOSED; src = 3; }
    else if (s == "gr") { dst = &GRIP_RELEASE; src = 3; }
    if (dst) { *dst = ang[src]; Serial.print(F("saved ")); Serial.print(s); Serial.print(F(" = ")); Serial.println(*dst); return; }
  }
  char c = s.charAt(0);
  if (c == '?') { show(); return; }
  if (c == 'v' && s.length() > 4) {                     // "v ts 133": set a saved number without moving (the control page sends these)
    String k = s.substring(2, 4); int val = s.substring(5).toInt(); int *dst = 0;
    if (k == "ts") dst = &TURN_START; else if (k == "tt") dst = &TURN_TARGET; else if (k == "ld") dst = &LIFT_DOWN;
    else if (k == "lu") dst = &LIFT_UP; else if (k == "wu") dst = &WRIST_UP; else if (k == "wf") dst = &WRIST_FLIP;
    else if (k == "go") dst = &GRIP_OPEN; else if (k == "gc") dst = &GRIP_CLOSED; else if (k == "gr") dst = &GRIP_RELEASE;
    if (dst) { *dst = val; Serial.print(F("saved ")); Serial.print(k); Serial.print(F(" = ")); Serial.println(val); }
    return;
  }
  if (c == 'x') { limpAll(); return; }
  if (c == 'p') { printConst(); return; }
  if (c == 'r') { runSteps(); lastCmd = millis(); return; }
  if (c == 'h') { goHome(); show(); lastCmd = millis(); return; }
  for (int i = 0; i < 4; i++) {
    if (c != KEYS[i]) continue;
    int to = ang[i];
    if (s.endsWith("++")) to += 5;
    else if (s.endsWith("--")) to -= 5;
    else if (s.endsWith("+")) to += 1;
    else if (s.endsWith("-")) to -= 1;
    else to = s.substring(1).toInt();
    moveSlow(i, to);
    show();
    lastCmd = millis();
  }
}
