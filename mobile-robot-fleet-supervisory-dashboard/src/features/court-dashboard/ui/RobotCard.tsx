import { Joystick } from "lucide-react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { readPoseAndSpeeds } from "../lib/read-pose";
import { useFleetStore } from "../store/fleet-store";

type RobotCardProps = {
  robotId: string;
  selected: boolean;
  onSelect: (robotId: string) => void;
  onOpenCommand: (robotId: string) => void;
};

export function RobotCard({
  robotId,
  selected,
  onSelect,
  onOpenCommand,
}: RobotCardProps) {
  const robot_state = useFleetStore((state) => state.robot_states[robotId]);
  const robot_status = useFleetStore((state) => state.robot_statuses[robotId]);

  const poseAndSpeeds = robot_state ? readPoseAndSpeeds(robot_state) : null;

  const pose = poseAndSpeeds?.pose;
  const speeds = poseAndSpeeds?.speeds;

  const online = Boolean(robot_status);

  return (
    <div
      className={cn(
        "flex w-full items-stretch rounded-md border transition-colors",
        selected
          ? "border-primary bg-primary/10"
          : "border-border bg-card hover:bg-muted/50"
      )}
    >
      <button
        type="button"
        onClick={() => onSelect(robotId)}
        className="min-w-0 flex-1 px-3 py-2.5 text-left"
      >
        <div className="flex items-center gap-2">
          <span
            className={cn(
              "size-1.5 shrink-0 rounded-full",
              online ? "bg-emerald-500" : "bg-muted-foreground"
            )}
            aria-hidden
          />
          <span className="truncate text-sm font-medium text-foreground">
            {robotId}
          </span>
        </div>
        <p className="mt-1 text-xs text-muted-foreground">
          {online ? "Online" : "Offline"}
        </p>
        <p className="mt-0.5 font-mono text-xs text-muted-foreground">
          {pose ? `${pose.x.toFixed(1)}, ${pose.y.toFixed(1)} m` : "—"}
        </p>
        <p className="mt-0.5 font-mono text-xs text-muted-foreground">
          {speeds
            ? `${speeds.linear_velocity.toFixed(1)} m/s, ${speeds.angular_velocity.toFixed(1)} rad/s`
            : "—"}
        </p>
      </button>

      <div className="flex items-center border-l border-border/60 px-1.5">
        <Button
          type="button"
          variant="ghost"
          size="icon-lg"
          aria-label={`Open commands for ${robotId}`}
          onClick={() => onOpenCommand(robotId)}
        >
          <Joystick />
        </Button>
      </div>
    </div>
  );
}
