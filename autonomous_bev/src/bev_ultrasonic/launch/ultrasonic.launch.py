from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    default = PathJoinSubstitution([FindPackageShare('bev_ultrasonic'), 'config', 'sensors.yaml'])
    return LaunchDescription([DeclareLaunchArgument('sensor_config', default_value=default),
        Node(package='bev_ultrasonic', executable='bridge', parameters=[LaunchConfiguration('sensor_config')])])
