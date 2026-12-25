// Where the e2e run starts things, so the config and the steps agree (one setting per value).

/** The dashboard under test. Port 3100, so it never clashes with `stack.sh web` on 3000. */
export const DASHBOARD_PORT = 3100;
export const DASHBOARD_URL = `http://localhost:${DASHBOARD_PORT}`;

/**
 * An ingest-api address where nothing listens (port 9 is the old "discard" port,
 * never used by a dev tool). The dashboard gets it as INGEST_API_URL, so ingest-api
 * "can't be reached" (spec: dashboard-status).
 */
export const UNREACHABLE_INGEST_API = "http://127.0.0.1:9";
