# Blossom Motor Control - Head Gesture to Servo

Controls three servo motors on Arduino **pins 3, 5, and 6** based on head gestures detected by the OpenSense pipeline.

## Architecture

```
Webcam → OpenSense (OpenFace + Head Gesture Detector)
         → HTTP Client → blossom_server.py → Arduino (pins 3, 5, 6)
```

## Motor Pin Assignments

| Pin | Role            | Gesture    |
|-----|-----------------|------------|
| 3   | Base (yaw)      | Reset only |
| 5   | Pitch (up/down) | Nod        |
| 6   | Roll (side)     | Tilt       |

## Gesture Mapping

| Detected Gesture | Action                                  |
|------------------|-----------------------------------------|
| None (0)         | No motor movement                       |
| Nod (1)          | Pin 5 animates down/up twice            |
| Shake (2)        | **Mapped to Reset** - all pins to 90°   |
| Tilt (3)         | Pin 6 animates left/right then centers  |

## Setup

### 1. Arduino

1. Open `motor_controller/motor_controller.ino` in the Arduino IDE.
2. Connect servos to **pins 3, 5, and 6** (plus power and ground).
3. Upload the sketch to your Arduino board.
4. Note the serial port (e.g., `COM3` on Windows, `/dev/ttyUSB0` on Linux).

### 2. Blossom Server

Install the dependency:

```bash
pip install pyserial
```

Start the server:

```bash
# Linux / Mac
python blossom_server.py --serial /dev/ttyUSB0

# Windows
python blossom_server.py --serial COM3

# Custom port
python blossom_server.py --port 8080 --serial COM3 --baud 9600
```

### 3. OpenSense Pipeline

Load `opensense_pipeline.json` in OpenSense. The HTTP Client component will send gesture commands to `localhost:8080`.

## Testing Without OpenSense

You can test the server endpoints directly with curl:

```bash
curl http://localhost:8080/nod
curl http://localhost:8080/tilt
curl http://localhost:8080/reset
curl http://localhost:8080/none
```

## Serial Protocol

The server communicates with the Arduino using a simple text protocol:

```
P<pin>:<angle>\n
```

Examples:
- `P5:60\n` — Move pin 5 servo to 60 degrees
- `P3:90\n` — Move pin 3 servo to 90 degrees (neutral)

## Troubleshooting

- **Server starts but motors don't move**: Check the serial port name and ensure the Arduino is connected. The server will print a warning if it cannot open the serial port.
- **Jerky movements**: The default animation timing uses 250ms delays. Adjust `time.sleep()` values in `blossom_server.py` for smoother motion.
- **Connection refused from OpenSense**: Make sure the server is running before starting the OpenSense pipeline. The URL in the RuntimeCode must match (`localhost:8080`).
