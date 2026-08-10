import { useMemo, useState } from "react";
import { useFleetSocket } from "../hooks/use-fleet-socket";
import { useFleetStore } from "../store/fleet-store";
import { CourtMap } from "./CourtMap";
import { DashboardHeader } from "./DashboardHeader";
import { FleetAside } from "./FleetAside";

export function FleetDashboard() {
  const { sendRobotCommand, cancelRobotCommand } = useFleetSocket();
  const robot_statuses = useFleetStore((state) => state.robot_statuses);

  const [userSelectedId, setUserSelectedId] = useState<string | null>(null);
  const [commandRobotId, setCommandRobotId] = useState<string | null>(null);

  const selectedRobotId = useMemo(() => {
    if (userSelectedId && userSelectedId in robot_statuses)
      return userSelectedId;
    return Object.keys(robot_statuses)[0] ?? null;
  }, [robot_statuses, userSelectedId]);

  const openCommand = (robotId: string) => {
    setUserSelectedId(robotId);
    if (robotId in robot_statuses) {
      setCommandRobotId(robotId);
    }
  };

  return (
    <div className="flex h-svh flex-col bg-background text-foreground">
      <DashboardHeader />
      <div className="flex min-h-0 flex-1 flex-col md:flex-row">
        <CourtMap
          selectedRobotId={selectedRobotId}
          onSelect={setUserSelectedId}
        />
        <FleetAside
          selectedRobotId={selectedRobotId}
          commandRobotId={commandRobotId}
          onSelect={setUserSelectedId}
          onOpenCommand={openCommand}
          onCloseCommand={() => setCommandRobotId(null)}
          onSendCommand={sendRobotCommand}
          onCancelCommand={cancelRobotCommand}
        />
      </div>
    </div>
  );
}
