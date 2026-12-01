#include <Arduino.h>
// ME 2331 Project 2 - Concept A: servo setup and calibration helper.
//
// Use it while assembling (to fit each horn at the right angle) and to find the calibration
// angles for firmware/concept_a/concept_a.ino. Same pins and pulse ranges as the main sketch.
//
// Serial Monitor at 9600 baud, line ending "Newline". Commands:
//   t 135     turntable to 135 deg        l 30   lift      w 0   wrist      g 20   gripper
//   t+ / t-   nudge the turntable by 1 deg (same for l, w, g)
//   h         all servos to the HOME pose of the main sketch
//   p         print the current angles (copy them into concept_a.ino)
//   r         slow sweep test of every servo between its two working angles
//   s t       test ONE servo: 3 slow sweeps between its two working angles, the others held at HOME
//             (s l = lift, s w = wrist, s g = gripper)
//   a         guided test, one servo at a time: turret -> lift -> wrist -> gripper, press Enter before each
//
// The lift's working angles are LIFT_DOWN 30 -> LIFT_UP 98 (2-notch link). With the 1-notch link use
// "l 102" to check the top, with the 3-notch link "l 94", and put the value in concept_a.ino.
//
// With the 12 V adapter plugged in, USB can stay connected (the Uno switches USB power off).

#include <Servo.h>

const int PIN_TURN = 9, PIN_LIFT = 10, PIN_WRIST = 6, PIN_GRIP = 5;
const int WRIST_MIN_US = 500, WRIST_MAX_US = 2500;

// HOME pose and working angles, same as concept_a.ino
const int TURN_START = 135, TURN_TARGET = 45, LIFT_DOWN = 30, LIFT_UP = 98;
const int WRIST_UP = 0, WRIST_FLIP = 180, GRIP_OPEN = 20, GRIP_CLOSED = 95;

Servo sv[4];
const char NAMES[4] = {'t', 'l', 'w', 'g'};
const int PINS[4] = {PIN_TURN, PIN_LIFT, PIN_WRIST, PIN_GRIP};
const int HOME_POSE[4] = {TURN_START, LIFT_DOWN, WRIST_UP, GRIP_OPEN};
const int WORK[4][2] = {{TURN_START, TURN_TARGET}, {LIFT_DOWN, LIFT_UP}, {WRIST_UP, WRIST_FLIP}, {GRIP_OPEN, GRIP_CLOSED}};
int angle[4];

void moveSlow(int i, int to);
void testOne(int i);
void waitEnter();
void printAngles();
#line 37
void moveSlow(int i, int to) {               // 1 deg every 15 ms: gentle, nothing jumps
  while (angle[i] != to) {
    angle[i] += (to > angle[i]) ? 1 : -1;
    sv[i].write(angle[i]);
    delay(15);
  }
}

const char *const LABEL[4] = {"TURNTABLE (MG996R, pin 9)", "LIFT (MG90S, pin 10)", "WRIST (MG90S, pin 6)", "GRIPPER (SG90, pin 5)"};

void testOne(int i) {                        // the others to HOME first, then 3 slow sweeps of servo i
  for (int k = 0; k < 4; k++) if (k != i) moveSlow(k, HOME_POSE[k]);
  Serial.print(F("TEST ")); Serial.print(LABEL[i]); Serial.print(F(": ")); Serial.print(WORK[i][0]);
  Serial.print(F(" <-> ")); Serial.println(WORK[i][1]);
  moveSlow(i, WORK[i][0]); delay(500);
  for (int n = 1; n <= 3; n++) {
    Serial.print(F("  sweep ")); Serial.print(n); Serial.println(F(" of 3"));
    moveSlow(i, WORK[i][1]); delay(700);
    moveSlow(i, WORK[i][0]); delay(700);
  }
  moveSlow(i, HOME_POSE[i]);
  Serial.println(F("  done: smooth, no buzzing, nothing hit? (t/l/w/g <angle> to look at one position)"));
}

void waitEnter() {                           // empty the input, then wait for a new line
  while (Serial.available()) Serial.read();
  while (!Serial.available()) {}
  Serial.readStringUntil('\n');
}

void printAngles() {
  Serial.print(F("TURN ")); Serial.print(angle[0]);
  Serial.print(F("  LIFT ")); Serial.print(angle[1]);
  Serial.print(F("  WRIST ")); Serial.print(angle[2]);
  Serial.print(F("  GRIP ")); Serial.println(angle[3]);
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    angle[i] = HOME_POSE[i];
    sv[i].write(angle[i]);                    // set the angle before attach, then attach 0.3 s apart
    if (i == 2) sv[i].attach(PINS[i], WRIST_MIN_US, WRIST_MAX_US);
    else sv[i].attach(PINS[i]);
    delay(300);
  }
  Serial.println(F("Servo setup: all servos at HOME. Commands: t/l/w/g <angle>, t+ t- ..., h, p, r, s t|l|w|g, a"));
  printAngles();
}

void loop() {
  if (!Serial.available()) return;
  String s = Serial.readStringUntil('\n');
  s.trim();
  if (s.length() == 0) return;
  char c = s.charAt(0);
  if (c == 'h') {
    for (int i = 0; i < 4; i++) moveSlow(i, HOME_POSE[i]);
  } else if (c == 'p') {
    // printed below
  } else if (c == 's' && s.length() >= 2) {
    char j = s.charAt(s.length() - 1);
    for (int i = 0; i < 4; i++) if (j == NAMES[i]) testOne(i);
  } else if (c == 'a') {
    Serial.println(F("Guided test: turret, lift, wrist, gripper, one at a time."));
    for (int i = 0; i < 4; i++) {
      Serial.print(F("Press Enter to test the ")); Serial.println(LABEL[i]);
      waitEnter();
      testOne(i);
    }
    Serial.println(F("Guided test finished: all servos at HOME."));
  } else if (c == 'r') {
    for (int i = 0; i < 4; i++) {
      Serial.print(F("sweep ")); Serial.println(NAMES[i]);
      moveSlow(i, WORK[i][1]); delay(400); moveSlow(i, WORK[i][0]); delay(400);
    }
  } else {
    for (int i = 0; i < 4; i++) {
      if (c != NAMES[i]) continue;
      int to = angle[i];
      if (s.length() >= 2 && s.charAt(1) == '+') to = angle[i] + 1;
      else if (s.length() >= 2 && s.charAt(1) == '-') to = angle[i] - 1;
      else to = s.substring(1).toInt();
      moveSlow(i, constrain(to, 0, 180));
    }
  }
  printAngles();
}
