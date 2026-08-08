import { COURT_WIDTH_DOUBLES_M } from "../constants";
import type { SvgPoint } from "@/features/court-dashboard/types";

/**
 * Maps court-frame metres (origin bottom-left, +y up) to SVG coords
 * (origin top-left, +y down) inside a viewBox of court size.
 */
export function worldToSvg(x: number, y: number): SvgPoint {
  return {
    x,
    y: COURT_WIDTH_DOUBLES_M - y,
  };
}
