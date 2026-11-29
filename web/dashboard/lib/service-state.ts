export type ServiceState  ="ready"|"unavailable"

export const STATE_LABELS: Record<ServiceState, string> = {
    ready: "Healthy",
    unavailable: "Unavailable",
}