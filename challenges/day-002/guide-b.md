# Guide for Challenge B: the home page shows service status, step by step

Level 1 (guided). It's the same loop as yesterday: one idea per step, an example on a different problem, your turn, a check and a commit. Stuck for 10 minutes? Ask the AI tutor: *"explain step N of day-002 guide-b, don't give me the code"*.

Time: about 12 minutes at your pace, after drill B (5 min).

**Fast path:**
1. Drill B first (`drill-b.md`): `lib/services.ts`.
2. Fix the "unknown" scenario's wording in the Day 001 change, then archive it.
3. `lab test b page`: red. Then replace `app/page.tsx` with a `Watchful` heading plus `MONITORED_SERVICES.map(...)` → `ServiceStatus` (with a `key`): green.
4. Add the "one status per monitored service" scenario and its test.
5. Write `web/dashboard/README.md`, run `lab check b`, then `lab save`.

---

## Step 1: Specs (3 min)
1. **Carried over:** in `openspec/changes/add-dashboard-service-status/specs/dashboard-status/spec.md`, your "unknown" scenario says *unresponsive*. That's a service that doesn't answer, which is **unavailable**. Rewrite it as "shows the service as unknown **before the first readiness result arrives**", with the **exact** words `STATE_LABELS.unknown` shows (`Unknown` with a capital U, or "Checking…" if you prefer, but then change the label too). Rename the test in `__tests__/service-status.test.tsx` to match. Then:
   ```bash
   openspec validate add-dashboard-service-status --strict && openspec archive add-dashboard-service-status -y
   ```
2. **Today:** in `openspec/changes/show-service-status-on-home/specs/dashboard-status/spec.md`, replace the TODO with the scenario **"the home page shows one status per monitored service"** (no duplicates, none missing).

**Check:** `openspec validate show-service-status-on-home --strict` → valid.

---

## Step 2: See red (1 min)
`lab test b page`. **Expected:** the test fails with a message like `Unable to find an accessible element with the role "heading" and name "Watchful"`: the page is still the template, whose heading says something else. **Commit:** `lab save "failing test: home page shows service status"`

---

## Step 3: Render a list (5 min)

**Idea: a page is a component.** In the Next.js App Router, `app/page.tsx` exports a function component, just like `ServiceStatus`. It runs on the server (a **Server Component**) because it doesn't use state or effects. Vitest can render it like any other component, because it isn't `async`.

**Idea: lists in React.** `array.map(...)` turns each item into JSX. React needs a `key` on each item, a value that's unique and stable (such as an id or a name), so that it can tell the items apart when the list changes.

**Example (a different problem: the café's hours from drill B):**
```tsx
import { HOURS } from "@/lib/hours";

export default function HoursPage() {
  return (
    <main>
      <h1>Opening hours</h1>
      <ul>
        {HOURS.map((hours) => (
          <li key={hours.day}>
            {hours.day}: {hours.opensAt}
          </li>
        ))}
      </ul>
    </main>
  );
}
```

**Your turn:** replace **everything** in `app/page.tsx` with a page that has a `<main>`, an `<h1>` that says `Watchful`, and a list with one `ServiceStatus` per entry in `MONITORED_SERVICES`. Delete the template logos and links. You can keep `page.module.css` and its `styles.page`/`styles.main` class names, or drop the import.

**Check:** `lab test b page` → 1 passed. Run `lab test b` too: all tests pass. **Commit:** `lab save "home page shows ingest-api status"`

<details><summary>Hint 1: imports</summary><code>import { ServiceStatus } from "@/components/service-status";</code> and <code>import { MONITORED_SERVICES } from "@/lib/services";</code></details>
<details><summary>Hint 2: the key</summary>Service names are unique, so <code>key={service.name}</code> works. Put the key on the outermost element that <code>map</code> returns (the <code>&lt;li&gt;</code>).</details>

---

## Step 4: Your scenario's test (2 min)
At the TODO in `__tests__/page.test.tsx`, write the test named after your scenario. `screen.getAllByRole("status")` returns **every** status on the page. Its length should equal `MONITORED_SERVICES.length`. Import `MONITORED_SERVICES` from `../lib/services`.

**Check:** `lab test b page` → 2 passed. It's green straight away, because the code already does it. Check that it can fail: temporarily render the list twice, and see it go red. Then undo that. That's how you test a test.
**Commit:** `lab save "one status per monitored service"`

---

## Step 5: Docs and checks (1 min)
Replace the template `web/dashboard/README.md` with three short sections: **Run** (`pnpm dev`, then open http://localhost:3000), **Test** (`lab test b`, `lab check b`), and **What it shows** (the home page lists each monitored service's state in words; real readiness data arrives in Phase 1).

**Check:** `lab check b` → no type or lint errors. **Commit:** `lab save "dashboard README"`

---

## UX principle (Norman): feedback and the conceptual model
A status that says nothing is worse than no status. "Unknown" is **feedback**: it tells Maya the system is *checking*, not *broken*. The words on the page should map exactly onto her mental model ("is Watchful up?"), and they're in text, never colour alone (WCAG 2.2, 1.4.1).

## Glossary
- **Server Component:** a React component that runs on the server and sends finished HTML. It's the default in the Next.js App Router.
- **`key`:** React's id for each item in a list.
- **`getAllByRole`:** Testing Library's query for *every* element with a role, rather than exactly one.

## Learn more
- [React: rendering lists](https://react.dev/learn/rendering-lists) · [Next.js: pages](https://nextjs.org/docs/app/api-reference/file-conventions/page) · [Next.js: Vitest (sync vs async Server Components)](https://nextjs.org/docs/app/guides/testing/vitest)
- [Testing Library: `*AllBy*` queries](https://testing-library.com/docs/queries/about/#types-of-queries)
