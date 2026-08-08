from typing import Any
from app.exceptions.base import RobotAgentNotConnectedException, RobotAgentNotRegisteredException
from app.models.command import RobotCommandAckMessage
from app.models.robot_actions import RobotOfflineMessage, RobotOnlineMessage
from app.models.state import ClientFleetStateMessage, ClientFleetStatusMessage, ClientRobotStateMessage
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.websockets import WebSocketState
from app.core.fleet import Fleet
from app.core.interfaces.client_broadcaster import IClientBroadcaster
from app.models.telemetry import TelemetryMessage
from app.models.messages import ClientInboundMessage
from datetime import datetime, timedelta, timezone


class ClientManager(IClientBroadcaster):
    _active_client_sockets: dict[str, WebSocket]
    _instance = None # Singleton instance
    _initialized: bool = False
    _fleet: Fleet
    _id_sequence: int
    _fleet_state_broadcast_interval: float = 500 # Milliseconds
    _last_fleet_state_broadcast_datetime: datetime

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, broadcast_interval: float = 500):
        if self._initialized:
            return

        self._active_client_sockets: dict[str, WebSocket] = {}
        self._fleet = Fleet()
        self._id_sequence = 0
        self._initialized = True

        self._fleet_state_broadcast_interval = broadcast_interval
        self._last_fleet_state_broadcast_datetime = datetime.now(timezone.utc)

    def _generate_connection_id(self, host: str, port: int) -> str:
      """
      Generates a new, unique connection ID for a client.

      Impure function. Mutates the internal ID sequence.

      Args:
        host: The host of the client.
        port: The port of the client.

      Effects:
        Increments the internal ID sequence.

      Returns:
        A string containing the connection ID, padded with zeros to use up to 10 characters.
      """
      connection_id: str = host + ":" + str(port) + "_" + str(self._id_sequence)
      self._id_sequence += 1
      return connection_id.rjust(10, "0")

    def _register_client_socket(self, connection_id: str, websocket: WebSocket):
      self._active_client_sockets[connection_id] = websocket

    def _unregister_client_socket(self, connection_id: str):
      if connection_id not in self._active_client_sockets:
        raise ValueError(f"Client {connection_id} is not connected.")
      return self._active_client_sockets.pop(connection_id)

    async def connect(self, websocket: WebSocket):
      await websocket.accept()

      connection_id: str = self._generate_connection_id(websocket.client.host, websocket.client.port)

      self._register_client_socket(connection_id, websocket)

      print(f"Client {connection_id} connected.")

      try:
        last_known_fleet_state: dict[str, TelemetryMessage] = self._fleet.get_fleet_last_state()

        client_message = ClientFleetStateMessage(
          type="fleet_state",
          payload=last_known_fleet_state
        )

        await websocket.send_json(client_message.model_dump(mode="json"))

        last_known_fleet_status: dict[str, bool] = self._fleet.get_fleet_last_status()

        client_message = ClientFleetStatusMessage(
          type="fleet_status",
          payload=last_known_fleet_status
        )

        await websocket.send_json(client_message.model_dump(mode="json"))

      except WebSocketDisconnect:
        self._unregister_client_socket(connection_id)
        print(f"Client {connection_id} could not receive last known fleet state and was disconnected.")

    async def disconnect(self, connection_id: str, close_code: int = 1000, close_reason: str = "Requested disconnect"):
      if connection_id not in self._active_client_sockets:
        raise ValueError(f"Client {connection_id} is not connected.")

      socket: WebSocket = self._unregister_client_socket(connection_id)

      if socket and socket.client_state == WebSocketState.CONNECTED:
        try:
          await socket.close(code=close_code, reason=close_reason)
        except WebSocketDisconnect:
          pass
        finally:
          print(f"Client {connection_id} was disconnected.")
          
    async def broadcast_fleet_state_update(self, message: ClientFleetStateMessage, force: bool = False):
      """
      Broadcasts a fleet state update to all connected clients.
      Args:
        message: The fleet state message to broadcast.
        force: If True, the message will be broadcasted even if the last broadcast was less than the broadcast interval ago.
      Returns:
        None
      """

      now = datetime.now(timezone.utc)
      if not force and now - self._last_fleet_state_broadcast_datetime < timedelta(milliseconds=self._fleet_state_broadcast_interval):
          return

      for connection_id, socket in self._active_client_sockets.items():
        if socket.client_state == WebSocketState.CONNECTED:
          try:
            await socket.send_json(message.model_dump(mode="json"))
          except WebSocketDisconnect:
            self._unregister_client_socket(connection_id)
            print(f"Client {connection_id} could not receive fleet state update and was disconnected.")

    async def broadcast_robot_online_update(self, message: RobotOnlineMessage):
      """
      Broadcasts a robot online update to all connected clients.
      Args:
        message: The robot online message to broadcast.
      Returns:
        None
      """
      for connection_id, socket in self._active_client_sockets.items():
        if socket.client_state == WebSocketState.CONNECTED:
          try:
            await socket.send_json(message.model_dump(mode="json"))
          except WebSocketDisconnect:
            self._unregister_client_socket(connection_id)
            print(f"Client {connection_id} could not receive robot online update and was disconnected.")

    async def broadcast_robot_offline_update(self, message: RobotOfflineMessage):
      """
      Broadcasts a robot offline update to all connected clients.
      Args:
        message: The robot offline message to broadcast.
      Returns:
        None
      """

      for connection_id, socket in self._active_client_sockets.items():
        if socket.client_state == WebSocketState.CONNECTED:
          try:
            await socket.send_json(message.model_dump(mode="json"))
          except WebSocketDisconnect:
            self._unregister_client_socket(connection_id)
            print(f"Client {connection_id} could not receive robot offline update and was disconnected.")
    
    async def broadcast_robot_state_update(self, message: ClientRobotStateMessage):
      """
      Broadcasts a robot state update to all connected clients.
      Args:
        message: The robot state message to broadcast.
      Returns:
        None
      """

      for connection_id, socket in self._active_client_sockets.items():
        if socket.client_state == WebSocketState.CONNECTED:
          try:
            await socket.send_json(message.model_dump(mode="json"))
          except WebSocketDisconnect:
            self._unregister_client_socket(connection_id)
            print(f"Client {connection_id} could not receive robot state update and was disconnected.")

    async def broadcast_robot_command_ack_update(self, message: RobotCommandAckMessage):
      """
      Broadcasts a robot command acknowledgement update to all connected clients.
      Args:
        message: The robot command acknowledgement message to broadcast.
      Returns:
        None
      """
      for connection_id, socket in self._active_client_sockets.items():
        if socket.client_state == WebSocketState.CONNECTED:
          try:
            await socket.send_json(message.model_dump(mode="json"))
          except WebSocketDisconnect:
            self._unregister_client_socket(connection_id)
            print(f"Client {connection_id} could not receive robot command acknowledgement update and was disconnected.")

    async def ingest_client_message(self, message: ClientInboundMessage):
      """
      Ingests a client message and handles it accordingly. Pure function.
      Args:
        message: The client message to ingest.
      Returns:
        None
      """
      match message.type:
        case "robot_command":
          try:
            await self._fleet.handle_robot_command(message.robot_id, message.command)
          except (RobotAgentNotRegisteredException, RobotAgentNotConnectedException) as e:
            print(f"Error handling robot command: {e.message}")
            await self.broadcast_robot_command_ack_update(RobotCommandAckMessage(
              type="robot_command_ack",
              robot_id=message.robot_id,
              payload={
                "command": message.command,
                "acknowledged": False,
                "error": e.message
              }
            ))
        case _:
          raise ValueError(f"Invalid client message type: {message.type}")