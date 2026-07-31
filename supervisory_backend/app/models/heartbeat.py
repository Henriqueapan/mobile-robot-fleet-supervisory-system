from typing import Literal
from pydantic import BaseModel, Field

class AgentHeartbeatMessage(BaseModel):
    type: Literal["heartbeat"]
    robot_id: str = Field(min_length=1)