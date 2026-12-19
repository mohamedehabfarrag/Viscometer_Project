# Viscometer Project

A ROS 2-based software interface for a viscometer system using an Arduino controller, temperature sensor, and DC gear motor with encoder feedback.

## Project Structure

```text
viscometer_ws/
├── src/
│   └── viscometer_interface/
│       ├── viscometer_interface/
│       ├── launch/
│       ├── docs/
│       ├── resource/
│       ├── test/
│       ├── package.xml
│       └── setup.py
│
├── firmware/
│   └── viscometer_arduino/
│       └── viscometer_controller.ino
│
├── README.md
└── .gitignore
```

## System Overview

The project consists of two main software components:

### 1. Arduino Firmware

Located in:

`firmware/viscometer_arduino/`

The Arduino firmware is responsible for:
- Reading temperature from the DS18B20 sensor.
- Measuring motor speed using encoder feedback.
- Controlling the DC motor through the L298 motor driver.
- Receiving target speed commands through Serial communication.
- Sending temperature and actual RPM readings to the ROS 2 interface.

### 2. ROS 2 Interface

Located in:

`src/viscometer_interface/`

The ROS 2 package provides communication between the Arduino controller and the rest of the software system.

It publishes sensor readings and connection status, and receives motor speed commands.

## ROS 2 Topics

| Topic | Message Type | Direction | Description |
|---|---|---|---|
| `/viscometer/temperature` | `std_msgs/msg/Float32` | Publish | Temperature in °C |
| `/viscometer/encoder/rpm` | `std_msgs/msg/Float32` | Publish | Actual motor speed in RPM |
| `/viscometer/motor/speed_command` | `std_msgs/msg/Float32` | Subscribe | Target motor speed in RPM |
| `/viscometer/connection_status` | `std_msgs/msg/Bool` | Publish | Arduino connection status |

## Requirements

- Ubuntu 24.04
- ROS 2 Jazzy
- Python 3
- pyserial
- Arduino IDE
- Arduino Uno
- OneWire and DallasTemperature Arduino libraries

## Build Instructions

Open a terminal in the workspace directory:

```bash
cd ~/viscometer_ws
```

Source ROS 2 Jazzy:

```bash
source /opt/ros/jazzy/setup.bash
```

Install package dependencies:

```bash
rosdep install --from-paths src --ignore-src -r -y
```

Build the workspace:

```bash
colcon build
```

Source the workspace:

```bash
source install/setup.bash
```

## Running the ROS 2 Interface

To run the serial bridge:

```bash
ros2 run viscometer_interface serial_bridge
```

The default serial port is `/dev/ttyACM0`.

If the Arduino is connected through another port, specify it using:

```bash
ros2 run viscometer_interface serial_bridge --ros-args -p serial_port:=/dev/ttyUSB0
```

## Arduino Serial Protocol

The ROS 2 interface and Arduino communicate using serial messages.

Speed command format:

```text
SPEED:<target_rpm>
```

Arduino measurement format:

```text
TEMP:<temperature>,RPM:<actual_rpm>
```

The default baud rate is 115200.

## Hardware Components

- Arduino Uno Rev3
- DS18B20 Waterproof Temperature Sensor
- GA25-370 DC Gear Motor with Encoder
- L298 Motor Driver

## Hardware Testing Status

The ROS 2 interface and software communication can be tested independently using a simulated serial device.

Final hardware validation requires the physical components, including:
- Temperature sensor accuracy.
- Encoder calibration.
- Motor speed measurement.
- PI controller tuning.
- Complete Arduino-to-ROS 2 communication.

## Repository

This repository contains the ROS 2 interface and Arduino firmware for the Viscometer project.