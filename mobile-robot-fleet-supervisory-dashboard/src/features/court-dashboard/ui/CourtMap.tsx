import { useMemo, useState } from "react";
import { Button } from "@/components/ui/button";
import {
  MAX_ZOOM,
  MIN_ZOOM,
  ZOOM_STEP,
  COURT_LENGTH_M,
  COURT_NET_X_M,
  COURT_WIDTH_DOUBLES_M,
  COURT_VIEWBOX,
  CENTRE_SERVICE_Y,
  SERVICE_LINE_FAR_X,
  SERVICE_LINE_NEAR_X,
  SINGLES_SIDELINE_Y0,
  SINGLES_SIDELINE_Y1,
} from "@/features/court-dashboard/constants";
import { worldToSvg } from "../lib/court-geometry";
import { useFleetStore } from "../store/fleet-store";
import { RobotMarker } from "./RobotMarker";

type CourtMapProps = {
  selectedRobotId: string | null;
  onSelect: (robotId: string) => void;
};

function line(x1: number, y1: number, x2: number, y2: number, key: string) {
  const a = worldToSvg(x1, y1);
  const b = worldToSvg(x2, y2);
  return (
    <line
      key={key}
      x1={a.x}
      y1={a.y}
      x2={b.x}
      y2={b.y}
      stroke="white"
      strokeWidth={0.06}
      strokeLinecap="square"
    />
  );
}

export function CourtMap({ selectedRobotId, onSelect }: CourtMapProps) {
  const robots = useFleetStore((state) => state.robot_states);
  const [zoom, setZoom] = useState(1);

  const viewBox = useMemo(() => {
    const w = COURT_LENGTH_M / zoom;
    const h = COURT_WIDTH_DOUBLES_M / zoom;
    const x = (COURT_LENGTH_M - w) / 2;
    const y = (COURT_WIDTH_DOUBLES_M - h) / 2;
    return `${x} ${y} ${w} ${h}`;
  }, [zoom]);

  const fitCourt = () => setZoom(1);
  // TODO: Fit-to-selected-robot (pan/zoom around selectedRobotId) — stub for next iteration

  return (
    <div className="relative flex min-h-0 min-w-0 flex-1 flex-col bg-muted/30 p-3 md:p-4">
      <div className="relative min-h-0 flex-1 overflow-hidden rounded-lg border border-border bg-[color-mix(in_oklch,oklch(0.55_0.12_145)_88%,black)] shadow-inner">
        <svg
          viewBox={zoom === 1 ? COURT_VIEWBOX : viewBox}
          className="h-full w-full"
          role="img"
          aria-label="Tennis court map"
          preserveAspectRatio="xMidYMid meet"
        >
          <rect
            x={0}
            y={0}
            width={COURT_LENGTH_M}
            height={COURT_WIDTH_DOUBLES_M}
            fill="oklch(0.55 0.12 145)"
          />

          {line(0, 0, COURT_LENGTH_M, 0, "bl")}
          {line(
            0,
            COURT_WIDTH_DOUBLES_M,
            COURT_LENGTH_M,
            COURT_WIDTH_DOUBLES_M,
            "tl"
          )}
          {line(0, 0, 0, COURT_WIDTH_DOUBLES_M, "left")}
          {line(
            COURT_LENGTH_M,
            0,
            COURT_LENGTH_M,
            COURT_WIDTH_DOUBLES_M,
            "right"
          )}

          {line(
            0,
            SINGLES_SIDELINE_Y0,
            COURT_LENGTH_M,
            SINGLES_SIDELINE_Y0,
            "ss0"
          )}
          {line(
            0,
            SINGLES_SIDELINE_Y1,
            COURT_LENGTH_M,
            SINGLES_SIDELINE_Y1,
            "ss1"
          )}

          {line(COURT_NET_X_M, 0, COURT_NET_X_M, COURT_WIDTH_DOUBLES_M, "net")}

          {line(
            SERVICE_LINE_NEAR_X,
            SINGLES_SIDELINE_Y0,
            SERVICE_LINE_NEAR_X,
            SINGLES_SIDELINE_Y1,
            "svc-near"
          )}
          {line(
            SERVICE_LINE_FAR_X,
            SINGLES_SIDELINE_Y0,
            SERVICE_LINE_FAR_X,
            SINGLES_SIDELINE_Y1,
            "svc-far"
          )}

          {line(
            SERVICE_LINE_NEAR_X,
            CENTRE_SERVICE_Y,
            SERVICE_LINE_FAR_X,
            CENTRE_SERVICE_Y,
            "centre-svc"
          )}

          {line(0, CENTRE_SERVICE_Y, 0.1, CENTRE_SERVICE_Y, "cm-left")}
          {line(
            COURT_LENGTH_M,
            CENTRE_SERVICE_Y,
            COURT_LENGTH_M - 0.1,
            CENTRE_SERVICE_Y,
            "cm-right"
          )}

          {/* TODO: Trail / path history for robots — out of v0 */}

          {Object.entries(robots).map(([id, robot]) => (
            <RobotMarker
              key={id}
              robotId={id}
              robot={robot}
              selected={selectedRobotId === id}
              onSelect={onSelect}
            />
          ))}
        </svg>
      </div>

      <div className="mt-2 flex items-center gap-1.5">
        <Button type="button" variant="outline" size="sm" onClick={fitCourt}>
          Fit court
        </Button>
        <Button
          type="button"
          variant="outline"
          size="icon-sm"
          aria-label="Zoom in"
          disabled={zoom >= MAX_ZOOM}
          onClick={() => setZoom((z) => Math.min(MAX_ZOOM, z + ZOOM_STEP))}
        >
          +
        </Button>
        <Button
          type="button"
          variant="outline"
          size="icon-sm"
          aria-label="Zoom out"
          disabled={zoom <= MIN_ZOOM}
          onClick={() => setZoom((z) => Math.max(MIN_ZOOM, z - ZOOM_STEP))}
        >
          −
        </Button>
      </div>
    </div>
  );
}
