# Guide for Challenge B: the home page shows ingest-api's real state

Level 1 (guided). One idea per step, an example on a *different* problem, then your turn and a check. Commit at every red and green step with `lab save "…"`. Open hints one at a time. Stuck for 10 minutes? Ask Claude or Codex: *"explain step N of day-007 guide-b, don't give me the code"*.

Time today: about 18 minutes at your pace, after drill B (12 min). Steps 4 and 5 (14 min) are for Day 008. All paths are written from the repo root.

**Today is steps 1 to 3.** Steps 4 and 5 are Day 008: they put the component on the page. Stopping after step 3 is clean: every test is green.

**Fast path** (read the full steps only when you need them):
1. Read the second requirement in `openspec/changes/show-real-state-on-home/specs/dashboard-status/spec.md`.
2. `bash challenges/day-007/setup.sh b`, write the "can't be reached" test at the TODO → `lab test b live-service-status` → the file fails to load. `lab save`.
3. Create `web/dashboard/components/live-service-status.tsx`: an `async` component that awaits the check, then shows `ServiceStatus` → **2 passed**. `lab check b`, `lab save`. **Done for today.**

**How the pieces fit:**
```text
app/page.tsx ──shows──> LiveServiceStatus (today) ──asks──> fetchServiceState (Day 005) ──> /readyz
                                │                                  ▲
                                │                                  └── the address: serviceAddress (drill B)
                                └──shows──> ServiceStatus (Day 001): "Healthy", "Unavailable", "Unknown"
```

---

## Step 1: Read the spec (1 min)
Open `openspec/changes/show-real-state-on-home/specs/dashboard-status/spec.md`, second requirement: "ready", "still waiting" and "can't be reached". I wrote the third scenario for you, to keep today at 30 minutes. Its name is the name of the test you write next.

---

## Step 2: Red (8 min)
```bash
bash challenges/day-007/setup.sh b
```
Open `web/dashboard/components/live-service-status.test.tsx` and find these four things:
- **`finding("ready")`** makes a fake check that always finds that state. It's Day 005's idea: pass the part that uses the network in, so the test can pass a fake.
- **`vi.stubEnv("INGEST_API_URL", …)`** sets an environment variable for this test only. `afterEach` undoes it.
- **`render(await LiveServiceStatus({ … }))`**: today's component is an `async` function. The test calls it like any other function, waits for the result, then renders that.
- **`checkState.mock.calls`** lists every call to the fake with its arguments: asked once, at the configured address.

**Your turn:** at the TODO, write the test **"the home page shows ingest-api as unavailable when it can't be reached"**. Same shape, with a fake that finds a different state. What should the page say? You don't need `stubEnv`: the first test already proves the address.

**Check:** `lab test b live-service-status` → `Failed to resolve import "./live-service-status"`. Red for the right reason: the component doesn't exist yet.
**Commit:** `lab save "failing tests: the home page shows ingest-api's real state"`

<details><summary>Hint: which words does the page use?</summary>They're in <code>web/dashboard/lib/service-state.ts</code>, in <code>STATE_LABELS</code>. The fake returns the <em>state</em>; the test looks for the <em>words</em>.</details>

---

## Step 3: Green, a component that waits (9 min)

**Idea: a component may be `async`.** In Next.js, components run on the **server** unless you say otherwise. There, a component can be an `async` function: it waits for its data, then returns what to show. No loading flags.

**Example (a different problem: a library page that shows how many copies are free):**
```tsx
import { CopiesLabel } from "@/components/copies-label";
import { countFreeCopies } from "@/lib/library";

type LiveCopiesProps = {
  title: string;
  countCopies?: (title: string) => Promise<number>;      // 1. may be left out
};

export async function LiveCopies({ title, countCopies = countFreeCopies }: LiveCopiesProps) {  // 2.
  const free = await countCopies(title);                  // 3. wait for the answer
  return <CopiesLabel title={title} free={free} />;       // 4. then show it
}
```
1. The `?` says the page doesn't have to pass it.
2. `= countFreeCopies`: when nothing is passed, use the real one. The test passes a fake. Same pattern as Day 005's `fetchReadyz = fetch`.
3. `await`, as in Day 005.
4. A component you already have does the showing. This one only finds out.

**Your turn:** create `web/dashboard/components/live-service-status.tsx`, which exports `LiveServiceStatus`:
- **props:** `name`, and an optional `checkState` that takes an address and promises a `ServiceState`. Its default is the function from Day 005.
- **inside:** get the address by giving `process.env.INGEST_API_URL` to the drill's function, await the check, then show the existing `ServiceStatus`.

**Check:** `lab test b live-service-status` → **2 passed**, `lab test b` → **28 passed**, and `lab check b` is clean.
**Commit:** `lab save "a live status asks ingest-api before it renders"`

<details><summary>Hint 1: <code>expected '' to be 'Healthy'</code></summary>The page shows no words, because the state isn't one of the three: you passed the promise on instead of its result. Is there an <code>await</code> in front of the check?</details>
<details><summary>Hint 2: the first test fails on <code>mock.calls</code></summary>Compare the two lists in the message. Did you call <code>checkState</code> (the prop), or the real function directly? Did it receive the result of the drill's function?</details>
<details><summary>Hint 3: where do the imports come from?</summary><code>@/lib/readiness</code>, <code>@/lib/service-address</code>, <code>@/lib/service-state</code> and <code>@/components/service-status</code>. <code>@/</code> means <code>web/dashboard/</code>.</details>

**That's today done.** Run `lab finish`, then `lab feedback`. Compare with `lab answer b` if you like: it also shows Day 008's page, so stop reading at "The list in `web/dashboard/app/page.tsx`".

---

# Day 008 (not today)

## Step 4: On the page, behind a placeholder (10 min)

**Idea: say what to show meanwhile.** If the page itself waited, Maya would look at nothing for up to a second. `<Suspense>` draws a line around the part that waits, and its `fallback` is what shows until that part is ready. Everything outside the line is sent at once.

**Example (the library page again):**
```tsx
import { Suspense } from "react";

<h1>City library</h1>
<Suspense fallback={<p>Counting copies…</p>}>
  <LiveCopies title="Dune" />
</Suspense>
```
The heading and "Counting copies…" arrive at once; the number replaces the text when it's known.

**Red first.** This check builds the real dashboard, starts the real `ingest-api`, and reads the real page, with no fakes (≈30 s):
```bash
bash challenges/day-007/check-home.sh
```
**Expected now:** `FAIL … expected 'Unknown Healthy', got 'Unknown'`. The words are listed in the order they arrive: the placeholder, then the answer. Today there is no answer.

**Your turn:** in `web/dashboard/app/page.tsx`, for each monitored service, show your `LiveServiceStatus` inside a `<Suspense>`. What the page shows today, a `ServiceStatus` with the state from `lib/services.ts`, becomes the `fallback`. Nothing is thrown away.
Two details: `key` belongs on the outermost element inside `.map(...)`, and `LiveServiceStatus` gets no `checkState`, so it uses the real one.

**Check:**
```bash
bash challenges/day-007/check-home.sh     # ok … Unknown Healthy   and   ok … Unknown Unavailable
lab test b                                # 28 passed
```
**Commit:** `lab save "the home page shows ingest-api's real state"`

<details><summary>Hint 1: "Next.js encountered uncached or runtime data during prerendering"</summary>The part that waits isn't inside <code>&lt;Suspense&gt;</code>. Next.js refuses to build a page that would make visitors wait.</details>
<details><summary>Hint 2: <code>lab test b</code> says it can't find the heading "Watchful"</summary>The same cause: without a <code>&lt;Suspense&gt;</code> around the waiting part, the whole page waits, heading included.</details>
<details><summary>Hint 3: the check says a server "didn't start"</summary>It prints the path of a log file; read its last lines. If a port is busy, stop the other program, or wait a few seconds and run it again.</details>

**Why does the page need a different kind of check?** The Next.js docs say test tools like Vitest don't support `async` components inside a page yet, and recommend end-to-end tests for them. `check-home.sh` is a small one. Playwright does it properly, in a real browser, in a coming C challenge.

---

## Step 5: Check and docs (4 min)
```bash
lab check b     # formats, then types and lint: no errors
```
In `web/dashboard/README.md`, "What it shows":
- the sentence about the hard-coded `"unknown"` and Day 007 is no longer true. Say what happens now, including what shows while waiting.
- add `INGEST_API_URL` to the "Run" section: what it is, and the value used when it isn't set.

In `openspec/specs/dashboard-status/spec.md`, "Purpose", change "polls" to what really happens: the page asks once per visit.

**Commit:** `lab save "dashboard README: the real state, and INGEST_API_URL"`

**Done when:**
```bash
lab test b                                  # 28 passed
lab check b                                 # clean
bash challenges/day-007/check-home.sh       # 2 × ok
openspec validate show-real-state-on-home --strict
```
Then compare with `lab answer b`.

---

## Words from today
- **environment variable:** a named text given to a program when it starts; in Node.js, `process.env.NAME`
- **Server Component:** a React component that runs on the server; it can be `async`
- **Suspense boundary, fallback:** the line around a part that waits, and what shows meanwhile
- **static shell, streaming:** the part of the page sent at once; the rest follows in the same response
- **smoke test:** a short check of the real, assembled system (`check-home.sh`)
- **contract test, contract drift:** a test that the published API description is true; the problem it catches
