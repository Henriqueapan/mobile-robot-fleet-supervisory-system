import { useSyncExternalStore } from "react";

import {
  FleetSocketStatus,
  type InboundMessage,
  type FleetSocketStatus as FleetSocketStatusType,
  type FleetStoreState,
  type RobotCommand,
  type RobotCommandStatus,
} from "@/features/court-dashboard/types";
import { COMMAND_UI_EXPIRATION_TIME_MS } from "../constants/commands";

type Listener = () => void;

let state: FleetStoreState = {
  status: FleetSocketStatus.DISCONNECTED,
  robot_states: {},
  robot_statuses: {},
  robot_commands: {},
};

const listeners = new Set<Listener>();

function emit() {
  for (const listener of listeners) listener();
}

function setState(partial: Partial<FleetStoreState>) {
  state = { ...state, ...partial };
  emit();
}

/**
 * Sets a timeout to clear the command status for the given robot_id and command after {@link COMMAND_UI_EXPIRATION_TIME_MS} seconds.
 * It is not desired to keep a resolution status after a certain amount of time to avoid UI clutter.
 * @param robotId - The ID of the robot to clear the command status for.
 * @param command - The command to clear the command status for.
 * @returns The timeout ID.
 */
function setCommandStatusUIExpirationTimeout(
  robotId: string,
  command: RobotCommand
) {
  return globalThis.setTimeout(() => {
    setState({
      robot_commands: {
        ...state.robot_commands,
        [robotId]: {
          ...state.robot_commands[robotId],
          [command]: null,
        },
      },
    });
  }, COMMAND_UI_EXPIRATION_TIME_MS);
}

export const fleetStore = {
  getSnapshot(): FleetStoreState {
    return state;
  },

  subscribe(listener: Listener): () => void {
    listeners.add(listener);
    return () => listeners.delete(listener);
  },

  setStatus(status: FleetSocketStatusType) {
    setState({ status });
  },

  applyMessage(message: InboundMessage) {
    switch (message.type) {
      case "fleet_state":
        setState({ ...state, robot_states: message.payload });
        break;
      case "fleet_status":
        setState({ ...state, robot_statuses: message.payload });
        break;
      case "robot_state": {
        const robotId = message.robot_id;
        if (!robotId) return;
        setState({
          robot_states: {
            ...state.robot_states,
            [robotId]: { ...state.robot_states[robotId], ...message.payload },
          },
        });
        break;
      }
      case "robot_online": {
        const robotId = message.robot_id;
        if (!robotId) return;
        setState({
          ...state,
          robot_statuses: {
            ...state.robot_statuses,
            [robotId]: true,
          },
        });
        break;
      }
      case "robot_offline": {
        const robotId = message.robot_id;
        if (!robotId) return;
        setState({
          ...state,
          robot_statuses: {
            ...state.robot_statuses,
            [robotId]: false,
          },
        });
        break;
      }
      case "robot_command_ack": {
        const robotId = message.robot_id;
        const command = message.payload.command;

        if (!robotId || !command) return;

        const commandState = state.robot_commands[robotId]?.[command];
        if (!commandState) return;

        let newTimeoutId: number | null = null;

        commandState.acknowledged = message.payload.acknowledged;
        commandState.error = message.payload.error ?? null; // Could be undefined if the command was acknowledged successfully.

        if (!commandState.cancelled && commandState.acknowledged) {
          newTimeoutId = setCommandStatusUIExpirationTimeout(robotId, command);
        }

        commandState.timeout_id = newTimeoutId;

        setState({
          robot_commands: {
            ...state.robot_commands,
            [robotId]: {
              ...state.robot_commands[robotId],
              [command]: commandState,
            },
          },
        });
        break;
      }
      default:
        break;
    }
  },

  /**
   * Sets the current command for a robot to the given value.
   * @param robot_id - The ID of the robot to set the command for.
   * @param command - The command to set.
   * @remarks Resets the acknowledged and error fields.
   */
  setCommand(robot_id: string, command: RobotCommand) {
    const newCommandStatus: RobotCommandStatus = {
      acknowledged: false,
      error: null,
      cancelled: false,
      timeout_id: null,
    };

    setState({
      robot_commands: {
        ...state.robot_commands,
        [robot_id]: {
          ...state.robot_commands[robot_id],
          [command]: newCommandStatus,
        },
      },
    });
  },

  /**
   * Cancels a command for a robot.
   * @param robot_id - The ID of the robot to cancel the command for.
   * @param command - The command to cancel.
   * @remarks Sets the cancelled field to true.
   */
  cancelCommand(robot_id: string, command: RobotCommand) {
    const commandState = state.robot_commands[robot_id]?.[command];
    if (!commandState) return;

    const timeout_id = setCommandStatusUIExpirationTimeout(robot_id, command);

    commandState.cancelled = true;
    commandState.timeout_id = timeout_id;

    setState({
      robot_commands: {
        ...state.robot_commands,
        [robot_id]: {
          ...state.robot_commands[robot_id],
          [command]: commandState,
        },
      },
    });
  },

  reset() {
    setState({
      status: FleetSocketStatus.DISCONNECTED,
      robot_states: {},
      robot_statuses: {},
      robot_commands: {},
    });
  },
};

export function useFleetStore(): FleetStoreState;
export function useFleetStore<T>(selector: (state: FleetStoreState) => T): T;
export function useFleetStore<T>(
  selector?: (state: FleetStoreState) => T
): FleetStoreState | T {
  const snapshot = useSyncExternalStore<FleetStoreState | T>(
    fleetStore.subscribe,
    selector ? () => selector(fleetStore.getSnapshot()) : fleetStore.getSnapshot
  );
  return snapshot;
}
