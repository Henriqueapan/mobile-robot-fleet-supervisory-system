/** ITF doubles court dimensions (Rules of Tennis). All values in metres. */
export const COURT_LENGTH_M = 23.77;
export const COURT_WIDTH_DOUBLES_M = 10.97;
export const COURT_WIDTH_SINGLES_M = 8.23;
/** (doubles - singles) / 2 */
export const COURT_ALLEY_M = 1.37;
export const COURT_NET_X_M = COURT_LENGTH_M / 2; // 11.885
export const COURT_SERVICE_OFFSET_M = 6.4;

export type SvgPoint = { x: number; y: number };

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

export const COURT_VIEWBOX = `0 0 ${COURT_LENGTH_M} ${COURT_WIDTH_DOUBLES_M}`;

/** Singles sideline y (world, from doubles bottom). */
export const SINGLES_SIDELINE_Y0 = COURT_ALLEY_M;
export const SINGLES_SIDELINE_Y1 = COURT_WIDTH_DOUBLES_M - COURT_ALLEY_M;

export const SERVICE_LINE_NEAR_X = COURT_NET_X_M - COURT_SERVICE_OFFSET_M;
export const SERVICE_LINE_FAR_X = COURT_NET_X_M + COURT_SERVICE_OFFSET_M;
export const CENTRE_SERVICE_Y = COURT_WIDTH_DOUBLES_M / 2;
