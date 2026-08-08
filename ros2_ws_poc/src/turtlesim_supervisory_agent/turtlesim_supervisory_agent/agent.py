import asyncio
from datetime import datetime, timedelta, timezone
import math
from typing import Literal, Optional
from rclpy.node import Node, Publisher
from turtlesim.msg import Pose
from geometry_msgs.msg import Twist

from turtlesim_supervisory_agent.models.command import Command
from turtlesim_supervisory_agent.models.status import RobotStatus

# PoC adapter only: map turtlesim world units onto an ITF doubles court (metres).
# A real robot should publish map-frame metres directly — do not copy this into firmware.
COURT_LENGTH_M = 23.77
COURT_WIDTH_DOUBLES_M = 10.97
COURT_CENTER = (COURT_LENGTH_M / 2, COURT_WIDTH_DOUBLES_M / 2)
# Default turtlesim square world (see turtlesim background).
TURTLE_WORLD_X_MAX = 11.0889
TURTLE_WORLD_Y_MAX = 11.0889

# Action positions in court metres.
CLEAN_POINT = COURT_CENTER
CLEAN_POINT_LINEAR_TOL = 0.1 # metres

DOCK_POINT = (COURT_LENGTH_M / 2, 0)
DOCK_POINT_LINEAR_TOL = 0.05 # metres

ANGULAR_TOL = 0.07 # radians

# Target velocities in m/s and rad/s.
TARGET_LINEAR_VELOCITY = 0.5
TARGET_ANGULAR_VELOCITY = 0.5

CLEANING_CIRCLE_DIRECTION_TO_ANGULAR_VELOCITY = {
    "clockwise": -0.5,
    "counterclockwise": 0.5
}

"""
ROS2 Node to simulate a mobile robot and send telemetry data to the supervisory backend.

The lock is used to synchronize the access to the telemetry data.
"""
class TurtlesimAgentNode(Node):
    loop: asyncio.AbstractEventLoop
    inbound_command_queue: asyncio.Queue
    outbound_queue: asyncio.Queue

    last_telemetry_state: dict
    last_telemetry_payload_queued_timestamp: datetime | None
    telemetry_payload_interval: float

    robot_id: str
    turtle_name: str
    robot_status: RobotStatus 
    cmd_vel_publisher: Publisher
    cleaning_circle_direction: Literal["clockwise", "counterclockwise"]

    def __init__(
        self,
        loop: asyncio.AbstractEventLoop,
        inbound_command_queue: asyncio.Queue,
        outbound_queue: asyncio.Queue,
        robot_id: str,
        turtle_name: str,
        cleaning_circle_direction: Literal["clockwise", "counterclockwise"],
        telemetry_payload_interval: float = (1/60) * 1000 # milliseconds - 60 Hz
    ) -> None:
        super().__init__('turtlesim_supervisory_agent')

        self.loop = loop
        self.inbound_command_queue = inbound_command_queue
        self.outbound_queue = outbound_queue

        self.last_telemetry_state = {}
        self.last_telemetry_payload_queued_timestamp = None
        self.telemetry_payload_interval = telemetry_payload_interval

        self.robot_id = robot_id
        self.turtle_name = turtle_name
        self.robot_status = RobotStatus.IDLE
        self.cmd_vel_publisher = self.create_publisher(Twist, f'/{self.turtle_name}/cmd_vel', 10)
        self.cleaning_circle_direction = cleaning_circle_direction

        self.get_logger().info('Turtlesim Supervisory Agent Node initialized')
        self.create_subscription(Pose, f'/{self.turtle_name}/pose', self.pose_callback, 10)

        self.create_timer(0.1, self.status_timer_callback) # 0.1 seconds interval - 10 Hz

        loop.create_task(self.handle_inbound_commands())

    # TODO: use a padding to allow the robot to be outside of the court. Wait until frontend supports this to implement.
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

        now = datetime.now(timezone.utc)

        # We don't send the same payload unnecessarily.
        if self.last_telemetry_state == payload:
            if self.last_telemetry_payload_queued_timestamp is not None and now - self.last_telemetry_payload_queued_timestamp > timedelta(seconds=2):
                return
            else:
                self.queue_heartbeat()
        elif self.last_telemetry_payload_queued_timestamp is None or now - self.last_telemetry_payload_queued_timestamp > timedelta(milliseconds=self.telemetry_payload_interval):
            self.queue_telemetry(payload)
            self.last_telemetry_payload_queued_timestamp = datetime.now(timezone.utc)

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
            self.last_telemetry_payload_queued_timestamp = datetime.now(timezone.utc)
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

            self.last_telemetry_payload_queued_timestamp = datetime.now(timezone.utc)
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

    def _calculate_linear_distance_to_point(self, point: tuple[float, float]) -> float:
        """
        Calculates the linear distance to a point in court metres.
        Args:
            point: The point to calculate the distance to, in court metres.
        Returns:
            The distance in court metres.
        """
        current_position = (self.last_telemetry_state["x"], self.last_telemetry_state["y"])

        return math.sqrt((current_position[0] - point[0])**2 + (current_position[1] - point[1])**2)

    def _calculate_angular_distance_to_point_radians(self, point: tuple[float, float]) -> float:
        """
        Calculates the angular distance between the current orientation and the orientation to face the point.
        Args:
            point: The point to calculate the angle to, in court metres.
        Returns:
            The angle in radians.
        """
        current_orientation = self.last_telemetry_state["theta"]
        
        current_position = (self.last_telemetry_state["x"], self.last_telemetry_state["y"])
        
        # Calculates the angle between the line that crosses the current position and the point, and the x-axis in radians.
        # This is the angle that the robot needs to achieve for it's orientation to face the point (trigonometry).
        target_orientation = math.atan2(point[1] - current_position[1], point[0] - current_position[0])

        angular_error = target_orientation - current_orientation

        # Normalizes the angular error to the range of -pi to pi, ensuring the shortest angular distance is returned.
        # E.g. if the current orientation is 3 and the target orientation is -3, the error is 6, but the shortest distance is actually ~+0.28, not 6.
        # This works because sin(angular_error) and cos(angular_error) are periodic in 2pi, and wrapping them with atan2 returns the same angle but normalized to the shortest representation.
        return math.atan2(math.sin(angular_error), math.cos(angular_error))

    def _publish_cmd_vel(self, linear_velocity: float, angular_velocity: float) -> None:
        """
        Publishes a cmd_vel message to the turtlesim.
        Args:
            linear_velocity: The linear velocity to publish, in m/s.
            angular_velocity: The angular velocity to publish, in rad/s.
        """
        try: 
            _linear_velocity = float(linear_velocity)
            _angular_velocity = float(angular_velocity)
        except ValueError:
            self.get_logger().error(f"Invalid linear or angular velocity: {linear_velocity} or {angular_velocity}, converting to float failed.")
            return

        cmd_vel = Twist()
        cmd_vel.linear.x = _linear_velocity
        cmd_vel.angular.z = _angular_velocity
        self.cmd_vel_publisher.publish(cmd_vel)

    def _move_to_point(self, point: tuple[float, float], linear_distance_tolerance: float, angular_distance_tolerance: float) -> bool:
        """
        Moves the robot to a point in court metres, and yaws towards the point.
        First checks if the robot needs to yaw towards the point, then checks if the robot needs to move towards the point.
        Executes yaw or linear movement, but not both at the same time.
        Args:
            point: The point to move to, in court metres.
            linear_distance_tolerance: The linear distance tolerance, in court metres.
            angular_distance_tolerance: The angular distance tolerance, in radians.
        Returns:
            True if the robot has reached the point, False otherwise.
        """
        angular_distance = self._calculate_angular_distance_to_point_radians(point)
        if abs(angular_distance) > angular_distance_tolerance:
            self._publish_cmd_vel(0, TARGET_ANGULAR_VELOCITY if angular_distance > 0 else -TARGET_ANGULAR_VELOCITY)
            return False
        
        linear_distance = self._calculate_linear_distance_to_point(point)
        if abs(linear_distance) > linear_distance_tolerance:
            self._publish_cmd_vel(TARGET_LINEAR_VELOCITY, 0)
            return False
        
        return True

    def status_timer_callback(self) -> None:
        """
        Updates the robot status based on the current position and velocity.
        """
        if not self.last_telemetry_state:
            return

        match self.robot_status:
            case RobotStatus.MOVING_TO_CLEAN:
                if self._move_to_point(CLEAN_POINT, CLEAN_POINT_LINEAR_TOL, ANGULAR_TOL):
                    self.robot_status = RobotStatus.CLEANING
            case RobotStatus.CLEANING:
                self._publish_cmd_vel(TARGET_LINEAR_VELOCITY, CLEANING_CIRCLE_DIRECTION_TO_ANGULAR_VELOCITY[self.cleaning_circle_direction])
            case RobotStatus.MOVING_TO_CHARGING_DOCK:
                if self._move_to_point(DOCK_POINT, DOCK_POINT_LINEAR_TOL, ANGULAR_TOL):
                    self.robot_status = RobotStatus.CHARGING
            case RobotStatus.CHARGING:
                self._publish_cmd_vel(0, 0)
            case RobotStatus.IDLE:
                self._publish_cmd_vel(0, 0)
            case RobotStatus.HALTED:
                self._publish_cmd_vel(0, 0)
            case _:
                self.get_logger().error(f"Unknown robot status: {self.robot_status}")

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
                case Command.CLEAN:
                    if self.robot_status in [RobotStatus.MOVING_TO_CLEAN, RobotStatus.CLEANING]:
                        self.get_logger().error(f"Robot is already cleaning or preparing to clean, cannot start cleaning again. Current status: {self.robot_status}")
                        self.queue_command_acknowledgement(command, False, f"Robot is already cleaning or preparing to clean, cannot start cleaning again.")
                        continue

                    self.get_logger().info("Starting robot...")

                    self.queue_command_acknowledgement(command, True)
                    self.robot_status = RobotStatus.MOVING_TO_CLEAN
                case Command.DOCK:
                    if self.robot_status in [RobotStatus.MOVING_TO_CHARGING_DOCK, RobotStatus.CHARGING]:
                        self.get_logger().error(f"Robot is already charging or preparing to charge, cannot dock again. Current status: {self.robot_status}")
                        self.queue_command_acknowledgement(command, False, f"Robot is already charging or preparing to charge, cannot dock again.")
                        continue

                    self.get_logger().info("Starting robot docking...")
                    self.queue_command_acknowledgement(command, True)
                    self.robot_status = RobotStatus.MOVING_TO_CHARGING_DOCK
                case Command.HALT:
                    if self.robot_status in [RobotStatus.HALTED]:
                        self.get_logger().error(f"Robot is already halted, cannot halt again. Current status: {self.robot_status}")
                        self.queue_command_acknowledgement(command, False, f"Robot is already halted, cannot halt again.")
                        continue

                    self.get_logger().info("Halting robot...")
                    self.queue_command_acknowledgement(command, True)
                    self.robot_status = RobotStatus.HALTED
                case _:
                    self.get_logger().error(f"Unknown command: {command}")
                    self.queue_command_acknowledgement(command, False, f"Unknown command: {command}")

                    self.robot_status = RobotStatus.IDLE