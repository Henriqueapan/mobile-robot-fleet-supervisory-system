import asyncio
from datetime import datetime, timedelta, timezone
import math
from typing import Optional
from rclpy.node import Node
from turtlesim.msg import Pose

from turtlesim_supervisory_agent.models.command import Command

# PoC adapter only: map turtlesim world units onto an ITF doubles court (metres).
# A real robot should publish map-frame metres directly — do not copy this into firmware.
COURT_LENGTH_M = 23.77
COURT_WIDTH_DOUBLES_M = 10.97
# Default turtlesim square world (see turtlesim background).
TURTLE_WORLD_X_MAX = 11.0889
TURTLE_WORLD_Y_MAX = 11.0889

"""
ROS2 Node to simulate a mobile robot and send telemetry data to the supervisory backend.

The lock is used to synchronize the access to the telemetry data.
"""
class TurtlesimAgentNode(Node):
    loop: asyncio.AbstractEventLoop
    inbound_command_queue: asyncio.Queue
    outbound_queue: asyncio.Queue
    last_telemetry_state: dict
    last_payload_queued_timestamp: datetime | None
    robot_id: str
    turtle_name: str
    
    def __init__(self, loop: asyncio.AbstractEventLoop, inbound_command_queue: asyncio.Queue, outbound_queue: asyncio.Queue, robot_id: str, turtle_name: str) -> None:
        super().__init__('turtlesim_supervisory_agent')

        self.loop = loop
        self.inbound_command_queue = inbound_command_queue
        self.outbound_queue = outbound_queue
        self.last_telemetry_state = {}
        self.last_payload_queued_timestamp = None
        self.robot_id = robot_id
        self.turtle_name = turtle_name

        self.get_logger().info('Turtlesim Supervisory Agent Node initialized')
        self.create_subscription(Pose, f'/{self.turtle_name}/pose', self.pose_callback, 10)

        loop.create_task(self.handle_inbound_commands())

    def _remap_to_court_metres(self, x_turtle: float, y_turtle: float) -> tuple[float, float]:
        """Scale turtlesim pose into ITF doubles frame (origin bottom-left)."""
        x_m = (x_turtle / TURTLE_WORLD_X_MAX) * COURT_LENGTH_M
        y_m = (y_turtle / TURTLE_WORLD_Y_MAX) * COURT_WIDTH_DOUBLES_M
        return x_m, y_m

    def pose_callback(self, msg: Pose) -> None:
        # self.get_logger().info("Turtlesim Pose received")
        # self.get_logger().info(f"Turtlesim Pose: {msg.x}, {msg.y}, {msg.theta}")

        x_m, y_m = self._remap_to_court_metres(msg.x, msg.y)

        # Payload in court metres + radians (frontend treats this as a real court).
        payload = {
            'x': x_m,
            'y': y_m,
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
            self.loop.call_soon_threadsafe(self.outbound_queue.put_nowait, data)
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

            self.loop.call_soon_threadsafe(self.outbound_queue.put_nowait, data)

            self.last_payload_queued_timestamp = datetime.now(timezone.utc)
            self.last_telemetry_state = payload.copy()
        except asyncio.QueueFull:
            self.get_logger().error(f"Queue is full, dropping telemetry payload...")

    def queue_command_acknowledgement(self, command: Command, acknowledged: bool, error: Optional[str] = None) -> None:
        """
        Queues a command acknowledgement message to the outbound queue.
        Args:
            command: The command that was acknowledged.
            acknowledged: Whether the command was acknowledged by the robot.
            error: The error message if the command failed.
        Returns:
            None
        """
        data = {
            'type': 'robot_command_ack',
            'robot_id': self.robot_id,
            'payload': {
                'command': command.value,
                'acknowledged': acknowledged,
                'error': error
            }
        }
        self.loop.call_soon_threadsafe(self.outbound_queue.put_nowait, data)

    def _validate_command_message(self, command_message: dict) -> bool:
        """
        Validates a command message.
        Args:
            command_message: The command message to validate.
        Returns:
            True if the command message is valid, False otherwise.
        """
        if "type" not in command_message or "robot_id" not in command_message or "command" not in command_message:
            return False
            
        if (
            command_message["type"] != "robot_command"
            or command_message["robot_id"] != self.robot_id
            or command_message["command"] not in Command
        ):
            return False

        return True

    def _parse_command_message(self, command_message: dict) -> Command:
        """
        Parses a necessarily valid command message into a Command enum.
        This is a wrapper to type hint the command enum.
        Args:
            command_message: The command message to parse.
        Returns:
            The command enum.
        """
        return Command(command_message["command"])

    async def handle_inbound_commands(self) -> None:
        while True:
            command_message = await self.inbound_command_queue.get() # Blocks until a command is received.

            if not self._validate_command_message(command_message):
                self.get_logger().error(f"Invalid command message: {command_message}, removing from queue and skipping...")
                self.inbound_command_queue.task_done()
                continue

            command = self._parse_command_message(command_message)

            self.get_logger().info(f"Received command: {command}")

            match command:
                case Command.START:
                    self.get_logger().info("Starting robot...")
                    self.queue_command_acknowledgement(command, True)
                case Command.STOP:
                    self.get_logger().info("Stopping robot...")
                    self.queue_command_acknowledgement(command, True)
                case _:
                    self.get_logger().error(f"Unknown command: {command}")
                    self.queue_command_acknowledgement(command, False, f"Unknown command: {command}")