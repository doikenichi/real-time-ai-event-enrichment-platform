import { ServiceState } from "@/lib/service-state";

/** How long to wait for `/readyz` to answer, in milliseconds. */
export const READINESS_TIMEOUT_MS = 1000;

/**
 * Translates the HTTP status code of a `/readyz` response into a service state.
 *
 * @param status - The HTTP status code of the response.
 * @returns `"ready"` for 200, `"unavailable"` for any 5xx server error,
 * and `"unknown"` for everything else.
 */
export function stateFromReadyzStatus(status: number): ServiceState {
  // No status code (0), so there is nothing to judge
  if (!status) {
    return "unknown";
  }
  if (status === 200) {
    return "ready";
  }
  // 5xx: the service answered, but says it can't serve requests
  if (status >= 500 && status <= 599) {
    return "unavailable";
  }
  // Any other code (e.g. 302 or 404) doesn't tell us whether the service is healthy
  return "unknown";
}

/**
 * The part of `fetch` that the readiness check needs.
 * Tests can pass a fake function of this shape, so no real network is used.
 */
export type FetchReadyz = (_url: URL, _init: RequestInit) => Promise<Response>;

/**
 * Asks a service whether it is ready by calling its `/readyz` endpoint.
 *
 * This function does not throw: if the request fails, the service is
 * reported as `"unavailable"`.
 *
 * @param baseURL - Base address of the service, e.g. `http://localhost:8000`.
 * Any path in it is replaced by `/readyz`.
 * @param fetchReadyz - Function that makes the request. Defaults to the real `fetch`.
 * @returns The state of the service.
 */
export async function fetchServiceState(
  baseURL: string,
  fetchReadyz: FetchReadyz = fetch,
): Promise<ServiceState> {
  try {
    const targetURL = new URL("/readyz", baseURL);
    const response = await fetchReadyz(targetURL, {
      // Give up if the service takes too long to answer
      signal: AbortSignal.timeout(READINESS_TIMEOUT_MS),
      // Always ask the service again: a cached answer could be out of date
      cache: "no-store",
    });
    return stateFromReadyzStatus(response.status);
  } catch {
    // Network error, timeout or invalid baseURL: we couldn't reach the service
    return "unavailable";
  }
}
