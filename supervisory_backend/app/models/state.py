from typing import Literal
from app.models.telemetry import TelemetryMessage
from pydantic import BaseModel, Field

FleetStatePayload = dict[str, TelemetryMessage]

class ClientFleetStateMessage(BaseModel):
    type: Literal["fleet_state"]
    payload: FleetStatePayload = Field(description="Telemetry data for the fleet")

class ClientRobotStateMessage(BaseModel):
    type: Literal["robot_state"]
    robot_id: str = Field(min_length=1)
    payload: TelemetryMessage = Field(description="Telemetry data for the robot")

class AgentFleetStateMessage(BaseModel):
    type: Literal["fleet_state"]
    payload: FleetStatePayload = Field(description="Telemetry data for the fleet")