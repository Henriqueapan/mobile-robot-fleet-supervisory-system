import type { FleetSocketStatus } from "../../types";

export const statusLabel: Record<FleetSocketStatus, string> = {
  connecting: "Connecting",
  connected: "Live",
  disconnected: "Offline",
  error: "Error",
};

export const statusDot: Record<FleetSocketStatus, string> = {
  connecting: "bg-amber-500",
  connected: "bg-emerald-500",
  disconnected: "bg-muted-foreground",
  error: "bg-destructive",
};
