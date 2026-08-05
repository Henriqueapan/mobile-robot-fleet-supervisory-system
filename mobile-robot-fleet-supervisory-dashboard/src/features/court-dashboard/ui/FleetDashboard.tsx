import { useMemo, useState } from "react";
import { useFleetSocket } from "../hooks/use-fleet-socket";
import { CourtMap } from "./CourtMap";
import { DashboardHeader } from "./DashboardHeader";
import { FleetAside } from "./FleetAside";

export function FleetDashboard() {
  const { status, robot_states, robot_statuses } = useFleetSocket();
  const [userSelectedId, setUserSelectedId] = useState<string | null>(null);

  const selectedRobotId = useMemo(() => {
    if (userSelectedId && robot_states[userSelectedId]) return userSelectedId;
    return Object.keys(robot_states)[0] ?? null;
  }, [robot_states, userSelectedId]);

  const robotCount = Object.keys(robot_states).length;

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
          onSelect={setUserSelectedId}
        />
      </div>
    </div>
  );
}
