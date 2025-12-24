from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='sim'
        ),  
        Node(
            package='delayed_turtle',
            executable='turtle_broadcaster',
            name = 'turtle1_broadcaster',
            parameters=[ {'turtlename': 'turtle1'}, {'x': 5.0}, {'y': 5.0} ]
        ),
        Node(
            package='delayed_turtle',
            executable='turtle_broadcaster',
            name = 'turtle2_broadcaster',
            parameters=[ {'turtlename': 'turtle2'}, {'x': 7.0}, {'y': 7.0} ]
        ),
        Node(
            package = 'delayed_turtle',
            executable='gogoturtle',
            name='gogoturtle'
        )
    ])