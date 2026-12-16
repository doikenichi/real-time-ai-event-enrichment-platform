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
"Unavailable"). The page currently shows a hardcoded `"unknown"` from
`lib/services.ts`; `fetchServiceState` is implemented but not yet wired to the
UI — that happens in Day 007.

| State       | Words shown | `/readyz` answer that gives it                      |
| ----------- | ----------- | --------------------------------------------------- |
| ready       | Healthy     | 200                                                 |
| unavailable | Unavailable | 500–599 (e.g. 503), timeout, or connection refused  |
| unknown     | Unknown     | any other response (404, 301, …)                    |
