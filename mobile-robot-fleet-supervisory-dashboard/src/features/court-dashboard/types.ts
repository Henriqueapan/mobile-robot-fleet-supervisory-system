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
export type RobotState = ITelemetryMessage;

/** Alias used by UI/store. */
export type RobotStatus = boolean;

/** Mirrors `FleetStatePayload = dict[str, TelemetryMessage]`. */
export type FleetState = Record<string, ITelemetryMessage>;

/** Mirrors `FleetStatusPayload = dict[str, bool]` (true = online). */
/** Keyed by robot ID, valued by a boolean indicating if the robot is online. */
export type FleetStatus = Record<string, RobotStatus>;

// ---------------------------------------------------------------------------
// Per-type inbound messages (mirrors ClientOutbound* / Robot* pydantic models)
// ---------------------------------------------------------------------------

/** Mirrors `ClientFleetStateMessage`. */
export type FleetStateMessage = {
  type: "fleet_state";
  payload: FleetState;
};

/** Mirrors `ClientFleetStatusMessage`. */
export type FleetStatusMessage = {
  type: "fleet_status";
  payload: FleetStatus;
};

/** Mirrors `ClientRobotStateMessage`. */
export type RobotStateMessage = {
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
export type RobotCommand = "clean" | "halt" | "dock";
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
export type InboundMessage =
  | FleetStateMessage
  | FleetStatusMessage
  | RobotStateMessage
  | RobotOnlineMessage
  | RobotOfflineMessage
  | RobotCommandAckMessage;

export type InboundMessageType = InboundMessage["type"];

// ---------------------------------------------------------------------------
// Dashboard store / socket helpers (frontend-only)
// ---------------------------------------------------------------------------

// Possible states: acknowledged; cancelled (doesn't matter if acknowledged or not, error or not)
export type RobotCommandStatus =
  | {
      acknowledged: boolean | null;
      error: string | null;
      cancelled: true; // Only indicates if the UI will respond to the acknowledgement, not if the command was properly sent, received or executed.
      timeout_id: number; // Timeout ID for the command status, used to clear the command status after it's UI expiration period.
    }
  | {
      acknowledged: true;
      error: string | null;
      cancelled: false; // Only indicates if the UI will respond to the acknowledgement, not if the command was properly sent, received or executed.
      timeout_id: number; // Timeout ID for the command status, used to clear the command status after it's UI expiration period.
    }
  | {
      acknowledged: false;
      error: string;
      cancelled: false; // Only indicates if the UI will respond to the acknowledgement, not if the command was properly sent, received or executed.
      timeout_id: number; // Timeout ID for the command status, used to clear the command status after it's UI expiration period.
    }
  | {
      acknowledged: null; // The command has not been received by the robot yet.
      error: null;
      cancelled: false; // Only indicates if the UI will respond to the acknowledgement, not if the command was properly sent, received or executed.
      timeout_id: null; // Timeout ID for the command status, used to clear the command status after it's UI expiration period.
    }
  | {
      acknowledged: null; // The command has not been received by the robot yet.
      error: null;
      cancelled: true; // Only indicates if the UI will respond to the acknowledgement, not if the command was properly sent, received or executed.
      timeout_id: number; // Timeout ID for the command status, used to clear the command status after it's UI expiration period.
    };

export interface IRobotCommands {
  [robot_id: string]: Record<RobotCommand, RobotCommandStatus>;
}

export type FleetStoreState = {
  status: FleetSocketStatus;
  robot_states: FleetState;
  robot_statuses: FleetStatus;
  robot_commands: IRobotCommands;
};

export type FleetSocketListener = (message: InboundMessage) => void;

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

export type RobotCommandOverallStatus =
  "pending" | "success" | "error" | "cancelled";
