from typing import Annotated, Any, Union
from app.models.telemetry import AgentTelemetryMessage
from pydantic import BaseModel, Field
from .type import CommandMessageType
from .robot_actions import AgentRegisterMessage, RobotOnlineMessage, RobotOfflineMessage
from .state import AgentFleetStateMessage, ClientFleetStateMessage, ClientRobotStateMessage
from .heartbeat import AgentHeartbeatMessage

AgentInboundMessage = Annotated[
    Union[AgentTelemetryMessage, AgentHeartbeatMessage, AgentRegisterMessage],
    Field(discriminator="type")
]

AgentOutboundMessage = Annotated[
    Union[AgentTelemetryMessage, AgentFleetStateMessage, RobotOnlineMessage, RobotOfflineMessage],
    Field(discriminator="type")
]

class CommandOutboundMessage(BaseModel):
    type: CommandMessageType = "command"
    robot_id: str = Field(min_length=1)
    payload: dict[str, Any] = Field(default_factory=dict)

ClientOutboundMessage = Annotated[
    Union[ClientFleetStateMessage, ClientRobotStateMessage, RobotOnlineMessage, RobotOfflineMessage],
    Field(discriminator="type")
]