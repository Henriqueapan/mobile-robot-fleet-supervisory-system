import asyncio
from sys import argv
import threading

import rclpy

from turtlesim_supervisory_agent.agent import TurtlesimAgentNode
from turtlesim_supervisory_agent.transport.ws import WebSocketTransport


async def main_async_loop(turtle_name: str):
    outbound_queue = asyncio.Queue()
    loop = asyncio.get_event_loop()
    robot_id = f"turtlesim_{turtle_name}"
    ws_url = "ws://localhost:8000/ws/agents"
    heartbeat_interval = 1/60
    
    transport = WebSocketTransport(ws_url, robot_id, outbound_queue, heartbeat_interval)

    rclpy.init()
    agent_node = TurtlesimAgentNode(loop, outbound_queue, robot_id, turtle_name)

    threading.Thread(target=rclpy.spin, args=(agent_node,), daemon=True).start()

    await transport.run()


def main():
    turtle_name = argv[1] if len(argv) > 1 else "turtle1"
    asyncio.run(main_async_loop(turtle_name))