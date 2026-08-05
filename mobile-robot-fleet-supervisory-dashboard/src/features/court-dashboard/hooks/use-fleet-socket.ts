import { useEffect, useMemo } from "react";
import { FleetWebSocketClient } from "../api/fleet-socket";
import { fleetStore, useFleetStore } from "../store/fleet-store";

export function useFleetSocket() {
  const fleetStoreState = useFleetStore();

  const client = useMemo(
    () =>
      new FleetWebSocketClient(
        import.meta.env.VITE_FLEET_SOCKET_URL,
        3,
        true,
        true
      ),
    []
  );

  useEffect(() => {
    const unsubscribeMessages = client.subscribe((message) => {
      fleetStore.applyMessage(message);
    });

    const unsubscribeStatus = client.subscribeStatus((status) => {
      fleetStore.setStatus(status);
    });

    void client.connect();

    return () => {
      unsubscribeMessages();
      unsubscribeStatus();
      void client.disconnect();
      fleetStore.reset();
    };
  }, [client]);

  return {
    status: fleetStoreState.status,
    robot_states: fleetStoreState.robot_states,
    robot_statuses: fleetStoreState.robot_statuses,
  };
}
