import time
import math
import serial

import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32, Bool


class ViscometerBridge(Node):

    def __init__(self):

        super().__init__('viscometer_bridge')

        # Parameters
        self.declare_parameter('serial_port', '/dev/ttyACM0')
        self.declare_parameter('baud_rate', 115200)
        self.declare_parameter('max_rpm', 130.0)
        self.declare_parameter('data_timeout', 1.5)

        self.serial_port = self.get_parameter(
            'serial_port'
        ).value

        self.baud_rate = self.get_parameter(
            'baud_rate'
        ).value

        self.max_rpm = self.get_parameter(
            'max_rpm'
        ).value

        self.data_timeout = self.get_parameter(
            'data_timeout'
        ).value

        # Serial connection
        self.serial_connection = None
        self.last_connection_attempt = 0.0
        self.last_valid_data = 0.0

        self.received_buffer = ""

        # Publishers
        self.temperature_pub = self.create_publisher(
            Float32,
            '/viscometer/temperature',
            10
        )

        self.rpm_pub = self.create_publisher(
            Float32,
            '/viscometer/encoder/rpm',
            10
        )

        self.connection_pub = self.create_publisher(
            Bool,
            '/viscometer/connection_status',
            10
        )

        # Subscriber
        self.speed_sub = self.create_subscription(
            Float32,
            '/viscometer/motor/speed_command',
            self.speed_callback,
            10
        )

        # Timer
        self.timer = self.create_timer(
            0.02,
            self.update
        )

        self.get_logger().info(
            'Viscometer ROS 2 Bridge started.'
        )

        self.get_logger().info(
            f'Serial port: {self.serial_port}'
        )

    # ==========================================
    # SERIAL CONNECTION
    # ==========================================

    def connect_serial(self):

        current_time = time.monotonic()

        # Retry connection every 2 seconds
        if current_time - self.last_connection_attempt < 2.0:
            return

        self.last_connection_attempt = current_time

        try:

            self.serial_connection = serial.Serial(
                port=self.serial_port,
                baudrate=self.baud_rate,
                timeout=0
            )

            self.received_buffer = ""

            self.get_logger().info(
                f'Connected to {self.serial_port}'
            )

        except serial.SerialException as error:

            self.serial_connection = None

            self.get_logger().warning(
                f'Waiting for Arduino: {error}'
            )

    # ==========================================
    # CLOSE SERIAL CONNECTION
    # ==========================================

    def close_serial(self):

        if self.serial_connection is not None:

            try:
                self.serial_connection.close()

            except (serial.SerialException, OSError):
                pass
            self.serial_connection = None

    # ==========================================
    # CONNECTION STATUS
    # ==========================================

    def publish_connection_status(self):

        status = Bool()

        current_time = time.monotonic()

        status.data = (
            self.last_valid_data > 0.0
            and current_time - self.last_valid_data
            <= self.data_timeout
        )

        self.connection_pub.publish(status)

    # ==========================================
    # READ SERIAL DATA
    # ==========================================

    def read_serial(self):

        if self.serial_connection is None:
            return

        try:

            available_bytes = self.serial_connection.in_waiting

            if available_bytes == 0:
                return

            data = self.serial_connection.read(
                available_bytes
            ).decode(
                'utf-8',
                errors='ignore'
            )

            self.received_buffer += data

            # Prevent unlimited buffer growth
            if len(self.received_buffer) > 512:
                self.received_buffer = (
                    self.received_buffer[-256:]
                )

            while '\n' in self.received_buffer:

                line, self.received_buffer = (
                    self.received_buffer.split('\n', 1)
                )

                self.process_sensor_data(line.strip())

        except (serial.SerialException, OSError) as error:

            self.get_logger().warning(
                f'Serial connection lost: {error}'
            )

            self.last_valid_data = 0.0

            self.close_serial()

    # ==========================================
    # PROCESS SENSOR DATA
    # ==========================================

    def process_sensor_data(self, line):

        if not line:
            return

        try:

            values = {}

            for item in line.split(','):

                key, value = item.split(':', 1)

                values[key.strip()] = float(value.strip())

            temperature = values['TEMP']
            rpm = values['RPM']

            # Validate values
            if not math.isfinite(temperature):
                return

            if not math.isfinite(rpm):
                return

            if not -55.0 <= temperature <= 125.0:
                return

            if not 0.0 <= rpm <= self.max_rpm * 1.5:
                return

            # Publish temperature
            temperature_msg = Float32()
            temperature_msg.data = float(temperature)

            self.temperature_pub.publish(
                temperature_msg
            )

            # Publish RPM
            rpm_msg = Float32()
            rpm_msg.data = float(rpm)

            self.rpm_pub.publish(rpm_msg)

            self.last_valid_data = time.monotonic()

        except (ValueError, KeyError):

            self.get_logger().debug(
                f'Invalid serial message: {line}'
            )

    # ==========================================
    # SPEED COMMAND CALLBACK
    # ==========================================

    def speed_callback(self, msg):

        target_rpm = float(msg.data)

        if not math.isfinite(target_rpm):

            self.get_logger().warning(
                'Invalid speed command.'
            )

            return

        target_rpm = max(
            0.0,
            min(target_rpm, self.max_rpm)
        )

        if self.serial_connection is None:

            self.get_logger().warning(
                'Cannot send speed command: Arduino disconnected.'
            )

            return

        command = f'SPEED:{target_rpm:.2f}\n'

        try:

            self.serial_connection.write(
                command.encode('utf-8')
            )

            self.get_logger().info(
                f'Target speed sent: {target_rpm:.2f} RPM'
            )

        except (serial.SerialException, OSError) as error:

            self.get_logger().warning(
                f'Failed to send speed command: {error}'
            )

            self.last_valid_data = 0.0

            self.close_serial()
            
    # ==========================================
    # MAIN UPDATE
    # ==========================================

    def update(self):

        if self.serial_connection is None:

            self.connect_serial()

        else:

            self.read_serial()

        self.publish_connection_status()

    # ==========================================
    # CLEANUP
    # ==========================================

    def destroy_node(self):

        self.close_serial()

        super().destroy_node()


def main(args=None):

    rclpy.init(args=args)

    node = ViscometerBridge()

    try:

        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:

        node.destroy_node()

        rclpy.shutdown()


if __name__ == '__main__':
    main()