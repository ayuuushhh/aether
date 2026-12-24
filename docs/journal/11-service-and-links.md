# 11 · The service and its linked records

Built Wednesday 23 December 2026, finished just after midnight. Drafted by Claude from our chat; rewrite in your own words.

**One line:** the leak finder now runs as a small service, and every answer it saves points to the readings it used.

## The service

![A request goes through the maps and the finder; the answer comes back and is saved](figures/38-baseline-service.svg)

- **The method has not changed.** The service gave the same answer as calling the finder directly, 5 times out of 5.
- **It keeps the maps.** A new wind takes about 5 s. Exactly the same wind again takes under 0.1 s ([notebook 03](../../notebooks/03-baseline-service.ipynb)).
- **Only this Mac can reach it.**

## `aether.db`: a database in one file

- The file holds the data. `sqlite3`, a library that comes with Python, knows how to read and write it. Like `budget.xlsx` and Excel.
- A save happens completely or not at all, even if the program crashes halfway.
- Deleting the file only loses saved answers. The finder never reads it.

## Links

![Estimate 1 uses readings 3 and 4 but not the failed reading 5](figures/39-linked-records.svg)

- **Ontology = the rulebook.** "An estimate can use a reading." Four allowed links, in `ontology.py`.
- **Knowledge graph = the facts.** "`estimate:1` uses `reading:3`." One row each in the `links` table:

| from_id | link | to_id |
|---|---|---|
| estimate:1 | `uses` | reading:3 |
| estimate:1 | `made_by` | model:bayes-grid-v1 |
| reading:5 | `part_of` | investigation:1 |

- Reading 5 failed, so it belongs to the investigation but nothing `uses` it. The saved example has 20 readings; 16 were used.
- **What it buys:** "why do you say the leak is there?" becomes a lookup. On day 8 the chat assistant reads the links instead of guessing.
- **What it doesn't say:** how much each reading mattered.

## Core lines

```python
# service.py: a failed reading is not evidence
used = [i for i, r in enumerate(request.readings) if r.gas is not None]

# store.py: every link is checked against the rulebook before it is saved
check_link(from_id, link, to_id)
db.execute("INSERT INTO links VALUES (?, ?, ?)", (from_id, link, to_id))
```

## Checks

- 82 tests pass. The store and link tests, and the service tests, were written before the code.
- Breaking the code on purpose: skipping the rulebook check passed every test at first, so it got its own test.
- The one saved answer in the old layout was converted and compared with the original; they match.

## Limits

- One estimate per investigation. Day 9 makes one after every reading, so the lookup will need a small change.
- SQLite does not check that both ends of a link exist. Our code only links rows it has just saved, and a test checks it.
- The service always answers, even if no single leak fits the readings. Several users at once is not tested.

## Interview lines (draft)

- "Every answer carries its provenance: which readings and which model produced it, recorded as it happens rather than reconstructed later."
- "I used a links table in SQLite, not a graph database, because our questions follow one or two links, not long chains."

## Who did what

Ayush chose the simplest service, asked what each part was for, and agreed the links table. Claude proposed the design, wrote the code and ran the tests.

## Predictions

| Question | Ayush's guess | What happened | Why |
|---|---|---|---|
| | | | |
