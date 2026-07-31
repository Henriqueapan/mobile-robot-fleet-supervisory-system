export const FleetSocketStatus = {
  CONNECTING: "connecting",
  CONNECTED: "connected",
  DISCONNECTED: "disconnected",
  ERROR: "error",
} as const;

export type FleetSocketStatus =
  (typeof FleetSocketStatus)[keyof typeof FleetSocketStatus];

// TODO: Rename; it`s outbound from the servers`s perspective, not from the client`s perspective
export type ClientOutboundMessageType =
  | "fleet_state"
  | "robot_state"
  | "robot_online"
  | "robot_offline"
  | "command_ack";

// TODO: Edit this to make it more specific to the robot state
export type RobotState = Record<string, unknown>;

export type ClientOutboundMessage = {
  type: ClientOutboundMessageType;
  payload: Record<string, unknown>;
};

export type FleetStoreState = {
  status: FleetSocketStatus;
  robots: Record<string, RobotState>;
};

export type FleetSocketListener = (message: ClientOutboundMessage) => void;
