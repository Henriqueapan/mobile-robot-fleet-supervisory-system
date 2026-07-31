import type { RobotState } from "@/features/types";
import { readPose } from "../lib/read-pose";
import { cn } from "@/lib/utils";

type RobotCardProps = {
  robotId: string;
  robot: RobotState;
  selected: boolean;
  onSelect: (robotId: string) => void;
};

export function RobotCard({
  robotId,
  robot,
  selected,
  onSelect,
}: RobotCardProps) {
  const pose = readPose(robot);
  const online = pose !== null;

  return (
    <button
      type="button"
      onClick={() => onSelect(robotId)}
      className={cn(
        "w-full rounded-md border px-3 py-2.5 text-left transition-colors",
        selected
          ? "border-primary bg-primary/10"
          : "border-border bg-card hover:bg-muted/50"
      )}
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
        {online ? "Online" : "No pose"}
      </p>
      <p className="mt-0.5 font-mono text-xs text-muted-foreground">
        {pose ? `${pose.x.toFixed(1)}, ${pose.y.toFixed(1)} m` : "—"}
      </p>
    </button>
  );
}
