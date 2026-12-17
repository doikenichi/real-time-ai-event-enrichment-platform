export const LOCAL_INGEST_API: string = process.env.LOCAL_INGEST_API || "";
export function serviceAddress(configured: string | undefined): string {
  if (!configured) {
    return LOCAL_INGEST_API;
  }
  return configured;
}
