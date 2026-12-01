#include <Arduino.h>
// ME 2331 Project 2 - Concept A: LIFT servo test (only the lift, nothing else).
//
// Wiring (lift only):
//   LIZVOR adapter set to 5.8-6.0 V (check with a meter, tape the knob)
//     +  -> lift MG90S red
//     -  -> lift MG90S brown  AND  Arduino GND   (common ground: required)
//   lift MG90S orange (signal) -> D10
//   Arduino on USB (power + Serial Monitor)
//
// SAFETY (2026-11-29, a lift servo overheated): a stalled servo burns in minutes. So this sketch
//   - starts LIMP: the servo gets no signal until you type "a" (attach),
//   - lets go by itself 5 s after the last command (no holding a stall),
//   - "x" lets go at once. Feel the servo between tests: warm is OK, too hot to touch = stalled.
//
// Serial Monitor at 9600 baud, line ending "Newline". Commands:
//   a          attach (hold) at the current angle; x  let go (limp)
//   b          FIND THE BOTTOM: creeps DOWN 1 deg every 0.4 s; press Enter as soon as the carriage rests on its
//              lowest point -> it stops, steps back up 2 deg, prints the angle (D makes it LIFT_DOWN)
//   d          down: slowly to LIFT_DOWN (30)
//   u          up: slowly to LIFT_UP (80 until you set your own with U)
//   75         slowly to 75 deg (any number; limited to MIN_SAFE..MAX_SAFE)
//   + / -      nudge 1 deg up / down
//   f          FIND THE TOP: creeps up 1 deg every 0.4 s from where it is; press Enter the moment the
//              carriage is about to touch the top cap -> it stops, steps back 2 deg, prints the angle
//   U          use the current angle as LIFT_UP (for u and s)
//   s          3 slow sweeps LIFT_DOWN <-> LIFT_UP
//   p          print the current angle and LIFT_DOWN / LIFT_UP
//
// First run it with the crank horn NOT connected to the lift link (the servo turns freely), then connect
// the link and use f to find your LIFT_UP. Put that number in firmware/concept_a/concept_a.ino.

#include <Servo.h>

const int PIN_LIFT = 10;
int LIFT_DOWN = 30;                          // set your own with "D" after "b"
const int MIN_SAFE = 20, MAX_SAFE = 100;     // never drive the lift beyond these (17.4 mm horn hole: 50 deg = 15 mm)
int liftUp = 80;                             // 17.4 mm horn hole + CA-304: about 50 deg above LIFT_DOWN; set your own with "U"
int angle = 30;
Servo lift;
unsigned long lastCmd = 0;
const unsigned long RELEASE_MS = 5000;

void attachLift();
void release();
void moveSlow(int to);
void printState();
void findBottom();
void findTop();
#line 43
void attachLift() {
  if (lift.attached()) return;
  lift.write(angle);
  lift.attach(PIN_LIFT);
  Serial.print(F("holding at ")); Serial.println(angle);
}

void release() {
  if (!lift.attached()) return;
  lift.detach();
  Serial.println(F("released (limp)"));
}

void moveSlow(int to) {                      // 1 deg every 15 ms
  attachLift();
  to = constrain(to, MIN_SAFE, MAX_SAFE);
  while (angle != to) {
    angle += (to > angle) ? 1 : -1;
    lift.write(angle);
    delay(15);
  }
}

void printState() {
  Serial.print(F("LIFT ")); Serial.print(angle);
  Serial.print(F("   (LIFT_DOWN ")); Serial.print(LIFT_DOWN);
  Serial.print(F(", LIFT_UP ")); Serial.print(liftUp); Serial.print(F(")"));
  Serial.println(lift.attached() ? F("  holding") : F("  limp"));
}

void findBottom() {
  attachLift();
  Serial.println(F("Creeping DOWN 1 deg every 0.4 s. Press Enter as soon as the carriage rests at its lowest point."));
  while (Serial.available()) Serial.read();
  while (angle > MIN_SAFE) {
    angle--;
    lift.write(angle);
    Serial.print(F("  ")); Serial.println(angle);
    unsigned long t0 = millis();
    while (millis() - t0 < 400) {
      if (Serial.available()) {
        while (Serial.available()) Serial.read();
        int bottom = angle;
        moveSlow(angle + 2);
        Serial.print(F("Stopped at ")); Serial.print(bottom); Serial.print(F(". Stepped back up to "));
        Serial.print(angle); Serial.println(F(": type D to use it as LIFT_DOWN."));
        return;
      }
    }
  }
  Serial.println(F("Reached the safety limit without a stop."));
}

void findTop() {
  attachLift();
  Serial.println(F("Creeping up 1 deg every 0.4 s. Press Enter the moment it is about to touch the top cap."));
  while (Serial.available()) Serial.read();
  while (angle < MAX_SAFE) {
    angle++;
    lift.write(angle);
    Serial.print(F("  ")); Serial.println(angle);
    unsigned long t0 = millis();
    while (millis() - t0 < 400) {
      if (Serial.available()) {
        while (Serial.available()) Serial.read();
        int top = angle;
        moveSlow(angle - 2);
        Serial.print(F("Stopped at ")); Serial.print(top); Serial.print(F(". Stepped back to "));
        Serial.print(angle); Serial.println(F(": type U to use it as LIFT_UP."));
        return;
      }
    }
  }
  Serial.println(F("Reached the safety limit without a stop."));
}

void setup() {
  Serial.begin(9600);
  Serial.println(F("Lift test: servo LIMP (no signal). Type a to hold at 30, or b / f to find the bottom / top."));
  Serial.println(F("Commands: a x b f d u <angle> + - D U s p. It lets go 5 s after the last command."));
  printState();
}

void loop() {
  if (lift.attached() && millis() - lastCmd > RELEASE_MS) release();
  if (!Serial.available()) return;
  String s = Serial.readStringUntil('\n');
  s.trim();
  if (s.length() == 0) return;
  char c = s.charAt(0);
  if (c == 'a') attachLift();
  else if (c == 'x') release();
  else if (c == 'b') findBottom();
  else if (c == 'D') { LIFT_DOWN = angle; Serial.print(F("LIFT_DOWN set to ")); Serial.println(LIFT_DOWN); }
  else if (c == 'd') moveSlow(LIFT_DOWN);
  else if (c == 'u') moveSlow(liftUp);
  else if (c == '+') moveSlow(angle + 1);
  else if (c == '-') moveSlow(angle - 1);
  else if (c == 'f') findTop();
  else if (c == 'U') { liftUp = angle; Serial.print(F("LIFT_UP set to ")); Serial.println(liftUp); }
  else if (c == 's') {
    for (int n = 1; n <= 3; n++) {
      Serial.print(F("sweep ")); Serial.print(n); Serial.println(F(" of 3"));
      moveSlow(liftUp); delay(700);
      moveSlow(LIFT_DOWN); delay(700);
    }
  } else if (c >= '0' && c <= '9') moveSlow(s.toInt());
  printState();
  lastCmd = millis();
}
