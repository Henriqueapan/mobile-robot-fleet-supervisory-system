import asyncio
import threading

import rclpy

from turtlesim_supervisory_agent.agent import TurtlesimAgentNode
from turtlesim_supervisory_agent.transport.ws import WebSocketTransport


async def main_async_loop():
    outbound_queue = asyncio.Queue()
    loop = asyncio.get_event_loop()
    robot_id = "turtlesim_1"
    ws_url = "ws://localhost:8000/ws/agents"
    heartbeat_interval = 1/60
    
    transport = WebSocketTransport(ws_url, robot_id, outbound_queue, heartbeat_interval)

    rclpy.init()
    agent_node = TurtlesimAgentNode(loop, outbound_queue, robot_id)

    threading.Thread(target=rclpy.spin, args=(agent_node,), daemon=True).start()

    await transport.run()


def main():    
    asyncio.run(main_async_loop())