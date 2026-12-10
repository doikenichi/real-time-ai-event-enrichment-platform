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

The home page lists each monitored service's state in words (e.g. "healthy",
"degraded"). Real readiness data from the ingest-api arrives in Phase 1; for now
the states are static placeholders.

| State       | Words shown | `/readyz` answer that gives it |
| ----------- | ----------- | ------------------------------ |
| ready       | Healthy     | 200                            |
| unavailable | Unavailable | 503                            |
| unknown     | Unknown     | no response                    |
