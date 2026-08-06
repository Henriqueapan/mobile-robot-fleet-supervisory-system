from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess

def generate_launch_description():
    turtle2_spawn_coordinates = {
        'x': 5.0,
        'y': 5.0,
        'theta': 3.14/2,
    }

    return LaunchDescription([
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='turtlesim',
        ),
        ExecuteProcess(
            cmd=[
                'ros2', 'service', 'call', '/spawn', 'turtlesim/srv/Spawn',
                str(turtle2_spawn_coordinates),
            ],
            output='screen',
        ),
        Node(
            package='turtlesim_supervisory_agent',
            executable='agent',
            name='supervisory_agent',
            arguments=['turtle1', 'clockwise', str((1/50) * 1000)],
        ),
        Node(
            package='turtlesim_supervisory_agent',
            executable='agent',
            name='supervisory_agent',
            arguments=['turtle2', 'counterclockwise', str((1/50) * 1000)],
        ),
    ])
