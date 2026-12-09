from launch import LaunchDescription
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    model = PathJoinSubstitution([FindPackageShare('bev_description'), 'urdf', 'bev.urdf.xacro'])
    return LaunchDescription([
        Node(package='robot_state_publisher', executable='robot_state_publisher', parameters=[{
            'robot_description': ParameterValue(Command(['xacro ', model]), value_type=str)}]),
        Node(package='rviz2', executable='rviz2'),
    ])
