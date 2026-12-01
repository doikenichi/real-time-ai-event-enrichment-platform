import { ServiceState } from "./service-state";

export type MonitoredService = { name: string; state: ServiceState };

export const MONITORED_SERVICES: MonitoredService[] = [{ name: "ingest-api", state: "unknown" }];
