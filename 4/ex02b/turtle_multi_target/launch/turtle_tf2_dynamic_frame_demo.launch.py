from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    return LaunchDescription([
        IncludeLaunchDescription(
            PathJoinSubstitution([
                FindPackageShare('turtle_multi_target'), 'launch', 'turtle_tf2_demo.launch.py']),
            launch_arguments={'target_frame': 'carrot1'}.items(),
        ),
        Node(
            package='turtle_multi_target',
            executable = 'target_switcher',
            name = "target_switcher",
            parameters = [ {'switch_threshold': 1.0} ]
        ),
        Node(
            package='turtle_multi_target',
            executable='turtle_controller',
            name = "turtle_controller",
            parameters= [ {'target_frame': 'current_target'} ]
        )
    ])