import { useSyncExternalStore } from "react";

import {
  FleetSocketStatus,
  type ClientOutboundMessage,
  type FleetSocketStatus as FleetSocketStatusType,
  type FleetStoreState,
  type RobotState,
} from "@/features/types";

type Listener = () => void;

let state: FleetStoreState = {
  status: FleetSocketStatus.DISCONNECTED,
  robots: {},
};

const listeners = new Set<Listener>();

function emit() {
  for (const listener of listeners) listener();
}

function setState(partial: Partial<FleetStoreState>) {
  state = { ...state, ...partial };
  emit();
}

function robotIdFrom(payload: Record<string, unknown>): string | null {
  return typeof payload.robot_id === "string" ? payload.robot_id : null;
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

  applyMessage(message: ClientOutboundMessage) {
    switch (message.type) {
      case "fleet_state":
        setState({ robots: message.payload as Record<string, RobotState> });
        break;
      case "robot_state": {
        const robotId = robotIdFrom(message.payload);
        if (!robotId) return;
        setState({
          robots: {
            ...state.robots,
            [robotId]: { ...state.robots[robotId], ...message.payload },
          },
        });
        break;
      }
      case "robot_offline": {
        const robotId = robotIdFrom(message.payload);
        if (!robotId) return;
        const { [robotId]: _, ...rest } = state.robots;
        setState({ robots: rest });
        break;
      }
      default:
        break;
    }
  },

  reset() {
    setState({
      status: FleetSocketStatus.DISCONNECTED,
      robots: {},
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
