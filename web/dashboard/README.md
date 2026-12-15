# dashboard

## Run

```bash
pnpm dev
```

Then open [http://localhost:3000](http://localhost:3000).

## Test

```bash
lab test b
lab check b
```

## What it shows

The home page lists each monitored service's state in words (e.g. "Healthy",
"Unavailable"). Real readiness data from the ingest-api arrives in Phase 1; the
states are fetched live from `/readyz`.

| State       | Words shown | `/readyz` answer that gives it              |
| ----------- | ----------- | ------------------------------------------- |
| ready       | Healthy     | 200                                         |
| unavailable | Unavailable | no response (timeout or connection refused) |
| unknown     | Unknown     | any other response (404, 503, 301, …)       |
