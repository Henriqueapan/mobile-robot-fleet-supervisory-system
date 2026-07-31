import { useMemo, useState } from "react";
import { useFleetSocket } from "../hooks/use-fleet-socket";
import { CourtMap } from "./CourtMap";
import { DashboardHeader } from "./DashboardHeader";
import { FleetAside } from "./FleetAside";

export function FleetDashboard() {
  const { status, robots } = useFleetSocket();
  const [userSelectedId, setUserSelectedId] = useState<string | null>(null);

  const selectedRobotId = useMemo(() => {
    if (userSelectedId && robots[userSelectedId]) return userSelectedId;
    return Object.keys(robots)[0] ?? null;
  }, [robots, userSelectedId]);

  const robotCount = Object.keys(robots).length;

  return (
    <div className="flex h-svh flex-col bg-background text-foreground">
      <DashboardHeader status={status} robotCount={robotCount} />
      <div className="flex min-h-0 flex-1 flex-col md:flex-row">
        <CourtMap
          robots={robots}
          selectedRobotId={selectedRobotId}
          onSelect={setUserSelectedId}
        />
        <FleetAside
          robots={robots}
          selectedRobotId={selectedRobotId}
          onSelect={setUserSelectedId}
        />
      </div>
    </div>
  );
}
