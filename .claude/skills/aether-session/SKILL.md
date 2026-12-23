---
name: aether-session
description: Start or end an AETHER work session. "start" reads the docs and says in a few lines where we are, today's goal, hours left and the last concept. "end" asks for hours, then updates docs/PROGRESS.md (state, hours, log, the day's journal entry), docs/CURRICULUM.md and the concept journal pages with diagrams, and offers a commit. Use it whenever Ayush begins a day or session ("let's start", "where are we", "start day 3", "morning") or stops ("stopping for today", "wrap up", "that's it", "end session", "done for now"), even if he doesn't name the skill.
---

# AETHER session: start and end

The project runs on its docs. `docs/PROGRESS.md` is the live state, and the journal is how Ayush recalls what he learned. This skill keeps both true at the edges of each session, so nothing is lost between days.

Pick the mode from the request: `start` or `end`. If unclear, ask.

## Start (read only)

1. Read `docs/PROGRESS.md`, `notebooks/README.md`, and today's row plus "If we fall behind" in `docs/PLAN.md`. Today's date picks the row; the plan runs 21 Dec 2026 (day 1) to 3 Jan 2027 (day 14).
2. Run `git status --short` and `git log --oneline -5` to spot uncommitted or unexpected work.
3. Reply in about three lines, picture first if the global CLAUDE.md asks for one:
   - where we are (day N of 14, phase, hours used of 82)
   - today's goal and its check, from the plan row
   - a one-line reminder of the last concept covered, from the newest journal entry
4. Flag, briefly: builds over their planned hours, uncommitted work, open "Still fuzzy" items or unanswered predictions from the last entry.

Change no files. No quiz unless Ayush asks.

## End

Do these in order. Ask before writing anything you can't back with what happened in the session.

1. **Hours.** Ask how long the session took and, if it spanned builds, the split. Never guess hours; if Ayush doesn't know, write "not confirmed".
2. **Gather.** From the conversation, `git status` and `git log` since the last session-log row: what was built, decided, tested, and what went wrong.
3. **Check experiments.** List every number measured this session. Each needs its code and result in a notebook, and a row in `notebooks/README.md` (rules in `CLAUDE.md`, "Experiments"). Look in the scratchpad for scripts or outputs not yet saved. Fix gaps now, while the context is still here; name any that can't be fixed.
4. **Check decisions.** Every decision made today should already be in the Decisions table with its date (it is written as it happens). Add any that were missed and say so.
5. **`docs/PROGRESS.md`:**
   - **Now:** phase, hours used, next step.
   - **Hours by build:** add today's hours to the right rows.
   - **Session log:** one row: date, hours, done, next.
   - **Journal:** the day's entry, newest day first, in the format below.
   - **Evidence so far:** a short summary of any result we measured, with its limits and a link to its notebook.
6. **`docs/CURRICULUM.md`:** update rows that changed. Read the status key at the top: each status needs the one before it, and the evidence that status names. Link the evidence (a journal page, a test, a result). Fill in "Written by" honestly (`Ayush`, `Claude`, `Together`, `Library`). If unsure a status is earned, leave it and say why.
7. **Concept pages.** For each concept finished or taught today, write `docs/journal/NN-short-name.md` (next free number). Follow the existing pages: diagrams first, a few short lines with worked numbers between them, tests run and their results, and draft interview lines. Mark it "Drafted by Claude from our chat; rewrite in your own words." Redraw the diagrams from the chat as standalone SVGs in `docs/journal/figures/NN-name.svg`, in the same style as the existing figures (copy the `<style>` block from one). Check each with `xmllint --noout` and look at one or two in the browser.
8. **Overrun.** If a build is past its planned hours, say so and suggest what to shrink, using the order in `docs/PLAN.md`. Never drop a concept without Ayush agreeing.
9. **Hand back.** List the files changed in a few lines. Ask Ayush whether he wants to add his own notes. Offer a commit; commit only if he says yes.

### Day journal entry format

```markdown
### Day N, Weekday D Month YYYY: short title

**What we did**
- ...

**How it happened**
- ... (include mistakes, surprises, and where Claude's explanation got in the way)

**Key learning points**
- **Bold one-line idea.** One plain line with a worked number if there is one.

**Still fuzzy / to come back to**
- ...

**Ayush's notes**
-
```

Short student-note style, simple English, few words. If the day already has an entry (a second session), extend it instead of adding another.

## Rules that matter here

- **"Ayush's notes" is his.** Never write, edit or fill it in, even to tidy it. That section is his own voice in a portfolio.
- **No status without evidence.** A raised status that isn't earned makes the matrix worthless as a record.
- **The repo is public.** Keep personal details (email, home paths, private names) out of docs, journal and commit messages. Grep the diff for them before offering a commit.
- **Commits:** small, one idea each (e.g. docs vs code), never `.DS_Store`, large data, weights or hidden truth. End messages with the attribution line from the system prompt.
- **Honest record.** Say what failed, what is untested, and which results came from throwaway checks rather than repo code.
