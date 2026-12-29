# Development log

## 2026-12-23
*(Written on 2026-12-29.)*
- Did: read the brief with the agent, compared the three tracks and went through the deliverables. Leaned towards Decision at first.
- Next: choose a track and start.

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
- Later (out of scope for now): plot results for different weights. (Done on 2026-12-29.)
- Later, must revisit: how get_context learns the room type. Simulator observations don't include it, so no old lessons match.

## 2026-12-28
*(Written on 2026-12-29.)*
- Did: came back to the project and reviewed with the agent what was done and what was left.
- Next: go through the code step by step, then test scenarios, results and the write-up.

## 2026-12-29
- Did: found that clutter seen through other doorways weakens good matches in `score`. In a hallway with 12 objects in view, the kitchen warning exp_022 was missed. Rewrote the object part myself: places are compared one by one when the room type matches, and as one pile otherwise.
- Did: the agent added five tests for this change. 58 tests pass, and one is marked as a known failure.
- Agent got wrong: it suggested ignoring other doorways when the room types differ. My version keeps them, so it still finds the kitchen lesson when the room type is unknown.
- Known weakness: in an empty garage with only a sofa next door, two living room lessons still match (0.60).
- Did: the agent built the results script (tests/evaluate.py) with three ablations. Supplied cases: full memory 10/10, no cutoff 9/10, no door updates 9/10, one pile of objects 10/10.
- Noticed: the supplied cases are too easy. Removing the place-by-place scoring changes nothing on them, so my own scenarios need cluttered rooms.
- Did: decided 13 scenarios and their answers (ten were my ideas, and one of those was swapped for a harder version; the agent suggested three more). Committed them unrun (a829e80), then ran them.
- First run: full memory 8/13. Failed: 01 busy junction, 02 wants the kitchen, 03 other words, 07 half-hidden cup, 12 room type not given.
- Ablation on my scenarios: no cutoff 8/13, no door updates 7/13, one pile of objects 9/13.
- Noticed: place-by-place scoring did worse than one pile here. It raises exp_001 and other route lessons above the kitchen warning in 01, which drops from first to sixth.
- Noticed: "no cutoff" passes 12 only because it returns all 22 lessons, so its 8/13 looks better than it is.
- Agent got wrong: a half-hidden cup listed before the red one was matched to the red cup's belief, so both became red.
- Did: fixed 07 by matching the most detailed objects first. Rerun: full memory 9/13, no cutoff 9/13, no door updates 8/13, one pile of objects 10/13. Supplied cases unchanged.
- Decided: report 02, 03 and 12 as the three failures, and 01 as the cost of place-by-place scoring. Not patching them, so the scenarios stay a fair test.
- Did: the agent drafted writeup.md and checked its figures against the code.
- Did: the agent drafted README.md and AI_USE.md. The kit's README is now KIT_README.md.
- Did: reviewed the drafts and pushed the repository to GitHub.
- Did: plotted the results for 171 sets of weights. None passes more than 10 of my 13 scenarios, and nine do one better than ours overall. Kept our weights.
- Did: added the video link and the redacted chat logs, and ran everything from a fresh clone of the GitHub repository.
- Next: submit the form.
