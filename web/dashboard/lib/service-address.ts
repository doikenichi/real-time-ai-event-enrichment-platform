export const LOCAL_INGEST_API: string = process.env.LOCAL_INGEST_API || "http://localhost:8000";
export function serviceAddress(configured: string | undefined): string {
  if (!configured || configured.trim() === "") {
    return LOCAL_INGEST_API;
  }
  return configured;
}
