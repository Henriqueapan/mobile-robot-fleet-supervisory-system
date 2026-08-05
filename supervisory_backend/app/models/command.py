from typing import Literal, Optional
from pydantic import BaseModel, Field

# -------------------------------------------------------------
# Robot command types
# - start: Start the cleaning routine
# - stop: Stop the cleaning routine and return to the charging station
RobotCommand = Literal['start', 'stop']

class RobotCommandAckPayload(BaseModel):
    command: RobotCommand = Field(description="The command that was acknowledged")
    acknowledged: bool = Field(description="Whether the command was acknowledged by the robot")
    error: Optional[str] = Field(description="The error message if the command failed", default=None)

# -------------------------------------------------------------
# Robot command messages

# Robot command message received from the client and sent to the robot's agent
class RobotCommandMessage(BaseModel):
    type: Literal["robot_command"]
    robot_id: str = Field(min_length=1)
    command: RobotCommand = Field(description="The command to send to the robot", min_length=1)

# Robot command acknowledgement message received from the robot's agent and sent to the client
class RobotCommandAckMessage(BaseModel):
    type: Literal["robot_command_ack"]
    robot_id: str = Field(min_length=1)
    payload: RobotCommandAckPayload = Field(description="The acknowledgement payload for the command")