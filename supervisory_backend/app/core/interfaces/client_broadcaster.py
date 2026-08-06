# app/core/interfaces.py
from abc import ABC, abstractmethod
from datetime import datetime
from app.models.command import RobotCommandAckMessage
from app.models.robot_actions import RobotOfflineMessage, RobotOnlineMessage
from app.models.state import ClientFleetStateMessage, ClientRobotStateMessage
from app.models.telemetry import TelemetryMessage

class IClientBroadcaster(ABC):  
  @abstractmethod
  async def broadcast_fleet_state_update(self, message: ClientFleetStateMessage, force: bool = False):
    """
    Broadcasts a fleet state update to all connected clients.
    Args:
      message: The fleet state message to broadcast.
      force: If True, the message will be broadcasted even if the last broadcast was less than the broadcast interval ago.
    Returns:
      None
    """
    pass

  @abstractmethod
  async def broadcast_robot_online_update(self, message: RobotOnlineMessage):
    """
    Broadcasts a robot online update to all connected clients.
    Args:
      message: The robot online message to broadcast.
    Returns:
      None
    """
    pass
  
  @abstractmethod
  async def broadcast_robot_offline_update(self, message: RobotOfflineMessage):
    """
    Broadcasts a robot offline update to all connected clients.
    Args:
      message: The robot offline message to broadcast.
    Returns:
      None
    """
    pass

  @abstractmethod
  async def broadcast_robot_state_update(self, message: ClientRobotStateMessage):
    """
    Broadcasts a robot state update to all connected clients.
    Args:
      robot_id: The ID of the robot to broadcast the state of.
      message: The robot state (telemetry) message to broadcast.
    Returns:
      None
    """
    pass

  @abstractmethod
  async def broadcast_robot_command_ack_update(self, message: RobotCommandAckMessage):
    """
    Broadcasts a robot command acknowledgement update to all connected clients.
    Args:
      message: The robot command acknowledgement message to broadcast.
    Returns:
      None
    """
    pass