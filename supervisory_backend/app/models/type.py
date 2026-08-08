from typing import Literal

# -------------------------------------------------------------
# Agent inbound message types
AgentInboundMessageType = Literal["register", "telemetry", "heartbeat"]
AgentOutboundMessageType = Literal["telemetry", "fleet_state", "robot_online", "robot_offline"]

# -------------------------------------------------------------
# Command message types
CommandMessageType = Literal["command"]

# -------------------------------------------------------------
# Client outbound message types
ClientOutboundMessageType = Literal["fleet_state", "fleet_status", "robot_state", "robot_online", "robot_offline", "robot_command_ack"]