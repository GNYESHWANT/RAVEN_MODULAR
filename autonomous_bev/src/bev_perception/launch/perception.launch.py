from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument('model'),
        Node(package='bev_perception', executable='segment.py', parameters=[{'model': LaunchConfiguration('model')}])])
