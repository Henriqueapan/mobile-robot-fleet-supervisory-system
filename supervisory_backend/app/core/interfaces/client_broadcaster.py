# app/core/interfaces.py
from abc import ABC, abstractmethod
from typing import Any

class IClientBroadcaster(ABC):
    @abstractmethod
    async def broadcast_fleet_state_update(self, fleet_state: dict[str, dict[str, Any]]):
      """
      Broadcasts a fleet state update to all connected clients.
      Args:
        fleet_state: The fleet state to broadcast.

      Returns:
        None
      """
      pass

    @abstractmethod
    async def broadcast_robot_online_update(self, robot_id: str):
      """
      Broadcasts a robot online update to all connected clients.
      Args:
        robot_id: The ID of the robot to broadcast the online state of.
      Returns:
        None
      """
      pass
    
    @abstractmethod
    async def broadcast_robot_offline_update(self, robot_id: str):
      """
      Broadcasts a robot offline update to all connected clients.
      Args:
        robot_id: The ID of the robot to broadcast the offline state of.
      Returns:
        None
      """
      pass

    @abstractmethod
    async def broadcast_robot_state_update(self, robot_id: str, robot_state: dict[str, Any]):
      """
      Broadcasts a robot state update to all connected clients.
      Args:
        robot_id: The ID of the robot to broadcast the state of.
        robot_state: The state of the robot to broadcast.
      Returns:
        None
      """
      pass