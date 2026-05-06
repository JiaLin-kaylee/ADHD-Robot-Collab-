/*
 * Motor Controller for Blossom Robot
 *
 * Controls three servos on pins 3, 5, and 6.
 * Receives serial commands from blossom_server.py.
 *
 * Protocol:
 *   P<pin>:<angle>\n
 *   Example: "P5:60\n" moves pin 5 to 60 degrees.
 *
 * Valid pins: 3, 5, 6
 * Valid angles: 0-180
 */

#include <Servo.h>

Servo servoBase;   // Pin 3 - base rotation (yaw)
Servo servoPitch;  // Pin 5 - nod (up/down)
Servo servoRoll;   // Pin 6 - tilt (left/right)

const int PIN_BASE  = 3;
const int PIN_PITCH = 5;
const int PIN_ROLL  = 6;
const int NEUTRAL   = 90;

void setup() {
    Serial.begin(9600);

    servoBase.attach(PIN_BASE);
    servoPitch.attach(PIN_PITCH);
    servoRoll.attach(PIN_ROLL);

    // Start at neutral position
    servoBase.write(NEUTRAL);
    servoPitch.write(NEUTRAL);
    servoRoll.write(NEUTRAL);
}

void loop() {
    if (Serial.available() > 0) {
        String cmd = Serial.readStringUntil('\n');
        cmd.trim();

        if (cmd.length() < 4 || cmd.charAt(0) != 'P') {
            return;
        }

        int colonIdx = cmd.indexOf(':');
        if (colonIdx < 2) {
            return;
        }

        int pin   = cmd.substring(1, colonIdx).toInt();
        int angle = cmd.substring(colonIdx + 1).toInt();
        angle = constrain(angle, 0, 180);

        switch (pin) {
            case PIN_BASE:
                servoBase.write(angle);
                break;
            case PIN_PITCH:
                servoPitch.write(angle);
                break;
            case PIN_ROLL:
                servoRoll.write(angle);
                break;
            default:
                break;
        }
    }
}
