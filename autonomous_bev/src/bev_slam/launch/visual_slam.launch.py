from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    args = [DeclareLaunchArgument(name) for name in ('left_image', 'right_image', 'left_info', 'right_info', 'database')]
    stereo = [(name, LaunchConfiguration(arg)) for name, arg in [('left/image_rect', 'left_image'), ('right/image_rect', 'right_image'), ('left/camera_info', 'left_info'), ('right/camera_info', 'right_info')]]
    common = {'frame_id': 'base_link', 'approx_sync': False, 'qos': 2}
    return LaunchDescription([*args,
        Node(package='rtabmap_odom', executable='stereo_odometry', parameters=[dict(common, publish_tf=False)], remappings=stereo + [('odom', '/odom/visual')]),
        Node(package='rtabmap_slam', executable='rtabmap', parameters=[dict(common, subscribe_stereo=True, subscribe_depth=False, database_path=LaunchConfiguration('database'), publish_tf=True, **{'Grid/FromDepth': 'true'})], remappings=stereo + [('odom', '/odometry/filtered')]),
    ])
