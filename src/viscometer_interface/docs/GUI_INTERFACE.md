# Viscometer GUI – ROS 2 Interface

## 1. System Architecture

The GUI communicates with the Viscometer hardware through ROS 2 topics.

The communication flow is:

GUI → ROS 2 → Serial Bridge → Arduino → Sensors and Motor

The Serial Bridge receives sensor readings from Arduino and publishes them to ROS 2 topics.

The GUI subscribes to these topics to display the measurements and publishes motor speed commands.

## 2. ROS 2 Topics

### Temperature

- Topic: `/viscometer/temperature`
- Message Type: `std_msgs/msg/Float32`
- Direction: ROS 2 → GUI
- Unit: Celsius (°C)

Contains the measured temperature from the DS18B20 sensor.

### Actual Motor Speed

- Topic: `/viscometer/encoder/rpm`
- Message Type: `std_msgs/msg/Float32`
- Direction: ROS 2 → GUI
- Unit: RPM

Contains the actual motor speed calculated from encoder feedback.

### Target Motor Speed

- Topic: `/viscometer/motor/speed_command`
- Message Type: `std_msgs/msg/Float32`
- Direction: GUI → ROS 2
- Unit: RPM

The GUI publishes the desired motor speed.

The Serial Bridge forwards this target speed to Arduino.

The current configured maximum speed is 130 RPM.

### Connection Status

- Topic: `/viscometer/connection_status`
- Message Type: `std_msgs/msg/Bool`
- Direction: ROS 2 → GUI

Indicates whether valid sensor data is being received.

- `true`: Connection is active and valid data is being received.
- `false`: Connection is lost or sensor data has timed out.

## 3. GUI Responsibilities

The GUI should:

1. Subscribe to the temperature topic.
2. Subscribe to the actual RPM topic.
3. Subscribe to the connection status topic.
4. Publish target RPM commands.
5. Display temperature in °C.
6. Display actual motor speed in RPM.
7. Display the connection state.
8. Prevent commands outside the supported speed range.

## 4. Motor Speed Command Example

To request a motor speed of 60 RPM:

```bash
ros2 topic pub --once \
/viscometer/motor/speed_command \
std_msgs/msg/Float32 "{data: 60.0}"
```

The value represents the target RPM, not the PWM signal.

Arduino is responsible for motor control using encoder feedback.

## 5. Serial Communication Protocol

The Serial Bridge communicates with Arduino using text messages.

### Arduino to ROS 2

Format:

```text
TEMP:25.6,RPM:60.0
```

Fields:

- `TEMP`: Temperature in Celsius.
- `RPM`: Actual motor speed.

### ROS 2 to Arduino

Format:

```text
SPEED:60.0
```

The value represents the target motor speed in RPM.

## 6. Important Notes

- The GUI must use the exact topic names and message types listed above.
- Target RPM and actual RPM are different values.
- The GUI should not send PWM commands directly.
- The Serial Bridge handles communication with Arduino.
- The connection status should be monitored continuously.
- The maximum configured motor speed is currently 130 RPM.
- The actual encoder calibration must be verified when the hardware becomes available.
