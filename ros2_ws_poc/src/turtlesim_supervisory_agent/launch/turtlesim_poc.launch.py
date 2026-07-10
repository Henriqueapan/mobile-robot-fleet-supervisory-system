from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='turtlesim'
        ),
        Node(
            package='turtlesim',
            executable='turtle_teleop_key',
            name='turtle_teleop_key',
            prefix='xterm -e', # Support windows WSL2 to open a terminal with the command
            output='screen'
        ),
        Node(
            package='turtlesim_supervisory_agent',
            executable='agent',
            name='supervisory_agent'
        )
    ])
