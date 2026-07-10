from typing import Any, Literal
from pydantic import BaseModel, Field


AgentInboundMessageType = Literal["register", "telemetry", "heartbeat"]
AgentOutboundMessageType = Literal["telemetry", "robot_online", "robot_offline"]
CommandMessageType = Literal["command"]
ClientOutboundMessageType = Literal["fleet_state", "robot_state", "robot_online", "robot_offline", "command_ack"]

class AgentInboundMessage(BaseModel):
    type: AgentInboundMessageType
    robot_id: str = Field(min_length=1)
    payload: dict[str, Any] = Field(default_factory=dict)

class AgentOutboundMessage(BaseModel):
    type: AgentOutboundMessageType
    robot_id: str = Field(min_length=1)
    payload: dict[str, Any] | None = Field(default_factory=dict)

class CommandOutboundMessage(BaseModel):
    type: CommandMessageType = "command"
    robot_id: str = Field(min_length=1)
    payload: dict[str, Any] = Field(default_factory=dict)

class ClientOutboundMessage(BaseModel):
    type: ClientOutboundMessageType
    payload: dict[str, Any] = Field(default_factory=dict)