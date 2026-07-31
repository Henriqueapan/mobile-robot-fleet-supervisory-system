import json
from websockets.asyncio.client import connect
import asyncio

"""
Transport class to send messages to the supervisory backend via WebSocket.
Should run in the same eventloop thread as the outbound queue, it is not thread safe.
"""
class WebSocketTransport:
    ws_url: str
    robot_id: str
    outbound_queue: asyncio.Queue
    heartbeat_interval: float
    
    def __init__(self, ws_url: str, robot_id: str, outbound_queue: asyncio.Queue, heartbeat_interval: float = 1/60) -> None:
        self.ws_url = ws_url
        self.robot_id = robot_id
        self.outbound_queue = outbound_queue
        self.heartbeat_interval = heartbeat_interval
        
    async def run(self) -> None:
        async with connect(self.ws_url) as websocket:
            try:
                print(f"Attempting to register with the supervisory backend...")
                await websocket.send(json.dumps({
                    "type": "register", "robot_id": self.robot_id, "payload": {}
                }))
            except Exception as e:
                print(f"Error sending register message to websocket: {e}")
                print(f"Waiting 1 seconds before trying again...")
                await asyncio.sleep(1) # Wait 1 second before trying again   

            while True:
                outbount_message = await self.outbound_queue.get()

                try:
                    await websocket.send(json.dumps(outbount_message))
                except Exception as e:
                    print(f"Error sending message to websocket: {e}")
                    print(f"Waiting 1 seconds before trying again...")
                    await asyncio.sleep(1) # Wait 1 second before trying again

                try:
                    _ = await asyncio.wait_for(websocket.recv(), timeout=1.0) # Ignore the message, we only need to keep the connection buffer clear (for now)
               
                except Exception as e:
                    print(f"Error receiving message from websocket: {e}")

                await asyncio.sleep(self.heartbeat_interval) # 60 Hz at most by default