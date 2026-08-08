import type { RobotState } from "@/features/court-dashboard/types";
import { worldToSvg } from "../lib/court-geometry";
import { readPoseAndSpeeds } from "../lib/read-pose";

type RobotMarkerProps = {
  robotId: string;
  robot: RobotState;
  selected: boolean;
  onSelect: (robotId: string) => void;
};

export function RobotMarker({
  robotId,
  robot,
  selected,
  onSelect,
}: RobotMarkerProps) {
  const { pose } = readPoseAndSpeeds(robot) ?? {};
  if (!pose) return null;

  const { x, y } = worldToSvg(pose.x, pose.y);
  // SVG y is flipped; negate theta so heading matches world (+x right, CCW).
  const rotationDeg = -pose.thetaDeg;

  return (
    <g
      role="button"
      tabIndex={0}
      transform={`translate(${x} ${y}) rotate(${rotationDeg})`}
      onClick={(e) => {
        e.stopPropagation();
        onSelect(robotId);
      }}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onSelect(robotId);
        }
      }}
      className="cursor-pointer outline-none"
      aria-label={`${robotId}${selected ? ", selected" : ""}`}
    >
      {selected && (
        <circle
          r={0.55}
          fill="none"
          stroke="var(--primary)"
          strokeWidth={0.12}
          opacity={0.9}
        />
      )}
      <circle
        r={selected ? 0.32 : 0.28}
        fill={selected ? "var(--primary)" : "var(--foreground)"}
      />
      {/* Heading arrow along +x in local marker space */}
      <polygon
        points="0.28,-0.14 0.65,0 0.28,0.14"
        fill={selected ? "var(--primary)" : "var(--foreground)"}
      />
      {selected && (
        <text
          x={0}
          y={-0.75}
          textAnchor="middle"
          fontSize={0.45}
          fill="var(--foreground)"
          className="pointer-events-none select-none"
          // Un-rotate label so it stays readable
          transform={`rotate(${-rotationDeg})`}
        >
          {robotId}
        </text>
      )}
    </g>
  );
}
