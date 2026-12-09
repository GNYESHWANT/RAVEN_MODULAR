from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    default = PathJoinSubstitution([FindPackageShare('bev_ultrasonic_ml'), 'config', 'model_config.yaml'])
    return LaunchDescription([DeclareLaunchArgument('ultrasonic_model_config', default_value=default),
        Node(package='bev_ultrasonic_ml', executable='ultrasonic_ml_node.py',
             parameters=[LaunchConfiguration('ultrasonic_model_config')])])
