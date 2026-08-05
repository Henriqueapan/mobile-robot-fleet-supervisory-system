import { ChevronLeft } from "lucide-react";

import { Button } from "@/components/ui/button";
import type {
  RobotState,
  RobotStatus,
  RobotCommand,
  RobotCommandOverallStatus,
} from "@/features/types";
import { cn } from "@/lib/utils";
import { ROBOT_COMMANDS } from "../constants/commands";
import { readPoseAndSpeeds } from "../lib/read-pose";
import { CommandRow } from "./CommandRow";

type RobotCommandPanelProps = {
  robotId: string;
  robot_state: RobotState | undefined;
  robot_status: RobotStatus | undefined;
  getStatus: (command: RobotCommand) => RobotCommandOverallStatus | null;
  getError: (command: RobotCommand) => string | null;
  onSend: (command: RobotCommand) => void;
  onCancel: (command: RobotCommand) => void;
  onBack: () => void;
};

export function RobotCommandPanel({
  robotId,
  robot_state,
  robot_status,
  getStatus,
  getError,
  onSend,
  onCancel,
  onBack,
}: RobotCommandPanelProps) {
  const online = Boolean(robot_status);
  const pose = robot_state ? readPoseAndSpeeds(robot_state)?.pose : null;

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="border-b border-border px-3 py-3">
        <div className="flex items-center gap-1">
          <Button
            type="button"
            variant="ghost"
            size="icon-sm"
            aria-label="Back to fleet"
            onClick={onBack}
          >
            <ChevronLeft />
          </Button>
          <h2 className="truncate text-sm font-semibold tracking-tight text-foreground">
            Command · {robotId}
          </h2>
        </div>
        <div className="mt-2 flex items-center gap-2 px-1 text-xs text-muted-foreground">
          <span
            className={cn(
              "size-1.5 shrink-0 rounded-full",
              online ? "bg-emerald-500" : "bg-muted-foreground"
            )}
            aria-hidden
          />
          <span>{online ? "Online" : "Offline"}</span>
          <span aria-hidden>·</span>
          <span className="font-mono">
            {pose ? `${pose.x.toFixed(1)}, ${pose.y.toFixed(1)} m` : "—"}
          </span>
        </div>
      </div>

      <div className="flex flex-1 flex-col gap-2 overflow-y-auto p-3">
        {!online ? (
          <p className="px-1 text-xs text-muted-foreground">
            Robot is offline. Commands cannot be sent until it reconnects.
          </p>
        ) : null}
        {ROBOT_COMMANDS.map((command) => (
          <CommandRow
            key={command}
            command={command}
            status={getStatus(command)}
            error={getError(command)}
            online={online}
            onSend={onSend}
            onCancel={onCancel}
          />
        ))}
      </div>
    </div>
  );
}
