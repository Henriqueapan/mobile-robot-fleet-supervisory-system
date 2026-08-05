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
      default:
        break;
    }
  },

  reset() {
    setState({
      status: FleetSocketStatus.DISCONNECTED,
      robot_states: {},
      robot_statuses: {},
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
