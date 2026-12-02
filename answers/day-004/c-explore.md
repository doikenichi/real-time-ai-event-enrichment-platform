# Answer sheet: Day 004, exploratory session (POST /events, Antisocial tour)

> An exploratory session has no single right answer: this sheet lists what a strong session on this charter **could** find, so you can compare after your debrief. Read it only after you've filled in your own sheet. Not run end to end (FastAPI isn't installable in the mentor's sandbox); the findings below come from reading the code and FastAPI's documented behaviour, and are worth confirming in your REPL.

## Likely findings
1. **The `202` body is wrong in two ways** (`send(VALID)`): the key is `"event_id "` with a **trailing space**, and the value is the hard-coded `"123"`, not the detection's `event_id`. A camera that matches answers to requests by id can't. Severity: medium. Regression scenario: *"an accepted detection answers with its own event_id"*.
2. **Not JSON at all** (`send_raw('{"event_id": ')`): FastAPI reports a `json_invalid` error whose `loc` is `("body", <character position>)`, so your handler builds a pointer such as `#/14`: a number, not a field. Dev can't tell what it means. A better answer: `400` (or `422`) with a pointer to the whole document (`#`) and the reason `json_invalid`. Severity: low.
3. **An empty object** (`send({})`): five `missing` errors, one per field, in one response. Good: worth a note as "worked well".
4. **Wrong shape** (`send([])`, `send(None)`): the error's `loc` is just `("body",)`, so the pointer is `#/`. Acceptable, but compare it with finding 2: the same "whole body" problem gets two different pointers.
5. **The same detection twice**: both get `202`. Not a bug today (idempotency arrives with Kafka in Phase 1), but a good **new charter** for that phase.
6. **No log line** for refusals other than unknown fields (a bad confidence): by design today. A question for the debrief, and the challenge's stretch.
7. **Leaks:** none expected in the answers (Day 003's handler) or the `LOG` lines (today's challenge). Saying "I looked for leaks in X, Y and Z and found none" **is** a result.

## What a strong session sheet shows
- Notes with **one variation per line**, and the time: you can see the tour's direction.
- At least one **question** that isn't a bug (finding 5 or 6).
- Bugs with a **severity** and a one-line regression scenario title, in the domain's words.
- **PROOF** with an honest time split (setup usually eats more than you expect the first time).
- **Outlook** with one or two new charters (for example *"Explore duplicate detections with the Obsessive-Compulsive tour once Kafka is in"*).

## Common mistakes
- Changing several things at once, so you can't tell which one caused the answer.
- Writing results without what you sent: a note must be reproducible.
- Fixing the bug during the session: write it down; the fix comes test-first, after.

## Check yourself
1. Which of your notes would you turn into a `@regression` scenario first, and why that one?
2. What would the **Couch Potato** tour try that the Antisocial tour didn't?
