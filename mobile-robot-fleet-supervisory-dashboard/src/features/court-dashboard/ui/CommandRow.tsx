import { Loader2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import type {
  RobotCommand,
  RobotCommandOverallStatus,
} from "@/features/court-dashboard/types";
import { cn } from "@/lib/utils";
import { ROBOT_COMMAND_META } from "../constants/commands";

type CommandRowProps = {
  command: RobotCommand;
  status: RobotCommandOverallStatus | null;
  error: string | null;
  online: boolean;
  onSend: (command: RobotCommand) => void;
  onCancel: (command: RobotCommand) => void;
};

function statusLabel(status: RobotCommandOverallStatus | null): string | null {
  switch (status) {
    case "pending":
      return "Waiting for acknowledgement…";
    case "success":
      return "Command received successfully";
    case "error":
      return "Command failed";
    case "cancelled":
      return "Command cancelled";
    default:
      return null;
  }
}

export function CommandRow({
  command,
  status,
  error,
  online,
  onSend,
  onCancel,
}: CommandRowProps) {
  const meta = ROBOT_COMMAND_META[command];
  const pending = status === "pending";
  const label = statusLabel(status);

  return (
    <div className="rounded-md border border-border bg-card px-3 py-2.5">
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="text-sm font-medium text-foreground">{meta.title}</p>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {meta.description}
          </p>
        </div>
        {pending ? (
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => onCancel(command)}
          >
            Cancel
          </Button>
        ) : (
          <Button
            type="button"
            size="sm"
            disabled={!online}
            onClick={() => onSend(command)}
          >
            {status === "error" ? "Retry" : "Send"}
          </Button>
        )}
      </div>

      {label ? (
        <p
          className={cn(
            "mt-2 inline-flex items-center gap-1.5 text-xs",
            status === "success" && "text-emerald-600 dark:text-emerald-400",
            status === "error" && "text-destructive",
            status === "pending" && "text-muted-foreground",
            status === "cancelled" && "text-amber-600 dark:text-amber-400"
          )}
        >
          {pending ? (
            <Loader2 className="size-3 animate-spin" aria-hidden />
          ) : null}
          <span>
            {status === "error" && error ? `${label} · ${error}` : label}
          </span>
        </p>
      ) : null}
    </div>
  );
}
