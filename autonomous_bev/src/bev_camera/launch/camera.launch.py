from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    sides = ('front', 'rear', 'left', 'right')
    return LaunchDescription([
        *(DeclareLaunchArgument(side + '_device') for side in sides),
        *(Node(package='bev_camera', executable='capture.py', name=side + '_capture',
               parameters=[{'side': side, 'device': LaunchConfiguration(side + '_device')}]) for side in sides),
    ])
