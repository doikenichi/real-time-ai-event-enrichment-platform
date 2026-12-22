export const LOCAL_INGEST_API: string = "http://localhost:8000";
export function serviceAddress(configured: string | undefined): string {
  if (!configured || configured.trim() === "") {
    return LOCAL_INGEST_API;
  }
  return configured;
}
