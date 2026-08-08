import { useEffect, useMemo } from "react";
import { FleetWebSocketClient } from "../api/fleet-socket";
import { fleetStore } from "../store/fleet-store";
import type { RobotCommand } from "@/features/court-dashboard/types";

/**
 * Owns the fleet WebSocket lifecycle and command send/cancel APIs.
 * Does not subscribe to store slices — components that need data should use
 * {@link useFleetStore} with a selector so telemetry does not re-render the tree.
 */
export function useFleetSocket() {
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

  const sendRobotCommand = (robot_id: string, command: RobotCommand) => {
    fleetStore.setCommand(robot_id, command);
    void client.sendRobotCommand(robot_id, command);
  };

  const cancelRobotCommand = (robot_id: string, command: RobotCommand) => {
    fleetStore.cancelCommand(robot_id, command);
  };

  return {
    sendRobotCommand,
    cancelRobotCommand,
  };
}
