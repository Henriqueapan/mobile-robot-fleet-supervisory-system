import type { RobotCommand } from "@/features/court-dashboard/types";

export const ROBOT_COMMANDS = [
  "clean",
  "halt",
  "dock",
] as const satisfies readonly RobotCommand[];

export const ROBOT_COMMAND_META: Record<
  RobotCommand,
  { title: string; description: string }
> = {
  clean: {
    title: "Clean",
    description: "Start the cleaning routine",
  },
  halt: {
    title: "Halt",
    description: "Stop everything and wait for further instructions",
  },
  dock: {
    title: "Dock",
    description: "Go to the docking station and recharge if needed",
  },
};

export const COMMAND_UI_EXPIRATION_TIME_MS = 10000; // 10 seconds
