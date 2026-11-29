// ME 2331 Project 2 - Concept A: LIFT servo test (only the lift, nothing else).
//
// Wiring (lift only):
//   LIZVOR adapter set to 5.8-6.0 V (check with a meter, tape the knob)
//     +  -> lift MG90S red
//     -  -> lift MG90S brown  AND  Arduino GND   (common ground: required)
//   lift MG90S orange (signal) -> D10
//   Arduino on USB (power + Serial Monitor)
//
// Serial Monitor at 9600 baud, line ending "Newline". Commands:
//   d          down: slowly to LIFT_DOWN (30)
//   u          up: slowly to LIFT_UP (98 until you set your own with U)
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
const int LIFT_DOWN = 30;
const int MIN_SAFE = 20, MAX_SAFE = 115;     // never drive the lift beyond these
int liftUp = 98;                             // 2-notch link default; set your own with "U"
int angle = LIFT_DOWN;
Servo lift;

void moveSlow(int to) {                      // 1 deg every 15 ms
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
  Serial.print(F(", LIFT_UP ")); Serial.print(liftUp); Serial.println(F(")"));
}

void findTop() {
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
  lift.write(LIFT_DOWN);                     // set the angle before attaching: no jump to 90
  lift.attach(PIN_LIFT);
  Serial.println(F("Lift test: servo at LIFT_DOWN. Commands: d u <angle> + - f U s p"));
  printState();
}

void loop() {
  if (!Serial.available()) return;
  String s = Serial.readStringUntil('\n');
  s.trim();
  if (s.length() == 0) return;
  char c = s.charAt(0);
  if (c == 'd') moveSlow(LIFT_DOWN);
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
}
