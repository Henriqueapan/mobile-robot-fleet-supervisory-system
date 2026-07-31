from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

class TelemetryMessage(BaseModel):
  # This could change based on what type of robot/agent is being used
    x: float = Field(description="Meters, ITF court coordinates (remapped from turtlesim)")
    y: float = Field(description="Meters, ITF court coordinates (remapped from turtlesim)")
    theta: float = Field(description="Radians")
    theta_deg: float = Field(description="Degrees")
    linear_velocity: float = Field(description="Meters per second")
    angular_velocity: float = Field(description="Radians per second")

# Do not think we will ever need this timestamp property for outbound telemetry messages
# destined to the fleet.

# class TelemetryPayload(BaseModel):
#   timestamp: datetime = Field(description="Timestamp of the telemetry data")
#   message: TelemetryMessage = Field(description="Telemetry data for the robot")

class AgentTelemetryMessage(BaseModel):
    type: Literal["telemetry"]
    robot_id: str = Field(min_length=1)
    payload: TelemetryMessage = Field(description="Telemetry data for the robot")