from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    serial_port = LaunchConfiguration('serial_port')
    baud_rate = LaunchConfiguration('baud_rate')
    max_rpm = LaunchConfiguration('max_rpm')
    data_timeout = LaunchConfiguration('data_timeout')

    return LaunchDescription([

        # Serial port argument
        DeclareLaunchArgument(
            'serial_port',
            default_value='/dev/ttyACM0',
            description='Arduino serial port'
        ),

        # Baud rate argument
        DeclareLaunchArgument(
            'baud_rate',
            default_value='115200',
            description='Serial communication baud rate'
        ),

        # Maximum motor speed
        DeclareLaunchArgument(
            'max_rpm',
            default_value='130.0',
            description='Maximum motor speed in RPM'
        ),

        # Sensor data timeout
        DeclareLaunchArgument(
            'data_timeout',
            default_value='1.5',
            description='Connection timeout in seconds'
        ),

        # Viscometer serial bridge
        Node(
            package='viscometer_interface',
            executable='serial_bridge',
            name='viscometer_bridge',
            output='screen',

            parameters=[{
                'serial_port': serial_port,
                'baud_rate': ParameterValue(
                    baud_rate,
                    value_type=int
                ),
                'max_rpm': ParameterValue(
                    max_rpm,
                    value_type=float
                ),
                'data_timeout': ParameterValue(
                    data_timeout,
                    value_type=float
                ),
            }]
        )

    ])