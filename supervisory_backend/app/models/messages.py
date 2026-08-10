from typing import Annotated, Union
from app.models.telemetry import AgentTelemetryMessage
from pydantic import Field
from .robot_actions import RobotAgentRegisterMessage, RobotOnlineMessage, RobotOfflineMessage
from .state import AgentFleetStateMessage, ClientFleetStateMessage, ClientRobotStateMessage
from .heartbeat import AgentHeartbeatMessage
from .command import RobotCommandMessage, RobotCommandAckMessage

AgentInboundMessage = Annotated[
    Union[AgentTelemetryMessage, AgentHeartbeatMessage, RobotAgentRegisterMessage, RobotCommandAckMessage],
    Field(discriminator="type")
]

AgentOutboundMessage = Annotated[
    Union[AgentTelemetryMessage, AgentFleetStateMessage, RobotOnlineMessage, RobotOfflineMessage, RobotCommandMessage],
    Field(discriminator="type")
]

ClientInboundMessage = Annotated[
    Union[RobotCommandMessage],
    Field(discriminator="type")
]

ClientOutboundMessage = Annotated[
    Union[ClientFleetStateMessage, ClientRobotStateMessage, RobotOnlineMessage, RobotOfflineMessage, RobotCommandAckMessage],
    Field(discriminator="type")
]