---
description: Lab warm-up in the terminal, 50/50 lab concepts and assigned book sections, reading your local book copies (pass "books" for the book half only)
argument-hint: "[books]"
---

# Lab warm-up (Claude Code, outside the lab's 60 minutes)

Run the learner's 10–15 minute warm-up here in the terminal. Follow "Warm-up in the chat" in `docs/learning/README.md` and the skill `learning-instructor`. If the argument is `books`, do only the book half (the scheduled run already did the lab half).

## 1. Find today's material
- Current day: the open day branch (`git branch --show-current`, or the newest `challenges/day-NNN/`), `.lab/state.json` and that day's `README.md` ("Concepts practised" cards).
- Concept ladder and spacing: `docs/learning/README.md`.
- Assigned reading: `docs/READING.md` ("Reading this week") and the "Book reference" lines of the current and the last few days' READMEs.
- Missed items: any "Warm-up: missed …" line in recent `challenges/day-*/FEEDBACK.md`.
- Never open the `answers` branch.

## 2. Read the books locally
The learner's own copies are on this computer, in `docs/books/` (git-ignored: PDFs, and HTML made by `docs/books/pdf_to_html.py`), or in the folder named by `$LAB_BOOKS_DIR` if it's set. If the personal `book-library` skill is installed, use it to find files and chapters.
- Read **only** the assigned sections (prefer the HTML; for a PDF, read just the pages of that chapter).
- If a book or chapter isn't found, say which one, use `docs/reading-notes/` or the free online edition (Inference Engineering at baseten.co, Architecture Patterns with Python at cosmicpython.com), and label those questions "from your notes" or "from the free edition".
- **Copyright:** never write book text into any file, commit or message beyond one quote under 15 words per book. Paraphrase everything in your own words. Never copy the book files anywhere.

## 3. Quiz, one question at a time (about 6–8 questions)
Half lab (concepts due by spacing: about 1, 3, 7 or 21 days since last practised, plus `skills_to_reinforce` and missed ones), half books (this week's sections, plus sections from about 3, 7 or 21 days ago).
- Show one multiple-choice question (A–D), name the book and chapter for book questions, and **wait for the learner's answer**.
- Then say right or not quite, give the correct option with a two-line explanation using the industry term, and connect it to the product (Watchful, cameras, detections, incidents) where you can.
- Ask about why and when, not trivia. Wrong options come from real beginner mistakes.

## 4. Flashcards, one at a time (about 6–8 cards)
Half for today's new lab concepts, half for this week's reading. Show the front (a plain-words idea or a short situation), **wait** for the learner to answer or press Enter, then show the back (the industry term, a one-line meaning, and where it appears in today's challenge or the book section).

## 5. Wrap up
- List what was missed, as one line the learner can paste into today's `FEEDBACK.md`: `Warm-up: missed <concept or book ch. N: topic>, …`. Offer to add it yourself; only write it if they say yes.
- One tip for today, then: "Start the lab timer with `lab start NNN`."
- Never reveal a drill's or challenge's solution.
