import asyncio
from datetime import datetime, timedelta, timezone
import math
from rclpy.node import Node
from turtlesim.msg import Pose

"""
ROS2 Node to simulate a mobile robot and send telemetry data to the supervisory backend.

The lock is used to synchronize the access to the telemetry data.
"""
class TurtlesimAgentNode(Node):
    loop: asyncio.AbstractEventLoop
    queue: asyncio.Queue
    last_telemetry_state: dict
    last_payload_queued_timestamp: datetime | None
    robot_id: str
    
    def __init__(self, loop: asyncio.AbstractEventLoop, queue: asyncio.Queue, robot_id: str) -> None:
        super().__init__('turtlesim_supervisory_agent')

        self.loop = loop
        self.queue = queue
        self.last_telemetry_state = {}
        self.last_payload_queued_timestamp = None
        self.robot_id = robot_id

        self.get_logger().info('Turtlesim Supervisory Agent Node initialized')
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

        # We don't send the same payload unnecessarily.
        if self.last_telemetry_state == payload:
            if self.last_payload_queued_timestamp is not None and self.last_payload_queued_timestamp > datetime.now(timezone.utc) - timedelta(seconds=2):
                return
            else:
                self.queue_heartbeat()

        self.queue_telemetry(payload)

    def queue_heartbeat(self) -> None:
        data = {
            'type': 'heartbeat',
            'robot_id': self.robot_id,
            'payload': {
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
        }

        try:
            self.loop.call_soon_threadsafe(self.queue.put_nowait, data)
            self.last_payload_queued_timestamp = datetime.now(timezone.utc)
        except asyncio.QueueFull:
            self.get_logger().error(f"Queue is full, dropping heartbeat payload...")

    def queue_telemetry(self, payload: dict) -> None:
        data = {
            'type': 'telemetry',
            'robot_id': self.robot_id,
            'payload': payload
        }
        try:
            # Tells the eventloop to call the queue.put method in it's thread

            # This (ROS2 node) runs in a separate thread, so we need to tell
            # the eventloopto call the queue.put method in it's thread

            # This is a safe way to communicate between the ROS2 node and the
            # eventloop running the fastAPI app, because the queue is specific to the eventloop

            self.loop.call_soon_threadsafe(self.queue.put_nowait, data)

            self.last_payload_queued_timestamp = datetime.now(timezone.utc)
            self.last_telemetry_state = payload.copy()
        except asyncio.QueueFull:
            self.get_logger().error(f"Queue is full, dropping telemetry payload...")