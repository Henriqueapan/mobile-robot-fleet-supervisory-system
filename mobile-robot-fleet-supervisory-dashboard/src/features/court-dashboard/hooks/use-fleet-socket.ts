import { useEffect, useMemo } from "react";
import { FleetWebSocketClient } from "../api/fleet-socket";
import { fleetStore, useFleetStore } from "../store/fleet-store";
import type {
  IRobotCommandStatus,
  RobotCommand,
  RobotCommandOverallStatus,
} from "@/features/types";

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

  const sendRobotCommand = (robot_id: string, command: RobotCommand) => {
    fleetStore.setCommand(robot_id, command);
    void client.sendRobotCommand(robot_id, command);
  };

  const cancelRobotCommand = (robot_id: string, command: RobotCommand) => {
    fleetStore.cancelCommand(robot_id, command);
  };

  /**
   * Parses the status of a robot command.
   * @param commandState - The state of the command.
   * @returns The status of the command.
   */
  const parseRobotCommandStatus = (
    commandState: IRobotCommandStatus
  ): RobotCommandOverallStatus => {
    if (commandState.cancelled) return "cancelled";
    if (commandState.acknowledged) {
      switch (commandState.error) {
        case null:
          return "success";
        default:
          return "error";
      }
    }

    return "pending";
  };

  /**
   * Gets the status of a robot command.
   * @param robot_id - The ID of the robot to get the command status for.
   * @param command - The command to get the status for.
   * @returns The status of the command, or null if the command has never been sent.
   */
  const getRobotCommandStatus = (
    robot_id: string,
    command: RobotCommand
  ): RobotCommandOverallStatus | null => {
    const commandState = fleetStoreState.robot_commands[robot_id]?.[command];
    if (!commandState) return null;

    return parseRobotCommandStatus(commandState);
  };

  /**
   * Gets the error of a robot command.
   * @param robot_id - The ID of the robot to get the command error for.
   * @param command - The command to get the error for.
   * @returns The error of the command, or null if the command has never been sent or if the command was acknowledged successfully.
   */
  const getRobotCommandError = (robot_id: string, command: RobotCommand) => {
    const commandState = fleetStoreState.robot_commands[robot_id]?.[command];
    if (!commandState) return null;

    const status = parseRobotCommandStatus(commandState);
    if (status === "error") return commandState.error;

    return null;
  };

  return {
    status: fleetStoreState.status,
    robotStates: fleetStoreState.robot_states,
    robotStatuses: fleetStoreState.robot_statuses,
    robotCommands: fleetStoreState.robot_commands,
    sendRobotCommand,
    cancelRobotCommand,
    getRobotCommandStatus,
    getRobotCommandError,
  };
}
