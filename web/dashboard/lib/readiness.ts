import {ServiceState} from "@/lib/service-state";

export const READINESS_TIMEOUT_MS = 888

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

export type FetchReadyz = (_url: URL, _init: RequestInit) => Promise<Response>;

export async function fetchServiceState(baseURL: string, fetchReadyz: FetchReadyz = fetch): Promise<ServiceState> {
  try {
    const targetURL = new URL("/readyz", baseURL);
    const response = await fetchReadyz(targetURL, {signal: AbortSignal.timeout(READINESS_TIMEOUT_MS)});
    return stateFromReadyzStatus(response.status)
  } catch (_error) {
    return stateFromReadyzStatus(500)
  }
}
