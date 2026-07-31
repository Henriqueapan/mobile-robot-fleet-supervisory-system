import type { RobotState } from "@/features/types";
import { asNumber } from "@/lib/utils";

export type RobotPose = {
  x: number;
  y: number;
  theta: number;
  thetaDeg: number;
};

/** Defensive read of pose fields from store RobotState. */
export function readPose(robot: RobotState): RobotPose | null {
  const x = asNumber(robot.x);
  const y = asNumber(robot.y);
  if (x === null || y === null) return null;

  const theta = asNumber(robot.theta);
  const thetaDeg = asNumber(robot.theta_deg);

  const resolvedTheta =
    theta ?? (thetaDeg !== null ? (thetaDeg * Math.PI) / 180 : 0);
  const resolvedDeg =
    thetaDeg ?? (theta !== null ? (theta * 180) / Math.PI : 0);

  return {
    x,
    y,
    theta: resolvedTheta,
    thetaDeg: resolvedDeg,
  };
}
