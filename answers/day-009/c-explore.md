# Answer sheet: Day 009, C-explore (the live home page, as Maya sees it)

> An exploratory session has no single right answer. This is **one good session**, run by the mentor on 2026-12-18 against commit `7eb4a58` with `challenges/day-009/stack.sh` in every mode (page read with `curl` and by reading the rendered HTML; no screen reader in the sandbox, so the accessibility notes are from the markup). Compare its **shape** with yours: notes with *did → saw → question*, bugs said from Maya's side, a debrief someone else can use. You may have found things it didn't.

## A sample sheet
**Charter:** Explore the Watchful home page with `ingest-api` ready, slow, stalled, not ready and stopped (the Supermodel tour) to discover **whether Maya can tell, at a glance, that everything is running, and since when.**
**Tour:** Supermodel · **Persona:** Maya · **Time box:** 20 min

### Notes
- 19:02 opened the page, api ready → "Watchful", then "Healthy". Question: healthy *what*? Nothing visible says which service.
- 19:03 reloaded 5 times → every time "Unknown" first, then "Healthy". Question: does "Unknown" scare Maya for a moment? Is it "we don't know yet" or "something's wrong"?
- 19:05 api slow (0.6 s) → "Unknown" stays visibly longer, then "Healthy". Fine, but the word is the same as a real problem.
- 19:06 api not-ready → "Unavailable". api stalled → "Unavailable". api stopped → "Unavailable". Question: Maya can't tell "running but not ready" from "off". Does she need to? (Probably not; Dev would.)
- 19:08 page open with "Healthy", then stopped the api, waited 1 minute → still "Healthy". Reload → "Unavailable". The page doesn't say when it last checked.
- 19:10 zoom 200%, narrow window → readable, nothing cut off. Dark mode → readable.
- 19:11 keyboard only (Tab) → nothing to focus. Fine for a read-only page.
- 19:12 read the markup → each status is an `<output>` (a polite status region for screen readers) with the name only in `aria-label`; the `<output>` sits directly inside `<ul>`, without an `<li>`.

### Bugs
| # | Summary | Severity | Issue | Regression scenario |
|---|---|---|---|---|
| 1 | An open page keeps showing "Healthy" after ingest-api stops, with no time of the last check | high | (open one) | the home page says when it last checked each service |
| 2 | The visible page shows "Healthy" without the service's name; the name is only for screen readers | medium | (open one) | the home page shows each service's name next to its state |
| 3 | The waiting placeholder says "Unknown", the same word as a real "don't know" state | medium | (open one) | the home page shows "Checking…" while it waits |
| 4 | `<output>` directly inside `<ul>` (a list without list items): invalid HTML, and screen readers may announce the list wrongly | low | (open one) | an axe-core check on the home page has no violations |

### Questions for the team
- Should "not ready" and "down" look different on the dashboard? To Maya, both mean "not working"; to Dev, they mean different fixes.
- Should the page refresh itself, or is "last checked at 19:08" with a reload enough for now?
- "ingest-api" is a developer's word. What would Maya call it? ("Camera events"?)

### Debrief (PROOF)
- **Past:** 12 minutes on the home page in five ingest-api states, reloading and leaving the page open, plus zoom, dark mode and the keyboard.
- **Results:** 4 bugs, the worst one is a stale "Healthy" (Maya trusts something false); the states are always honest on a fresh load.
- **Obstacles:** no screen reader in this environment, so the accessibility bugs come from the markup, not from listening.
- **Outlook:** not tried: two services at once (there's only one), a slow network on Maya's side. New charter: explore the home page with a screen reader to discover what a blind user hears when a state changes.
- **Feelings:** 3/5. Correct on every fresh load, but it can't be trusted when left open, and it doesn't say what is healthy.
- **Time split:** design and execution 70% · bug investigation 20% · setup 10%

## Why this way
- **Bugs are said from Maya's side** ("keeps showing Healthy after it stops"), not from the code's ("no polling"). A product owner can rank them without reading code.
- **Severity follows harm:** "trusts something false" beats "confused" beats "cosmetic". Bug 1 is high even though nothing crashed: in DOET terms it's a **gulf of evaluation**, the page's state no longer matches the world, and nothing tells her.
- **Questions are kept apart from bugs.** "Should not-ready look different from down?" is a product decision, not a defect; the spec says both are "Unavailable".
- **Every bug names its future scenario**, in the spec's voice. Next week's first Playwright `@regression` scenario can start from one of them.
- **The Outlook has a new charter**, so the next session starts where this one stopped.

## Common mistakes
- Notes that say only what you saw ("Healthy shows"): without *what you did*, nobody can repeat it.
- Judging with the developer's knowledge ("Unknown is the Suspense fallback, so it's fine"): the Supermodel tour asks what Maya understands, not what the code means.
- Reporting "Unavailable when the api is down" as a bug: that's the spec working.
- Running past the time box to chase one bug: write it down, and make it the next charter.
- A debrief that says "looks good": it gives the next person nothing to act on.

## Check yourself
1. Which of your bugs would a unit test have caught, which an e2e test, and which only a person looking?
2. Your charter's question: did the session answer it? If not, what would?
3. Which Norman principle does each of your bugs break (feedback, discoverability, conceptual model, mapping)?
