"""
Blossom Motor Controller HTTP Server

Receives gesture commands from OpenSense via HTTP and drives three servos
on Arduino pins 3, 5, and 6 through a serial connection.

Gesture endpoints:
    GET /nod   - Nod motion (pin 5 / pitch servo)
    GET /tilt  - Tilt motion (pin 6 / roll servo)
    GET /none  - No movement
    GET /reset - Return all motors to neutral (90 degrees)

Usage:
    python blossom_server.py [--port 8080] [--serial /dev/ttyUSB0] [--baud 9600]

The Arduino must be running motor_controller.ino and connected via USB.
"""

import argparse
import sys
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

try:
    import serial
except ImportError:
    print("ERROR: pyserial is required. Install it with: pip install pyserial")
    sys.exit(1)

# Motor pin assignments
PIN_BASE = 3   # Base rotation (yaw)
PIN_PITCH = 5  # Nod (up/down)
PIN_ROLL = 6   # Tilt (left/right)

# Neutral position for all motors (degrees)
NEUTRAL_ANGLE = 90

# Serial connection (global, set in main)
ser = None
serial_lock = threading.Lock()


def send_motor_command(pin, angle):
    """Send a servo command to the Arduino.

    Protocol: 'P<pin>:<angle>\n'
    Example:  'P5:60\n' sets pin 5 to 60 degrees.
    """
    angle = max(0, min(180, angle))
    with serial_lock:
        if ser is not None and ser.is_open:
            try:
                cmd = "P{}:{}\n".format(pin, angle)
                ser.write(cmd.encode("ascii"))
                ser.flush()
                time.sleep(0.02)
            except serial.SerialException as exc:
                print("Serial write error: {}".format(exc))


def do_nod():
    """Animate a nod gesture on pin 5 (pitch servo)."""
    send_motor_command(PIN_PITCH, 60)
    time.sleep(0.25)
    send_motor_command(PIN_PITCH, NEUTRAL_ANGLE)
    time.sleep(0.25)
    send_motor_command(PIN_PITCH, 60)
    time.sleep(0.25)
    send_motor_command(PIN_PITCH, NEUTRAL_ANGLE)


def do_tilt():
    """Animate a tilt gesture on pin 6 (roll servo)."""
    send_motor_command(PIN_ROLL, 60)
    time.sleep(0.3)
    send_motor_command(PIN_ROLL, 120)
    time.sleep(0.3)
    send_motor_command(PIN_ROLL, NEUTRAL_ANGLE)


def do_reset():
    """Return all three motors to neutral position."""
    send_motor_command(PIN_BASE, NEUTRAL_ANGLE)
    send_motor_command(PIN_PITCH, NEUTRAL_ANGLE)
    send_motor_command(PIN_ROLL, NEUTRAL_ANGLE)


class GestureHandler(BaseHTTPRequestHandler):
    """HTTP request handler for gesture endpoints."""

    def do_GET(self):
        path = self.path.rstrip("/")
        if path == "/nod":
            threading.Thread(target=do_nod, daemon=True).start()
            self._respond(200, "nod")
        elif path == "/tilt":
            threading.Thread(target=do_tilt, daemon=True).start()
            self._respond(200, "tilt")
        elif path == "/none":
            self._respond(200, "none")
        elif path == "/reset":
            threading.Thread(target=do_reset, daemon=True).start()
            self._respond(200, "reset")
        else:
            self._respond(404, "unknown")

    def _respond(self, code, gesture):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(gesture.encode("ascii"))

    def log_message(self, fmt, *args):
        """Suppress default logging to keep console clean."""
        pass


def connect_serial(port, baud):
    """Open the serial connection to the Arduino."""
    global ser
    try:
        ser = serial.Serial(port, baud, timeout=1)
        time.sleep(2)  # Wait for Arduino to finish resetting
        print("Serial connected on {} at {} baud".format(port, baud))
    except serial.SerialException as exc:
        print("WARNING: Could not open serial port {}: {}".format(port, exc))
        print("Server will start but motor commands will be ignored.")


def main():
    parser = argparse.ArgumentParser(description="Blossom Motor Controller Server")
    parser.add_argument("--port", type=int, default=8080,
                        help="HTTP server port (default: 8080)")
    parser.add_argument("--serial", type=str, default="/dev/ttyUSB0",
                        help="Arduino serial port (default: /dev/ttyUSB0)")
    parser.add_argument("--baud", type=int, default=9600,
                        help="Serial baud rate (default: 9600)")
    args = parser.parse_args()

    connect_serial(args.serial, args.baud)

    # Reset motors to neutral on startup
    do_reset()

    server = HTTPServer(("0.0.0.0", args.port), GestureHandler)
    print("Blossom server listening on http://0.0.0.0:{}".format(args.port))
    print("Endpoints: /nod  /tilt  /none  /reset")
    print("Motor pins: base={}, pitch={}, roll={}".format(PIN_BASE, PIN_PITCH, PIN_ROLL))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down - resetting motors...")
        do_reset()
        server.server_close()


if __name__ == "__main__":
    main()
