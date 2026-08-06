import type { RobotCommand } from "@/features/types";
import { useFleetStore } from "../store/fleet-store";
import { RobotCard } from "./RobotCard";
import { RobotCommandPanel } from "./RobotCommandPanel";

type FleetAsideProps = {
  selectedRobotId: string | null;
  commandRobotId: string | null;
  onSelect: (robotId: string) => void;
  onOpenCommand: (robotId: string) => void;
  onCloseCommand: () => void;
  onSendCommand: (robotId: string, command: RobotCommand) => void;
  onCancelCommand: (robotId: string, command: RobotCommand) => void;
};

export function FleetAside({
  selectedRobotId,
  commandRobotId,
  onSelect,
  onOpenCommand,
  onCloseCommand,
  onSendCommand,
  onCancelCommand,
}: FleetAsideProps) {
  const robot_statuses = useFleetStore((state) => state.robot_statuses);
  const ids = Object.keys(robot_statuses);

  if (commandRobotId) {
    return (
      <aside className="flex w-full flex-col border-t border-border bg-background md:w-72 md:shrink-0 md:border-t-0 md:border-l">
        <RobotCommandPanel
          robotId={commandRobotId}
          onSend={(command) => onSendCommand(commandRobotId, command)}
          onCancel={(command) => onCancelCommand(commandRobotId, command)}
          onBack={onCloseCommand}
        />
      </aside>
    );
  }

  return (
    <aside className="flex w-full flex-col border-t border-border bg-background md:w-72 md:shrink-0 md:border-t-0 md:border-l">
      <div className="border-b border-border px-4 py-3">
        <h2 className="text-sm font-semibold tracking-tight text-foreground">
          Fleet ({ids.length})
        </h2>
      </div>
      <div className="flex flex-1 flex-col gap-2 overflow-y-auto p-3">
        {ids.length === 0 ? (
          <p className="px-1 text-xs text-muted-foreground">
            Waiting for robots…
          </p>
        ) : (
          ids.map((id) => (
            <RobotCard
              key={id}
              robotId={id}
              selected={selectedRobotId === id}
              onSelect={onSelect}
              onOpenCommand={onOpenCommand}
            />
          ))
        )}
      </div>
    </aside>
  );
}
