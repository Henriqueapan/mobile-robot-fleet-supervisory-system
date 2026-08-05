import { useEffect, useMemo, useState } from "react";
import { useFleetSocket } from "../hooks/use-fleet-socket";
import { CourtMap } from "./CourtMap";
import { DashboardHeader } from "./DashboardHeader";
import { FleetAside } from "./FleetAside";

export function FleetDashboard() {
  const {
    status,
    robotStates: robot_states,
    robotStatuses: robot_statuses,
    sendRobotCommand,
    cancelRobotCommand,
    getRobotCommandStatus,
    getRobotCommandError,
  } = useFleetSocket();
  const [userSelectedId, setUserSelectedId] = useState<string | null>(null);
  const [commandRobotId, setCommandRobotId] = useState<string | null>(null);

  const selectedRobotId = useMemo(() => {
    if (userSelectedId && robot_states[userSelectedId]) return userSelectedId;
    return Object.keys(robot_states)[0] ?? null;
  }, [robot_states, userSelectedId]);

  useEffect(() => {
    if (commandRobotId && !(commandRobotId in robot_statuses)) {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setCommandRobotId(null);
    }
  }, [commandRobotId, robot_statuses]);

  const robotCount = Object.keys(robot_states).length;

  const openCommand = (robotId: string) => {
    setUserSelectedId(robotId);
    setCommandRobotId(robotId);
  };

  return (
    <div className="flex h-svh flex-col bg-background text-foreground">
      <DashboardHeader status={status} robotCount={robotCount} />
      <div className="flex min-h-0 flex-1 flex-col md:flex-row">
        <CourtMap
          robots={robot_states}
          selectedRobotId={selectedRobotId}
          onSelect={setUserSelectedId}
        />
        <FleetAside
          robot_statuses={robot_statuses}
          robot_states={robot_states}
          selectedRobotId={selectedRobotId}
          commandRobotId={commandRobotId}
          onSelect={setUserSelectedId}
          onOpenCommand={openCommand}
          onCloseCommand={() => setCommandRobotId(null)}
          getRobotCommandStatus={getRobotCommandStatus}
          getRobotCommandError={getRobotCommandError}
          onSendCommand={sendRobotCommand}
          onCancelCommand={cancelRobotCommand}
        />
      </div>
    </div>
  );
}
