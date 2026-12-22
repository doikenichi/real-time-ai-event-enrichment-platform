# dashboard

## Run

```bash
pnpm dev
```

Then open [http://localhost:3000](http://localhost:3000).

`INGEST_API_URL` is the base address of ingest-api (e.g.
`http://localhost:8000`). When it is not set, the dashboard falls back to
`http://localhost:8000`, where a local ingest-api runs in the dev container
(`bash challenges/day-009/stack.sh api` starts it there). The service shows as
"Unavailable" only when nothing answers at that address, for example when
ingest-api isn't running. To use an instance somewhere else, set it:

```bash
INGEST_API_URL=http://ingest-api:8000 pnpm dev
```

## Test

```bash
lab test b
lab check b
```

## What it shows

The home page lists each monitored service's state in words (e.g. "Healthy",
"Unavailable"). While the page is loading, it shows "Unknown" as a placeholder;
once the server-side fetch to ingest-api's `/readyz` completes, it replaces that
with the real state.

| State       | Words shown | `/readyz` answer that gives it                     |
| ----------- | ----------- | -------------------------------------------------- |
| ready       | Healthy     | 200                                                |
| unavailable | Unavailable | 500–599 (e.g. 503), timeout, or connection refused |
| unknown     | Unknown     | any other response (404, 301, …)                   |
