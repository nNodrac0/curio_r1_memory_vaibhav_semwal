# Development log

## 2026-12-26
- Did: read the brief, reading list, starter code and data. Chose Track 1 (memory). Set up the virtual environment, repository and agent instructions.
- Did: agreed six design choices (see DECISIONS.md), then built current-run memory: doors, objects, visited rooms, failed actions and route. 14 tests pass, and each of six deliberate bugs makes at least one test fail. Demos 2, 3 and 5 run.
- Did: agreed how to match prior experiences, then built retrieval. 28 tests pass. Demos 1 and 6 now run too.
- Broke / got stuck on: demo 2 adds an event in L1 when the agent was last in L4, so demo 5 shows a gap in the route.
- Changed my mind on: counting rare objects more, and a 0.35 cutoff. Testing did not support either.
- Next: agree how to compare prior and current evidence, then build get_context.
- Later (out of scope for now): plot results for different weights.
