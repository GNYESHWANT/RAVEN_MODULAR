from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def include(package, filename, **kwargs):
    return IncludeLaunchDescription(PythonLaunchDescriptionSource(PathJoinSubstitution([
        FindPackageShare(package), 'launch', filename])), **kwargs)


def generate_launch_description():
    stop_config = PathJoinSubstitution([FindPackageShare('bev_bringup'), 'config', 'ultrasonic_stop.yaml'])
    return LaunchDescription([
        DeclareLaunchArgument('enable_ultrasonic_ml', default_value='false'),
        DeclareLaunchArgument('ultrasonic_stop_config', default_value=stop_config),
        include('bev_ultrasonic', 'ultrasonic.launch.py'),
        include('bev_ultrasonic_ml', 'ultrasonic_ml.launch.py', condition=IfCondition(LaunchConfiguration('enable_ultrasonic_ml'))),
        Node(package='bev_safety', executable='supervisor.py',
             parameters=[LaunchConfiguration('ultrasonic_stop_config'), {'require_measured_stop_profile': True}]),
    ])
