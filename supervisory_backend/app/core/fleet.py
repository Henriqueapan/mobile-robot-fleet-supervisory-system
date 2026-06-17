from datetime import datetime, timezone
from typing import Any
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.websockets import WebSocketState

from app.models.messages import AgentInboundMessage, AgentOutboundMessage

"""
Singleton class that manages the fleet of robot agents.

This class is responsible for:
- Managing the connection of robot agents to the fleet.
- Managing the state of the fleet.
- Broadcasting messages to all connected robot agents in the fleet.
- Ingesting messages from the robot agents.
"""
class Fleet:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        # Only to be mutated by class methods
        self._robot_agent_sockets: dict[str, WebSocket] = {}
        self._robot_last_seen: dict[str, datetime] = {}
        self._robot_fleet_last_state: dict[str, dict[str, Any]] = {}

    def _add_robot_agent_socket(self, robot_id: str, socket: WebSocket):
        if robot_id in self._robot_agent_sockets:
            print(f"Robot {robot_id} already has an agent socket. Skipping registration.")
            self._update_robot_last_seen(robot_id)
            return

        self._robot_agent_sockets[robot_id] = socket
        
        self._robot_fleet_last_state[robot_id] = {}

        self._update_robot_last_seen(robot_id)

    def _remove_robot_agent_socket(self, robot_id: str):
        if robot_id not in self._robot_agent_sockets:
            raise ValueError(f"Robot {robot_id} does not have an agent socket registered to the fleet.")

        self._robot_agent_sockets.pop(robot_id)

    def _update_robot_last_seen(self, robot_id: str):
        self._robot_last_seen[robot_id] = datetime.now(timezone.utc)

    def _update_robot_fleet_last_state(self, robot_id: str, state: dict[str, Any]):
        self._robot_fleet_last_state[robot_id] = state

    async def _handle_robot_register(self, robot_id: str, socket: WebSocket):
        self._add_robot_agent_socket(robot_id, socket)
        self._update_robot_last_seen(robot_id)

        fleet_message = AgentOutboundMessage(
            type="robot_online",
            robot_id=robot_id,
            payload={
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "message": {}
            }
        )
        await self.broadcast_to_fleet(fleet_message)

    """
    Unregisters a robot agent from the fleet.

    Args:
        robot_id: The ID of the robot agent to unregister.

    Raises:
        ValueError: If the robot agent is not registered in the fleet.
    """
    async def unregister_robot_agent(self, robot_id: str):
        if robot_id not in self._robot_agent_sockets:
            raise ValueError(f"Robot {robot_id} is not registered in the fleet.")

        socket: WebSocket = self._remove_robot_agent_socket(robot_id)

        if socket and socket.client_state == WebSocketState.CONNECTED:
            try:
                await socket.close()
            except WebSocketDisconnect:
                pass
            finally:
                print(f"Robot {robot_id} was unregistered from the fleet.")

        fleet_message = AgentOutboundMessage(
            type="robot_offline",
            robot_id=robot_id,
            payload={
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "message": {}
            }
        )
        await self.broadcast_to_fleet(fleet_message)

    """
    Ingests a message from the robot agent.

    If the message type is register, the socket must be provided.
    If the message is of any other type, the socket must not be provided.
    
    Args:
        message: The message to ingest. Must be a valid AgentInboundMessage.
        socket: The socket to use for the message. Must be provided if the message type is register.

    Raises:
        ValueError: If the message type is register and the socket is not provided.
    """
    async def ingest_robot_agent_message(self, message: AgentInboundMessage, socket: WebSocket | None = None):
        msg_type = message.type
        robot_id = message.robot_id
        payload = message.payload

        match msg_type:
            case "register":
                if socket is None:
                    raise ValueError("Socket is required for the register message.")
                
                await self._handle_robot_register(robot_id, socket)
            case "telemetry":
                self._update_robot_fleet_last_state(robot_id, payload)
                print(f"Robot {robot_id} telemetry received: {payload}")

                fleet_message = AgentOutboundMessage(
                    type="telemetry",
                    robot_id=robot_id,
                    payload={
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "message": payload
                    }
                )
                await self.broadcast_to_fleet(fleet_message)
            case "heartbeat":
                self._update_robot_last_seen(robot_id)
            case _:
                print(f"Unknown message type: {msg_type}, skipping ingestion.")


    """
    Broadcasts a message to all connected robot agents in the fleet.

    If the socket is not connected, the message will not be broadcasted.

    Args:
        message: The message to broadcast. Must be a valid AgentOutboundMessage.
    """
    async def broadcast_to_fleet(self, message: AgentOutboundMessage):
        for robot_id, socket in self._robot_agent_sockets.items():
            if socket.client_state == WebSocketState.CONNECTED:
                await socket.send_json(message.model_dump_json())
                continue
            else:
                print(f"Robot {robot_id} is not connected and socket is in state {socket.client_state}, skipping broadcast.")
                continue