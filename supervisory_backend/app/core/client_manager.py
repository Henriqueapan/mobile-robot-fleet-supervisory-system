from typing import Any
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.websockets import WebSocketState
from app.core.fleet import Fleet
from app.core.interfaces.client_broadcaster import IClientBroadcaster
from app.models.messages import ClientOutboundMessage


# TODO: Implement pydantic model validation for message type in this class
class ClientManager(IClientBroadcaster):
    _active_client_sockets: dict[str, WebSocket]
    _instance = None # Singleton instance
    _initialized: bool = False
    _fleet: Fleet
    _id_sequence: int

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._active_client_sockets: dict[str, WebSocket] = {}
        self._fleet = Fleet()
        self._id_sequence = 0
        self._initialized = True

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
        last_known_fleet_state: dict[str, dict[str, Any]] = self._fleet.get_fleet_last_state()

        payload = {
          "type": "fleet_state",
          "payload": last_known_fleet_state
        }
        await websocket.send_json(payload)
      except WebSocketDisconnect:
        self._unregister_client_socket(connection_id)
        print(f"Client {connection_id} could not receive last known fleet state and was disconnected.")

    async def disconnect(self, connection_id: str):
      if connection_id not in self._active_client_sockets:
        raise ValueError(f"Client {connection_id} is not connected.")

      socket: WebSocket = self._unregister_client_socket(connection_id)

      if socket and socket.client_state == WebSocketState.CONNECTED:
        try:
          await socket.close()
        except WebSocketDisconnect:
          pass
        finally:
          print(f"Client {connection_id} was disconnected.")
          
    async def broadcast_fleet_state_update(self, message: ClientOutboundMessage):
      """
      Broadcasts a fleet state update to all connected clients.
      Args:
        fleet_state: The fleet state to broadcast.

      Returns:
        None
      """

      if message.type != "fleet_state":
        print(f"Received invalid message type '{message.type}' for fleet state update, skipping broadcast.")
        print(f"Received message: {message.model_dump_json()}")
        return

      for connection_id, socket in self._active_client_sockets.items():
        if socket.client_state == WebSocketState.CONNECTED:
          try:
            await socket.send_json(message.model_dump_json())
          except WebSocketDisconnect:
            self._unregister_client_socket(connection_id)
            print(f"Client {connection_id} could not receive fleet state update and was disconnected.")

    async def broadcast_robot_online_update(self, message: ClientOutboundMessage):
      """
      Broadcasts a robot online update to all connected clients.
      Args:
        robot_id: The ID of the robot to broadcast the online state of.
      Returns:
        None
      """
      if message.type != "robot_online":
        print(f"Received invalid message type '{message.type}' for robot online update, skipping broadcast.")
        print(f"Received message: {message.model_dump_json()}")
        return

      for connection_id, socket in self._active_client_sockets.items():
        if socket.client_state == WebSocketState.CONNECTED:
          try:
            await socket.send_json(message.model_dump_json())
          except WebSocketDisconnect:
            self._unregister_client_socket(connection_id)
            print(f"Client {connection_id} could not receive robot online update and was disconnected.")

    async def broadcast_robot_offline_update(self, message: ClientOutboundMessage):
      """
      Broadcasts a robot offline update to all connected clients.
      Args:
        robot_id: The ID of the robot to broadcast the offline state of.
      Returns:
        None
      """
      if message.type != "robot_offline":
        print(f"Received invalid message type '{message.type}' for robot offline update, skipping broadcast.")
        print(f"Received message: {message.model_dump_json()}")
        return

      for connection_id, socket in self._active_client_sockets.items():
        if socket.client_state == WebSocketState.CONNECTED:
          try:
            await socket.send_json(message.model_dump_json())
          except WebSocketDisconnect:
            self._unregister_client_socket(connection_id)
            print(f"Client {connection_id} could not receive robot offline update and was disconnected.")
    
    async def broadcast_robot_state_update(self, message: ClientOutboundMessage):
      """
      Broadcasts a robot state update to all connected clients.
      Args:
        robot_state: The robot state to broadcast.
      Returns:
        None
      """

      if message.type != "robot_state":
        print(f"Received invalid message type '{message.type}' for robot state update, skipping broadcast.")
        print(f"Received message: {message.model_dump_json()}")
        return

      for connection_id, socket in self._active_client_sockets.items():
        if socket.client_state == WebSocketState.CONNECTED:
          try:
            await socket.send_json(message.model_dump_json())
          except WebSocketDisconnect:
            self._unregister_client_socket(connection_id)
            print(f"Client {connection_id} could not receive robot state update and was disconnected.")