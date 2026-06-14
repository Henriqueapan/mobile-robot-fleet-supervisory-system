import math
from rclpy.node import Node
from turtlesim.msg import Pose
import threading

"""
ROS2 Node to bridge the turtlesim telemetry data to the asyncio queue.

The lock is used to synchronize the access to the telemetry data.
"""
class TurtlesimTelemetryBridgeNode(Node):
    lock: threading.Lock
    State: dict

    def __init__(self, lock: threading.Lock, state: dict) -> None:
        super().__init__('turtlesim_telemetry_bridge')

        self.lock = lock
        self.state = state

        self.get_logger().info('Turtlesim Telemetry Bridge Node initialized')
        self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)

    def pose_callback(self, msg: Pose) -> None:
        # self.get_logger().info("Turtlesim Pose received")
        # self.get_logger().info(f"Turtlesim Pose: {msg.x}, {msg.y}, {msg.theta}")

        # Simple payload with 2D position, orientation and celerities
        payload = {
            'x': msg.x,
            'y': msg.y,
            'theta': msg.theta,
            'theta_deg': msg.theta * 180 / math.pi,
            'linear_velocity': msg.linear_velocity,
            'angular_velocity': msg.angular_velocity
        }

        with self.lock:
            self.state.update(payload)

        # To be implemented. We are not using a queue yet.
        # Tells the eventloop to call the queue.put method in it's thread

        # This (ROS2 node) runs in a separate thread, so we need to tell
        # the eventloopto call the queue.put method in it's thread

        # This is a safe way to communicate between the ROS2 node and the
        # eventloop running the fastAPI app, because the queue is specific to the eventloop
        # try:
        #     self.loop.call_soon_threadsafe(self.queue.put_nowait, payload)
        # except asyncio.QueueFull:
        #     self.get_logger().error(f"Queue is full, dropping payload...")