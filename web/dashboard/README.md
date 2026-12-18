# dashboard

## Run

```bash
pnpm dev
```

Then open [http://localhost:3000](http://localhost:3000).

`INGEST_API_URL` is the base address of ingest-api (e.g.
`http://localhost:8000`). When it is not set, the dashboard falls back to
`http://localhost:8000`, so the service will show as "Unavailable". Set it to
point at a running instance:

```bash
INGEST_API_URL=http://localhost:8000 pnpm dev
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
