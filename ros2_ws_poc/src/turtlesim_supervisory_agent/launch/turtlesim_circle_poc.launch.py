from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node


def generate_launch_description():
    # Constant cmd_vel produces a circular path (radius ≈ linear / angular).
    circle_cmd_vel = (
        '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.5}}'
    )

    return LaunchDescription([
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='turtlesim',
        ),
        ExecuteProcess(
            cmd=[
                'ros2', 'topic', 'pub', '--rate', '10',
                '/turtle1/cmd_vel', 'geometry_msgs/msg/Twist',
                circle_cmd_vel,
            ],
            output='screen',
        ),
        Node(
            package='turtlesim_supervisory_agent',
            executable='agent',
            name='supervisory_agent',
        ),
    ])
