from typing import Literal, Union
from pydantic import BaseModel, Field

class RobotAgentRegisterMessage(BaseModel):
    type: Literal["register"]
    robot_id: str = Field(min_length=1)

class RobotOnlineMessage(BaseModel):
    type: Literal["robot_online"]
    robot_id: str = Field(min_length=1)

class RobotOfflineMessage(BaseModel):
    type: Literal["robot_offline"]
    robot_id: str = Field(min_length=1)