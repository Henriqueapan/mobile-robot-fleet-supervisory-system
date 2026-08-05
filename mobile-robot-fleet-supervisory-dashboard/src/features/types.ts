export const FleetSocketStatus = {
  CONNECTING: "connecting",
  CONNECTED: "connected",
  DISCONNECTED: "disconnected",
  ERROR: "error",
} as const;

export type FleetSocketStatus =
  (typeof FleetSocketStatus)[keyof typeof FleetSocketStatus];

// ---------------------------------------------------------------------------
// Payloads (mirrors TelemetryMessage, FleetStatePayload, FleetStatusPayload)
// ---------------------------------------------------------------------------

export interface ITelemetryMessage {
  /** Metres, ITF court coordinates. */
  x: number;
  /** Metres, ITF court coordinates. */
  y: number;
  /** Radians. */
  theta: number;
  /** Degrees. */
  theta_deg: number;
  /** Metres per second. */
  linear_velocity: number;
  /** Radians per second. */
  angular_velocity: number;
}

/** Alias used by UI/store; same shape as backend TelemetryMessage. */
export type IRobotState = ITelemetryMessage;

/** Alias used by UI/store. */
export type IRobotStatus = boolean;

/** Mirrors `FleetStatePayload = dict[str, TelemetryMessage]`. */
export type FleetState = Record<string, ITelemetryMessage>;

/** Mirrors `FleetStatusPayload = dict[str, bool]` (true = online). */
/** Keyed by robot ID, valued by a boolean indicating if the robot is online. */
export type FleetStatus = Record<string, IRobotStatus>;

// ---------------------------------------------------------------------------
// Per-type inbound messages (mirrors ClientOutbound* / Robot* pydantic models)
// ---------------------------------------------------------------------------

/** Mirrors `ClientFleetStateMessage`. */
export type ClientFleetStateMessage = {
  type: "fleet_state";
  payload: FleetState;
};

/** Mirrors `ClientFleetStatusMessage`. */
export type ClientFleetStatusMessage = {
  type: "fleet_status";
  payload: FleetStatus;
};

/** Mirrors `ClientRobotStateMessage`. */
export type ClientRobotStateMessage = {
  type: "robot_state";
  robot_id: string;
  payload: ITelemetryMessage;
};

/** Mirrors `RobotOnlineMessage`. */
export type RobotOnlineMessage = {
  type: "robot_online";
  robot_id: string;
};

/** Mirrors `RobotOfflineMessage`. */
export type RobotOfflineMessage = {
  type: "robot_offline";
  robot_id: string;
};

/**
 * Planned `robot_command_ack`.
 */
export type RobotCommand = "start" | "stop";
export type RobotCommandAckMessage = {
  type: "robot_command_ack";
  robot_id: string;
  payload: {
    command: RobotCommand;
    acknowledged: boolean;
    error?: string | null;
  };
};

/**
 * Discriminated union of messages the dashboard receives on `/ws/clients`.
 * Mirrors backend `ClientOutboundMessage` (+ `fleet_status`, `command_ack`).
 */
export type ClientInboundMessage =
  | ClientFleetStateMessage
  | ClientFleetStatusMessage
  | ClientRobotStateMessage
  | RobotOnlineMessage
  | RobotOfflineMessage
  | RobotCommandAckMessage;

export type ClientInboundMessageType = ClientInboundMessage["type"];

// ---------------------------------------------------------------------------
// Dashboard store / socket helpers (frontend-only)
// ---------------------------------------------------------------------------

export interface IRobotCommand {
  acknowledged: boolean;
  error: string | null;
  cancelled: boolean; // Only indicates if the UI will respond to the acknowledgement, not if the command was properly sent, received or executed.
}

export interface IRobotCommands {
  [robot_id: string]: {
    [command: string]: IRobotCommand;
  };
}

export type FleetStoreState = {
  status: FleetSocketStatus;
  robot_states: FleetState;
  robot_statuses: FleetStatus;
  robot_commands: IRobotCommands;
};

export type FleetSocketListener = (message: ClientInboundMessage) => void;

// ---------------------------------------------------------------------------
// UI types
// ---------------------------------------------------------------------------

export type SvgPoint = { x: number; y: number };

export interface IRobotPose {
  x: number;
  y: number;
  theta: number;
  thetaDeg: number;
}

export interface IRobotSpeeds {
  linear_velocity: number;
  angular_velocity: number;
}

export type RobotCommandStatus = "pending" | "success" | "error" | "cancelled";
