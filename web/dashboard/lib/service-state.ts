export type ServiceState = "ready" | "unavailable" | "unknown";

export const STATE_LABELS: Record<ServiceState, string> = {
  ready: "Healthy",
  unavailable: "Unavailable",
  unknown: "Unknown",
};
