import asyncio
from sys import argv
import threading
from typing import Literal

import rclpy

from turtlesim_supervisory_agent.agent import TurtlesimAgentNode
from turtlesim_supervisory_agent.transport.ws import WebSocketTransport


async def main_async_loop(turtle_name: str, cleaning_circle_direction: Literal["clockwise", "counterclockwise"], telemetry_payload_interval: float | None):
    outbound_queue = asyncio.Queue()
    inbound_command_queue = asyncio.Queue()

    loop = asyncio.get_event_loop()

    # TODO: Make these configurable.
    robot_id = f"turtlesim_{turtle_name}"
    ws_url = "ws://localhost:8000/ws/agents"
    heartbeat_interval = 1/60
    
    transport = WebSocketTransport(ws_url, robot_id, inbound_command_queue, outbound_queue, heartbeat_interval)

    rclpy.init()
    agent_node = TurtlesimAgentNode(loop, inbound_command_queue, outbound_queue, robot_id, turtle_name, cleaning_circle_direction, telemetry_payload_interval)

    threading.Thread(target=rclpy.spin, args=(agent_node,), daemon=True).start()

    await transport.run()


def main():
    turtle_name = argv[1] if len(argv) > 1 else "turtle1"
    cleaning_circle_direction = argv[2] if len(argv) > 2 else "clockwise"
    if cleaning_circle_direction not in ["clockwise", "counterclockwise"]:
        print("Invalid cleaning circle direction. Must be 'clockwise' or 'counterclockwise'.")
        return

    telemetry_payload_interval = float(argv[3]) if len(argv) > 3 else None

    asyncio.run(main_async_loop(turtle_name, cleaning_circle_direction, telemetry_payload_interval))