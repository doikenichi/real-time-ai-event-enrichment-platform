import {ServiceState} from "@/lib/service-state";

export function stateFromReadyzStatus(status: number): ServiceState {
  if (!status) {
    return "unknown"
  }
  if (status === 200) {
    return "ready"
  }
  if (status >= 500 && status <= 599) {
    return "unavailable"
  }
  return "unknown";
}
