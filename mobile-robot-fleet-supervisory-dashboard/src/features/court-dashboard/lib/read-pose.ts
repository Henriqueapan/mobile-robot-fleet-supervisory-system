import type { IRobotPose, IRobotSpeeds, RobotState } from "@/features/court-dashboard/types";
import { asNumber } from "@/lib/utils";

type RobotPoseAndSpeeds = {
  pose: IRobotPose;
  speeds: IRobotSpeeds;
} | null;

/** Defensive read of pose fields from store RobotState. */
export function readPoseAndSpeeds(robot_state: RobotState): RobotPoseAndSpeeds {
  const x = asNumber(robot_state.x);
  const y = asNumber(robot_state.y);
  if (x === null || y === null) return null;

  const theta = asNumber(robot_state.theta);
  const thetaDeg = asNumber(robot_state.theta_deg);

  const resolvedTheta =
    theta ?? (thetaDeg !== null ? (thetaDeg * Math.PI) / 180 : 0);
  const resolvedDeg =
    thetaDeg ?? (theta !== null ? (theta * 180) / Math.PI : 0);

  return {
    pose: {
      x,
      y,
      theta: resolvedTheta,
      thetaDeg: resolvedDeg,
    },
    speeds: {
      linear_velocity: asNumber(robot_state.linear_velocity) ?? 0,
      angular_velocity: asNumber(robot_state.angular_velocity) ?? 0,
    },
  };
}
