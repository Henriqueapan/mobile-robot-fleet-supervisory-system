import type { RobotCommand } from "@/features/types";

export const ROBOT_COMMANDS: readonly RobotCommand[] = ["start", "stop"];

export const ROBOT_COMMAND_META: Record<
  RobotCommand,
  { title: string; description: string }
> = {
  start: {
    title: "Start",
    description: "Start the cleaning routine",
  },
  stop: {
    title: "Stop",
    description: "Stop cleaning and return to the charging station",
  },
};

export const COMMAND_UI_EXPIRATION_TIME_MS = 10000; // 10 seconds
