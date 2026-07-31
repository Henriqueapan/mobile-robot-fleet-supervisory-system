export const FleetSocketStatus = {
  CONNECTING: "connecting",
  CONNECTED: "connected",
  DISCONNECTED: "disconnected",
  ERROR: "error",
} as const;

export type FleetSocketStatus =
  (typeof FleetSocketStatus)[keyof typeof FleetSocketStatus];

export type ClientInboundMessageType =
  | "fleet_state"
  | "robot_state"
  | "robot_online"
  | "robot_offline"
  | "command_ack";

// TODO: Edit this to make it more specific to the robot state
export type RobotState = Record<string, unknown>;

export type ClientInboundMessage = {
  type: ClientInboundMessageType;
  robot_id: string;
  payload: Record<string, unknown>;
};

export type FleetStoreState = {
  status: FleetSocketStatus;
  robots: Record<string, RobotState>;
};

export type FleetSocketListener = (message: ClientInboundMessage) => void;

export type SvgPoint = { x: number; y: number };
