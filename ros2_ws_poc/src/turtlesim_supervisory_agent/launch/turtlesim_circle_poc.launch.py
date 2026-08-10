from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node


def generate_launch_description():
    # Constant cmd_vel produces a circular path (radius ≈ linear / angular).
    circle_cmd_vel_turtle1 = (
        '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.5}}'
    )
    circle_cmd_vel_turtle2 = (
        '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: -0.5}}'
    )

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
        ExecuteProcess(
            cmd=[
                'ros2', 'topic', 'pub', '--rate', '10',
                '/turtle1/cmd_vel', 'geometry_msgs/msg/Twist',
                circle_cmd_vel_turtle1,
            ],
            output={
                'stdout': 'log',
                'stderr': 'screen'
            }
        ),
        ExecuteProcess(
            cmd=[
                'ros2', 'topic', 'pub', '--rate', '10',
                '/turtle2/cmd_vel', 'geometry_msgs/msg/Twist',
                circle_cmd_vel_turtle2,
            ],
            output={
                'stdout': 'log',
                'stderr': 'screen'
            }
        ),
        Node(
            package='turtlesim_supervisory_agent',
            executable='agent',
            name='supervisory_agent',
            arguments=['turtle1'],
        ),
        Node(
            package='turtlesim_supervisory_agent',
            executable='agent',
            name='supervisory_agent',
            arguments=['turtle2'],
        ),
    ])
