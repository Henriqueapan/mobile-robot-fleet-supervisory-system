import { useSyncExternalStore } from "react";

import {
  FleetSocketStatus,
  type ClientInboundMessage,
  type FleetSocketStatus as FleetSocketStatusType,
  type FleetStoreState,
} from "@/features/types";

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

  applyMessage(message: ClientInboundMessage) {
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

        setState({
          robot_commands: {
            ...state.robot_commands,
            [robotId]: {
              ...state.robot_commands[robotId],
              [command]: {
                ...commandState,
                acknowledged: message.payload.acknowledged,
                error: message.payload.error ?? null, // Could be undefined if the command was acknowledged successfully.
              },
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
   * @todo Add a type hint for the command.
   */
  setCommand(robot_id: string, command: string) {
    setState({
      robot_commands: {
        ...state.robot_commands,
        [robot_id]: {
          ...state.robot_commands[robot_id],
          [command]: {
            acknowledged: false,
            error: null,
            cancelled: false,
          },
        },
      },
    });
  },

  /**
   * Cancels a command for a robot.
   * @param robot_id - The ID of the robot to cancel the command for.
   * @param command - The command to cancel.
   * @remarks Sets the cancelled field to true.
   * @todo Add a type hint for the command.
   */
  cancelCommand(robot_id: string, command: string) {
    setState({
      robot_commands: {
        ...state.robot_commands,
        [robot_id]: {
          ...state.robot_commands[robot_id],
          [command]: {
            ...state.robot_commands[robot_id]?.[command],
            cancelled: true,
          },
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
  const snapshot = useSyncExternalStore(
    fleetStore.subscribe,
    fleetStore.getSnapshot
  );
  return selector ? selector(snapshot) : snapshot;
}
