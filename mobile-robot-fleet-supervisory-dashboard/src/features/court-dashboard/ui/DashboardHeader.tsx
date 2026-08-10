import { statusDot, statusLabel } from "@/features/court-dashboard/constants";
import { useFleetStore } from "../store/fleet-store";

export function DashboardHeader() {
  const status = useFleetStore((state) => state.status);
  const robotCount = useFleetStore(
    (state) => Object.keys(state.robot_statuses).length
  );

  return (
    <header className="flex items-center justify-between gap-4 border-b border-border px-4 py-3">
      <div className="flex items-center gap-3">
        <img
          src="/supervisory_robot.svg"
          alt="Supervisory Dashboard Robot Icon"
          width={28}
          height={28}
          className="size-7 rounded-md"
        />
        <span className="text-sm font-semibold tracking-tight text-foreground">
          Supervisory Dashboard
        </span>
      </div>
      <div className="flex items-center gap-3 text-xs text-muted-foreground">
        {/* TODO: last update Ns ago — store has no lastUpdateAt yet */}
        <span className="inline-flex items-center gap-1.5">
          <span
            className={`size-1.5 rounded-full ${statusDot[status]}`}
            aria-hidden
          />
          {statusLabel[status]}
        </span>
        <span aria-hidden>·</span>
        <span>
          {robotCount} robot{robotCount === 1 ? "" : "s"} on court
        </span>
      </div>
    </header>
  );
}
