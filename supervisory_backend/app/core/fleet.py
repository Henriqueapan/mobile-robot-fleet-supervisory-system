from datetime import datetime, timedelta, timezone
from app.models.command import RobotCommand, RobotCommandAckMessage, RobotCommandMessage
from app.models.robot_actions import RobotOfflineMessage, RobotOnlineMessage
from app.models.state import AgentFleetStateMessage, ClientFleetStateMessage, ClientRobotStateMessage
from app.models.telemetry import TelemetryMessage
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.websockets import WebSocketState

from app.models.messages import AgentInboundMessage, AgentOutboundMessage
from app.core.interfaces.client_broadcaster import IClientBroadcaster
from pydantic import TypeAdapter
from app.exceptions.base import RobotAgentNotConnectedException, RobotAgentNotRegisteredException
"""
Singleton class that manages the fleet of robot agents.
TODO: Rename this to fleet_manager, and the class to FleetManager.

This class is responsible for:
- Managing the connection of robot agents to the fleet.
- Managing the state of the fleet.
- Broadcasting messages to all connected robot agents in the fleet.
- Ingesting messages from the robot agents.
"""
class Fleet:
    _instance = None # Singleton instance
    _initialized: bool = False
    _client_broadcaster: IClientBroadcaster
    _agent_inbound_message_adapter: TypeAdapter[AgentInboundMessage]
    
    # Last known state (position, pose, etc.) per robot; intentionally retained after disconnect so the
    # dashboard can keep showing the last position.
    _robot_fleet_last_state: dict[str, TelemetryMessage]

    # Last known connection status per robot; intentionally retained after disconnect so the
    # dashboard can keep showing the last connection status.
    _robot_fleet_last_status: dict[str, bool]

    _fleet_broadcast_interval: float = 500 # Milliseconds
    _last_fleet_broadcast_datetime: datetime

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, fleet_broadcast_interval: float = 500):
        if self._initialized:
            return

        self._initialized = True

        # Only to be mutated by class methods
        self._robot_agent_sockets: dict[str, WebSocket] = {}
        self._robot_last_seen: dict[str, datetime] = {}
        # Last known pose per robot; intentionally retained after disconnect so the
        # dashboard can keep showing the last position.
        self._robot_fleet_last_state: dict[str, TelemetryMessage] = {}

        # Last known connection status per robot; intentionally retained after disconnect so the
        # dashboard can keep showing the last connection status.
        self._robot_fleet_last_status: dict[str, bool] = {}

        self._agent_inbound_message_adapter = TypeAdapter[AgentInboundMessage](AgentInboundMessage)

        self._fleet_broadcast_interval = fleet_broadcast_interval
        self._last_fleet_broadcast_datetime = datetime.now(timezone.utc)

        # TODO(presence): Keep pose and connection status as separate concerns.
        # - _robot_fleet_last_state: last valid telemetry only (never cleared on unregister).
        # - Presence: derive from _robot_agent_sockets (+ optional heartbeat timeout via
        #   _robot_last_seen); do not embed online/offline inside fleet_state payloads.
        # - Client WS: broadcast presence via dedicated messages only — robot_online /
        #   robot_offline deltas, plus a fleet_presence snapshot on client connect.
        # - Frontend: maintain poses and presence in separate maps; render last pose with
        #   a visual indicator for online/offline/stale.

    def set_client_broadcaster(self, client_broadcaster: IClientBroadcaster):
        self._client_broadcaster = client_broadcaster
        
    def get_fleet_last_state(self) -> dict[str, TelemetryMessage]:
        """
        Returns the last state of the fleet.

        Returns:
            A dictionary containing the last state of the fleet, keyed by robot ID.
        """
        return self._robot_fleet_last_state

    def get_fleet_last_status(self) -> dict[str, bool]:
        """
        Returns the last status of the fleet.

        Returns:
            A dictionary containing the last status of the fleet, keyed by robot ID and valued by a boolean indicating if the robot is online.
        """
        return self._robot_fleet_last_status

    def _add_robot_agent_socket(self, robot_id: str, socket: WebSocket):
        if robot_id in self._robot_agent_sockets:
            print(f"Robot {robot_id} already has an agent socket. Skipping registration.")
            self._update_robot_last_seen(robot_id)
            return

        self._robot_agent_sockets[robot_id] = socket

        self._update_robot_last_seen(robot_id)

    def _remove_robot_agent_socket(self, robot_id: str) -> WebSocket:
        if robot_id not in self._robot_agent_sockets:
            raise ValueError(f"Robot {robot_id} does not have an agent socket registered to the fleet.")

        return self._robot_agent_sockets.pop(robot_id)

    def _update_robot_last_seen(self, robot_id: str):
        self._robot_last_seen[robot_id] = datetime.now(timezone.utc)

    def _update_robot_fleet_last_state(self, robot_id: str, state: TelemetryMessage):
        self._robot_fleet_last_state[robot_id] = state

    def _update_robot_fleet_last_status(self, robot_id: str, status: bool):
        self._robot_fleet_last_status[robot_id] = status

    async def _handle_robot_register(self, robot_id: str, socket: WebSocket):
        self._add_robot_agent_socket(robot_id, socket)
        self._update_robot_fleet_last_status(robot_id, True)

        fleet_message = RobotOnlineMessage(
            type="robot_online",
            robot_id=robot_id,
        )

        await self.broadcast_to_fleet(fleet_message, True)
        await self.broadcast_robot_online_to_clients(robot_id)

    async def unregister_robot_agent(self, robot_id: str):
        """
        Unregisters a robot agent from the fleet. Idempotent if the robot is not registered in the fleet.

        Args:
            robot_id: The ID of the robot agent to unregister.

        Raises:
            ValueError: If the robot agent is not registered in the fleet.
        """
        if robot_id not in self._robot_agent_sockets:
            print(f"Robot {robot_id} is not registered in the fleet. Skipping unregistration.")
            return

        socket: WebSocket = self._remove_robot_agent_socket(robot_id)

        if socket and socket.client_state == WebSocketState.CONNECTED:
            try:
                await socket.close()
            except WebSocketDisconnect:
                pass
            finally:
                print(f"Robot {robot_id} was unregistered from the fleet.")

        self._update_robot_fleet_last_status(robot_id, False)

        fleet_message = RobotOfflineMessage(
            type="robot_offline",
            robot_id=robot_id,
        )

        await self.broadcast_to_fleet(fleet_message, True)
        await self.broadcast_robot_offline_to_clients(robot_id)

    async def ingest_robot_agent_message(self, message: AgentInboundMessage, socket: WebSocket | None = None):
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
        parsed_message = self._agent_inbound_message_adapter.validate_python(message)
        
        robot_id = parsed_message.robot_id

        match parsed_message.type:
            case "register":
                if socket is None:
                    raise ValueError("Socket is required for the register message.")
                
                await self._handle_robot_register(robot_id, socket)
            case "telemetry":
                payload = parsed_message.payload
                self._update_robot_fleet_last_state(robot_id, payload)
                # print(f"Robot {robot_id} telemetry received: {payload}")

                fleet_message = AgentFleetStateMessage(
                    type="fleet_state",
                    payload=self._robot_fleet_last_state
                )
                await self.broadcast_to_fleet(fleet_message)
                await self.broadcast_fleet_state_to_clients()
            case "robot_command_ack":
                payload = parsed_message.payload

                if payload.acknowledged:
                    print(f"Robot {robot_id} command acknowledged.\n")
                else:
                    print(f"Robot {robot_id} command failed.\nError: {payload.error}\n")

                robot_command_ack_message = RobotCommandAckMessage(
                    type="robot_command_ack",
                    robot_id=robot_id,
                    payload=payload,
                )
                
                await self._client_broadcaster.broadcast_robot_command_ack_update(robot_command_ack_message)
            case "heartbeat":
                self._update_robot_last_seen(robot_id)
            # Increment with unregister case. May be useful if the robot intentionally desired to disconnect from the fleet,
            # such as in case of a permanent shutdown.
            case _:
                print(f"Unknown message type: {parsed_message.type}, skipping ingestion.")

    async def broadcast_to_fleet(self, message: AgentOutboundMessage, force: bool = False):
        """
        Broadcasts a message to all connected robot agents in the fleet.

        If the socket is not connected, the message will not be broadcasted.

        Args:
            message: The message to broadcast. Must be a valid AgentOutboundMessage.
            force: If True, the message will be broadcasted even if the last broadcast was less than the broadcast interval ago.
        """
        now = datetime.now(timezone.utc)

        if not force and now - self._last_fleet_broadcast_datetime < timedelta(milliseconds=self._fleet_broadcast_interval):
            return

        for robot_id, socket in self._robot_agent_sockets.items():
            if socket.client_state == WebSocketState.CONNECTED:
                try:
                    await socket.send_json(message.model_dump(mode="json"))
                    continue
                except WebSocketDisconnect:
                    print(f"Robot {robot_id} socket disconnected, skipping broadcast and removing from fleet.")
                    await self.unregister_robot_agent(robot_id)
                    continue
            else:
                print(f"Robot {robot_id} is not connected and socket is in state {socket.client_state}, skipping broadcast.")
                continue
        self._last_fleet_broadcast_datetime = now

    async def broadcast_fleet_state_to_clients(self, force: bool = False):
        """
        Broadcasts the fleet state to all connected clients.

        Args:
            fleet_state: The fleet state to broadcast.
            force: If True, the client_broadcaster will broadcast the message even if the last broadcast was less than the broadcast interval ago.
        """
        client_message = ClientFleetStateMessage(
            type="fleet_state",
            payload=self._robot_fleet_last_state
        )

        await self._client_broadcaster.broadcast_fleet_state_update(client_message, force)

    async def broadcast_robot_online_to_clients(self, robot_id: str):

        client_message = RobotOnlineMessage(
            type="robot_online",
            robot_id=robot_id,
        )

        await self._client_broadcaster.broadcast_robot_online_update(client_message)
        
    async def broadcast_robot_offline_to_clients(self, robot_id: str):
        client_message = RobotOfflineMessage(
            type="robot_offline",
            robot_id=robot_id,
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

        client_message = ClientRobotStateMessage(
            type="robot_state",
            robot_id=robot_id,
            payload=self._robot_fleet_last_state[robot_id]
        )

        await self._client_broadcaster.broadcast_robot_state_update(client_message)

    async def handle_robot_command(self, robot_id: str, command: RobotCommand):
        """
        Handles a robot command.
        Args:
            robot_id: The ID of the robot to handle the command for.
            command: The command to handle.
        """
        if robot_id not in self._robot_agent_sockets:
            raise RobotAgentNotRegisteredException(robot_id)

        socket: WebSocket = self._robot_agent_sockets[robot_id]

        if socket and socket.client_state == WebSocketState.CONNECTED:
            try:
                robot_command_message = RobotCommandMessage(
                    type="robot_command",
                    robot_id=robot_id,
                    command=command,
                )
                await socket.send_json(robot_command_message.model_dump(mode="json"))
            except WebSocketDisconnect:
                print(f"Robot {robot_id} socket disconnected, skipping command and removing from fleet.")
                await self.unregister_robot_agent(robot_id)
                raise RobotAgentNotConnectedException(robot_id)
        else:
            raise RobotAgentNotConnectedException(robot_id)