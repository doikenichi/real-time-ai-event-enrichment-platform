# Guide C-explore — The live home page, as Maya sees it (20 min, time-boxed)

**Fast path** (if you've done a session before):
1. `bash challenges/day-009/setup.sh sheet`, then finish the charter's last line.
2. Terminal 1: `bash challenges/day-009/stack.sh web` · terminal 2: `bash challenges/day-009/stack.sh api`
3. Explore for 12 minutes as Maya; one note per try: *did → saw → question*.
4. Debrief (PROOF) in the sheet; every bug becomes an issue.
5. `bash challenges/day-009/check.sh session` → only `ok`, then `lab save "exploratory session: the live home page"`.

The time box is the rule today, not the finish line: **at 20 minutes you stop**, wherever you are. A session that stops on time with five honest notes is a good session.

---

## Step 1 — Setup and charter (3 min)

**The idea: a charter is a mission, not a script.** It says *what* you explore, *with what*, and *what you want to learn*. It doesn't list steps or expected results. Those come from you, as you go.

**Example (a different problem, a library's book search):**
> Explore the search page **with** misspelled titles and an empty search box **to discover** whether a reader can still find a book when they don't know its exact name.

The last part ("to discover…") is the question that makes the session worth doing.

**Do:**
```bash
lab start 009
bash challenges/day-009/setup.sh sheet
```
Open `docs/testing/exploratory/sessions/day-009.md`. The charter is written except its last line: replace the `TODO` with **one question Maya would ask** when she opens the page. Think about who Maya is (`docs/product/lean-inception.md`, personas): she isn't technical, she checks in the evening, and she wants to trust what she sees. Fill in the date, the commit (`git rev-parse --short HEAD`) and your browser too.

Then start the stack, in two terminals:
```bash
bash challenges/day-009/stack.sh web     # terminal 1: wait for "Ready", then open http://localhost:3000
bash challenges/day-009/stack.sh api     # terminal 2: ingest-api, readiness mode "ready"
```
**Check:** the page at `http://localhost:3000` shows the heading **Watchful** and a status for `ingest-api`.

<details><summary>Hint: port 3000 or 8000 is already in use</summary>Something from an earlier day is still running. In its terminal, press Ctrl+C. If you can't find it: <code>lsof -i :8000</code> shows the process, and <code>kill &lt;PID&gt;</code> stops it.</details>
<details><summary>Hint: the first page load takes several seconds</summary>That's <code>next dev</code> compiling the page the first time. Reload once it's done; later loads are fast. (Worth a note? Maya would never see a dev server, so probably not a bug.)</details>

---

## Step 2 — Explore (12 min)

**The idea: the Supermodel tour.** Whittaker's tourist-district tour that looks only at the **surface**: what's on the screen, the words, what changes and when. You don't read code and you don't check logic; you judge what Maya *sees*. Today you vary one thing underneath: **the state of `ingest-api`**. That's varying the **environment**, the same idea as Day 004's hostile inputs, one layer down.

**How to vary it:** in terminal 2, press Ctrl+C to stop `ingest-api`, then start it again in another mode:

| Command (terminal 2) | What it makes ingest-api do |
|---|---|
| `bash challenges/day-009/stack.sh api` | ready at once |
| `bash challenges/day-009/stack.sh api slow` | ready, but its check takes 0.6 s |
| `bash challenges/day-009/stack.sh api stalled` | its check takes 5 s, longer than ingest-api waits |
| `bash challenges/day-009/stack.sh api not-ready` | running, but says "not ready" |
| Ctrl+C, and leave it stopped | down |

**Starting ideas** (no expected results: deciding what's right is your job):
- Open the page in each state. What does Maya see first, and then? Would she know which state she's in?
- Change the state while the page is **already open**. Look again without reloading, then reload.
- Read every word on the page as if you'd never seen it. Does each word mean the same to Maya as to you?
- Try the browser's tools Maya might use: zoom to 200%, a narrow window, dark mode, or the keyboard only (Tab).
- Optional: a screen reader (Orca on Linux, VoiceOver on Mac with Cmd+F5, Narrator on Windows with Ctrl+Win+Enter). What does it say when the status changes?

**Write as you go**, one line per try, in **Notes**: the time, what you did, an arrow, what you saw, and a question if one came up. The format example is in the sheet's comment. If something would mislead Maya or make her work harder, it goes in **Bugs** too, even if nothing crashed.

**Check:** at least 5 notes with an arrow (`→`).

<details><summary>Hint: I've run out of ideas after 5 minutes</summary>Pick one state and stay in it: reload ten times, then open the page in two tabs, then wait a minute and look again. Whittaker's point: variation finds bugs, repetition of the same path doesn't.</details>
<details><summary>Hint: is it a bug or a question?</summary>If you can say what Maya would wrongly believe or do, it's a bug. If you're not sure what the right behaviour is, it's a question for the team: write it under "Questions for the team". The spec (<code>openspec/specs/dashboard-status/spec.md</code>) is one source of truth; Maya's needs are another, and they can disagree.</details>

---

## Step 3 — Debrief (5 min)

**The idea: PROOF.** A short report of the session, so someone who wasn't there knows what happened: **P**ast (what you did), **R**esults (what you found), **O**bstacles (what got in the way), **O**utlook (what's left, and one new charter), **F**eelings (how confident you are now, and why). Day 004's debrief said "looks good" and "5 because claude is perfect"; today, give each line a real sentence.

**Example (the library search again):**
> **Outlook:** searches with accents (é, ñ) weren't tried. New charter: explore the search with non-English titles to discover whether readers of other languages can find books.

**Do:** fill in the PROOF lines and the time split. Then stop both terminals (Ctrl+C).

**For each bug:**
1. Open a GitHub issue (title = the bug's summary, body = what you did and what Maya saw). Put its number in the Bugs table.
2. In the "Regression scenario" column, name the scenario that would catch it, in the spec's style (*"the home page shows …"*). You don't write the test today: the first Playwright scenarios come next week, and these are their first candidates.

**Check:**
```bash
bash challenges/day-009/check.sh session    # only "ok"
lab save "exploratory session: the live home page"
```

The review reads the sheet itself: charter quality, how much you varied, and whether the debrief would help someone else. The checker only checks its shape.
