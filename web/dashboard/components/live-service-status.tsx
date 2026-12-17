import { serviceAddress } from "@/lib/service-address";
import { ServiceState } from "@/lib/service-state";
import { ServiceStatus } from "./service-status";
import { fetchServiceState } from "@/lib/readiness";

type LiveServiceStatusProps = Readonly<{
  name: string;
  checkState?: (address: string) => Promise<ServiceState>;
}>;

export async function LiveServiceStatus({
  name,
  checkState = fetchServiceState,
}: LiveServiceStatusProps) {
  const address = serviceAddress(process.env.INGEST_API_URL);
  const serviceState = await checkState(address);
  return <ServiceStatus name={name} state={serviceState} />;
}
