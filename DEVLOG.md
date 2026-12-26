# Development log

## 2026-12-26
- Did: read the brief, reading list, starter code and data. Chose Track 1 (memory). Set up the virtual environment, repository and agent instructions.
- Did: agreed six design choices (see DECISIONS.md), then built current-run memory: doors, objects, visited rooms, failed actions and route. 14 tests pass, and each of six deliberate bugs makes at least one test fail. Demos 2, 3 and 5 run.
- Did: agreed how to match prior experiences, then built retrieval. 28 tests pass. Demos 1 and 6 now run too.
- Did: agreed how to compare old and new evidence, then built get_context. 44 tests pass. Demos 4 and 7 run, so only demo 8 is left.
- Did: agreed how to form lessons, then built consolidate. 54 tests pass and all 8 demos run.
- Broke / got stuck on: simulator observations have no room type or mission, so get_context matches no old lessons for them.
- Broke / got stuck on: demo 2 adds an event in L1 when the agent was last in L4, so demo 5 shows a gap in the route.
- Agent got wrong: it first suggested counting rare objects more and a 0.35 cutoff. Its own test runs did not support either, so we dropped both.
- Agent got wrong: glimpsed objects were labelled as guesses, and its tests missed a bug that treated every old failure as a locked door. Both are fixed.
- Agent got wrong: it worded a lesson as "on a dining table", but one supporting example never mentions a table.
- Next: revisit the room type gap, then add load(), my own test scenarios and the metrics script.
- Later (out of scope for now): plot results for different weights.
- Later, must revisit: how get_context learns the room type. Simulator observations don't include it, so no old lessons match.
