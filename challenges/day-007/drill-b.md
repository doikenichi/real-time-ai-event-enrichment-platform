# Practice drill B: which address does the dashboard ask? (≈12 min at your pace)

A small, real piece of the dashboard: one **pure function** (no network, no React) that decides `ingest-api`'s address. Challenge B's component calls it, so the component never has to think about settings.

**Concepts:** configuration from the environment (**new**), and both sides of a rule with `test.each` (review, Day 005).
**First:** `lab start 007`, and keep `lab watch b` open in a second terminal: it re-runs the tests each time you save.
**Answer sheet:** `lab answer drill-b`, after you've tried.

**Fast path:**
1. `bash challenges/day-007/setup.sh drill-b` → `lab test b service-address` → the file fails to load. `lab save`.
2. Create `web/dashboard/lib/service-address.ts` with `LOCAL_INGEST_API` and `serviceAddress(configured)` → **2 passed**. `lab save`.
3. Add the blank-address test for `""` and `"   "` → see what fails → fix → **4 passed**. `lab save`.

## 1. The idea, and red (4 min)
An **environment variable** is a named text that the operating system gives to a program when it starts:
```bash
GREETING="Hello" node -e 'console.log(process.env.GREETING)'    # Hello
node -e 'console.log(process.env.GREETING)'                     # undefined
```
In Node.js they're in `process.env`. One that isn't set is `undefined`, so its TypeScript type is `string | undefined`: "a text, or nothing". The function you write receives that value and always gives back a usable address.

```bash
bash challenges/day-007/setup.sh drill-b
lab test b service-address
```
Read `web/dashboard/lib/service-address.test.ts`. The function takes the value **as a parameter**, instead of reading `process.env` itself. That's why these tests need no setup.

**Check:** `Cannot find module './service-address'`. Red for the right reason: the file doesn't exist yet.
**Commit:** `lab save "failing tests: ingest-api's address"`

## 2. Green (4 min)
Create `web/dashboard/lib/service-address.ts`. It exports two things:
- `LOCAL_INGEST_API`, a constant: the address from the spec (`openspec/changes/show-real-state-on-home/specs/dashboard-status/spec.md`, first requirement)
- `serviceAddress(configured: string | undefined): string`

An example on a different problem (a shop's currency):
```ts
export const DEFAULT_CURRENCY = "CAD";

export function shopCurrency(configured: string | undefined): string {
  if (configured === undefined) {
    return DEFAULT_CURRENCY;
  }
  return configured; // here TypeScript knows it's a string
}
```

**Check:** `lab test b service-address` → **2 passed**.
**Commit:** `lab save "drill: ingest-api's address comes from configuration"`

## 3. The other side: set, but blank (4 min)
A line like `INGEST_API_URL=` in a settings file sets the variable to an **empty text**, not to `undefined`. It's one of the most common configuration mistakes.

**Your turn:** at the TODO, write the test **"a blank configured address counts as not configured"**, with `test.each` over two values: an empty text, and a text with only spaces. Put `%j` in the name where the value goes: it prints the quotes, so you can see an empty text.

**Before you run it, predict:** does your step 2 code pass for `""`? For `"   "`?

**Check:** if your code only looks for `undefined`, you'll see `2 failed | 2 passed`, with `expected '' to be 'http://localhost:8000'`. Save the red step: `lab save "failing test: a blank address counts as not configured"`. Then fix the function → **4 passed**.
**Commit:** `lab save "drill: a blank address counts as not configured"`

<details><summary>Hint 1: how do I remove the spaces?</summary>Every text has <code>.trim()</code>, which gives back the text without spaces at either end. What is left of a text that had only spaces?</details>
<details><summary>Hint 2: TypeScript says <code>configured</code> is possibly undefined</summary>Deal with <code>undefined</code> first, as in the example; after that, TypeScript knows it's a text. (There's a shorter way to write it. The answer sheet shows it; yours doesn't have to be short.)</details>

**Done when:** `lab test b service-address` → 4 passed, and `lab check b` is clean.
