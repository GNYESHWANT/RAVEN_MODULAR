from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def select(context):
    mode = LaunchConfiguration('mode').perform(context)
    modes = {
        'description': [('description', 'robot_description')],
        'simulation': [('bringup', 'simulation')],
        'ultrasonic': [('bringup', 'ultrasonic_stack')],
        'calibration': [('camera', 'camera')],
        'mapping': [('localization', 'localization'), ('slam', 'visual_slam')],
        'localisation': [('localization', 'localization')],
        'navigation': [('navigation', 'navigation'), ('safety', 'safety')],
    }
    if mode not in modes:
        raise RuntimeError(f'{mode} is unavailable via bringup; no hardware is armed')
    return [IncludeLaunchDescription(PythonLaunchDescriptionSource(PathJoinSubstitution([
        FindPackageShare('bev_' + pkg), 'launch', launch + '.launch.py']))) for pkg, launch in modes[mode]]


def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument('mode', default_value='description'),
                              OpaqueFunction(function=select)])
