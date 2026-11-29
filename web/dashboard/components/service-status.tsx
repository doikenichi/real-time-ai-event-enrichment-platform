import { ServiceState, STATE_LABELS } from "@/lib/service-state";

type ServiceStatusProps = { name: string; state: ServiceState };

export function ServiceStatus({ name, state }: ServiceStatusProps) {
  return <output aria-label={name}>{STATE_LABELS[state]}</output>;
}
