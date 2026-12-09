from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    config = PathJoinSubstitution([FindPackageShare('bev_localization'), 'config', 'ekf.yaml'])
    return LaunchDescription([Node(package='robot_localization', executable='ekf_node', name='ekf_filter_node', parameters=[config])])
