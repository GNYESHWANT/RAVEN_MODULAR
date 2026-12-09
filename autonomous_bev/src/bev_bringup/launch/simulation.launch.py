from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    world = PathJoinSubstitution([FindPackageShare('bev_bringup'), 'simulation', 'community.world'])
    return LaunchDescription([ExecuteProcess(cmd=['gazebo', world], output='screen')])
