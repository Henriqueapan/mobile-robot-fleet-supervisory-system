import type {
  RobotCommand,
  RobotCommandOverallStatus,
  RobotCommandStatus,
} from "@/features/court-dashboard/types";

/**
 * Parses the status of a robot command.
 * @param commandState - The state of the command.
 * @returns The status of the command.
 */
export function parseRobotCommandStatus(
  commandState: RobotCommandStatus
): RobotCommandOverallStatus {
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
}

/**
 * Gets the status of a robot command from a per-robot command map.
 * @returns The status of the command, or null if the command has never been sent.
 */
export function getRobotCommandStatus(
  commands:
    Partial<Record<RobotCommand, RobotCommandStatus | null>> | undefined,
  command: RobotCommand
): RobotCommandOverallStatus | null {
  const commandState = commands?.[command];
  if (!commandState) return null;
  return parseRobotCommandStatus(commandState);
}

/**
 * Gets the error of a robot command from a per-robot command map.
 * @returns The error, or null if never sent or not in error state.
 */
export function getRobotCommandError(
  commands:
    Partial<Record<RobotCommand, RobotCommandStatus | null>> | undefined,
  command: RobotCommand
): string | null {
  const commandState = commands?.[command];
  if (!commandState) return null;

  const status = parseRobotCommandStatus(commandState);
  if (status === "error") return commandState.error;

  return null;
}
