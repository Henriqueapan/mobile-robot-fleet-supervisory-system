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