from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='sim'
        ),
        Node(
            package='turtle_multi_target',
            executable='turtle_broadcaster',
            name = 'turtle1_broadcaster',
            parameters=[ {'turtlename': 'turtle1'}, {'x': 5.0}, {'y': 5.0} ]
        ),
        Node(
            package='turtle_multi_target',
            executable='turtle_broadcaster',
            name = 'turtle2_broadcaster',
            parameters=[ {'turtlename': 'turtle2'}, {'x': 8.0}, {'y': 8.0} ]
        ),
        Node(
            package='turtle_multi_target',
            executable='turtle_broadcaster',
            name = 'turtle3_broadcaster',
            parameters=[ {'turtlename': 'turtle3'}, {'x': 3.0}, {'y': 3.0} ]
        ),
        DeclareLaunchArgument(
            'target_frame', default_value='turtle1',
            description='Target frame name.'
        ),
    ])