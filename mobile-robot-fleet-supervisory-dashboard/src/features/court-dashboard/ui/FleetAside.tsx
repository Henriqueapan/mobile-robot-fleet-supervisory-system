import type {
  FleetState,
  FleetStatus,
  RobotCommand,
  RobotCommandOverallStatus,
} from "@/features/types";
import { RobotCard } from "./RobotCard";
import { RobotCommandPanel } from "./RobotCommandPanel";

type FleetAsideProps = {
  robot_states: FleetState;
  robot_statuses: FleetStatus;
  selectedRobotId: string | null;
  commandRobotId: string | null;
  onSelect: (robotId: string) => void;
  onOpenCommand: (robotId: string) => void;
  onCloseCommand: () => void;
  getRobotCommandStatus: (
    robotId: string,
    command: RobotCommand
  ) => RobotCommandOverallStatus | null;
  getRobotCommandError: (
    robotId: string,
    command: RobotCommand
  ) => string | null;
  onSendCommand: (robotId: string, command: RobotCommand) => void;
  onCancelCommand: (robotId: string, command: RobotCommand) => void;
};

export function FleetAside({
  robot_states,
  robot_statuses,
  selectedRobotId,
  commandRobotId,
  onSelect,
  onOpenCommand,
  onCloseCommand,
  getRobotCommandStatus,
  getRobotCommandError,
  onSendCommand,
  onCancelCommand,
}: FleetAsideProps) {
  const ids = Object.keys(robot_statuses);

  if (commandRobotId) {
    return (
      <aside className="flex w-full flex-col border-t border-border bg-background md:w-72 md:shrink-0 md:border-t-0 md:border-l">
        <RobotCommandPanel
          robotId={commandRobotId}
          robot_state={robot_states[commandRobotId]}
          robot_status={robot_statuses[commandRobotId]}
          getStatus={(command) =>
            getRobotCommandStatus(commandRobotId, command)
          }
          getError={(command) => getRobotCommandError(commandRobotId, command)}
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
              robot_state={robot_states[id]}
              robot_status={robot_statuses[id]}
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
