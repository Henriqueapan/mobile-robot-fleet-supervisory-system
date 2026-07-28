from datetime import datetime, timezone
from typing import Any
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.websockets import WebSocketState

from app.models.messages import AgentInboundMessage, AgentOutboundMessage, ClientOutboundMessage
from app.core.interfaces.client_broadcaster import IClientBroadcaster

"""
Singleton class that manages the fleet of robot agents.

This class is responsible for:
- Managing the connection of robot agents to the fleet.
- Managing the state of the fleet.
- Broadcasting messages to all connected robot agents in the fleet.
- Ingesting messages from the robot agents.
"""
class Fleet:
    _instance = None # Singleton instance
    _initialized: bool = False
    _robot_fleet_last_state: dict[str, dict[str, Any]]
    _client_broadcaster: IClientBroadcaster

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._initialized = True

        # Only to be mutated by class methods
        self._robot_agent_sockets: dict[str, WebSocket] = {}
        self._robot_last_seen: dict[str, datetime] = {}
        self._robot_fleet_last_state: dict[str, dict[str, Any]] = {}

    def set_client_broadcaster(self, client_broadcaster: IClientBroadcaster):
        self._client_broadcaster = client_broadcaster
        
    def get_fleet_last_state(self) -> dict[str, dict[str, Any]]:
        """
        Returns the last state of the fleet.

        Returns:
            A dictionary containing the last state of the fleet, keyed by robot ID.
        """
        return self._robot_fleet_last_state

    def _add_robot_agent_socket(self, robot_id: str, socket: WebSocket):
        if robot_id in self._robot_agent_sockets:
            print(f"Robot {robot_id} already has an agent socket. Skipping registration.")
            self._update_robot_last_seen(robot_id)
            return

        self._robot_agent_sockets[robot_id] = socket
        
        self._robot_fleet_last_state[robot_id] = {}

        self._update_robot_last_seen(robot_id)

    def _remove_robot_agent_socket(self, robot_id: str) -> WebSocket:
        if robot_id not in self._robot_agent_sockets:
            raise ValueError(f"Robot {robot_id} does not have an agent socket registered to the fleet.")

        return self._robot_agent_sockets.pop(robot_id)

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
        await self.broadcast_robot_online_to_clients(robot_id)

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
        await self.broadcast_robot_offline_to_clients(robot_id)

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
                await self.broadcast_fleet_state_to_clients()
            case "heartbeat":
                self._update_robot_last_seen(robot_id)
            case _:
                print(f"Unknown message type: {msg_type}, skipping ingestion.")

    async def broadcast_to_fleet(self, message: AgentOutboundMessage):
        """
        Broadcasts a message to all connected robot agents in the fleet.

        If the socket is not connected, the message will not be broadcasted.

        Args:
            message: The message to broadcast. Must be a valid AgentOutboundMessage.
        """
        for robot_id, socket in self._robot_agent_sockets.items():
            if socket.client_state == WebSocketState.CONNECTED:
                try:
                    await socket.send_json(message.model_dump())
                    continue
                except WebSocketDisconnect:
                    print(f"Robot {robot_id} socket disconnected, skipping broadcast and removing from fleet.")
                    await self.unregister_robot_agent(robot_id)
                    continue
            else:
                print(f"Robot {robot_id} is not connected and socket is in state {socket.client_state}, skipping broadcast.")
                continue

    async def broadcast_fleet_state_to_clients(self):
        """
        Broadcasts the fleet state to all connected clients.

        Args:
            fleet_state: The fleet state to broadcast.
        """
        client_message = ClientOutboundMessage(
            type="fleet_state",
            payload=self._robot_fleet_last_state
        )

        await self._client_broadcaster.broadcast_fleet_state_update(client_message)

    async def broadcast_robot_online_to_clients(self, robot_id: str):

        client_message = ClientOutboundMessage(
            type="robot_online",
            payload={
                "robot_id": robot_id
            }
        )
        await self._client_broadcaster.broadcast_robot_online_update(client_message)
        
    async def broadcast_robot_offline_to_clients(self, robot_id: str):
        client_message = ClientOutboundMessage(
            type="robot_offline",
            payload={
                "robot_id": robot_id
            }
        )
        await self._client_broadcaster.broadcast_robot_offline_update(client_message)

    async def broadcast_robot_state_to_clients(self, robot_id: str):
        """
        Broadcasts the state of a robot to all connected clients.

        Args:
            robot_id: The ID of the robot to broadcast the state of.
        """
        if robot_id not in self._robot_fleet_last_state:
            print(f"Robot {robot_id} does not have a last state registered in the fleet, skipping broadcast.")
            return

        client_message = ClientOutboundMessage(
            type="robot_state",
            payload={
                "robot_id": robot_id,
                "state": self._robot_fleet_last_state[robot_id]
            }
        )
        await self._client_broadcaster.broadcast_robot_state_update(client_message)