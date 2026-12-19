# StarTrail Studio · AI Quest Crafter

A quest design tool for writers. Pick a theme and difficulty, generate playable objectives and review the five most recent briefs.

## Acceptance checklist

- Adventure at difficulty 3 must include “defeat the dragon” and “level 3 challenges”.
- POST /generate-quest accepts a JSON theme and integer difficulty from 1 to 5.
- Invalid and empty inputs produce HTTP 400 with actionable messages.
- GET /last-quests returns up to five descriptions, newest first, in memory.
- A fresh checkout should work without credentials or a database.
