# Curio Round 1: agent memory

The memory keeps two sources apart: lessons from earlier houses, and what happened in this run. When they disagree it returns both, with their sources. It is plain Python with fixed rules and no model. All eight required demos run.

## Design

### Two layers

| | Prior experience | Current run |
|---|---|---|
| **Holds** | The 22 supplied experiences | Every event, plus beliefs built from them |
| **Stored as** | A list loaded from JSON, never changed | An event list that only grows, and `Belief` records |
| **Source** | Experience ID | Step number |

General lessons made from the prior layer are also stored as beliefs, marked `persistent` and `inferred`.

### Ranking a match

Each old experience gets a score from 0 to 1:

- **Room type, 0.4:** match or no match.
- **Objects, 0.4:** shared objects divided by all objects.
- **Mission, 0.2:** shared words divided by all words. It counts less because 11 of the 22 experiences have the same mission.

If the room type matches, the current room and each doorway view are compared separately and the best one counts. Otherwise all objects go in one pile. Anything below 0.45 is dropped. One clue gives at most 0.40, so one clue is never enough. I chose the weights by reasoning, not by fitting them to data.

### Doors that change

A door is one thing with two sides, so walking through it links both. A new result never erases the old belief. It marks it `contradicted` and records which step replaced it. For the north door of L1 in `current_run_door_changes.jsonl`:

| Belief | Evidence | Replaced by |
|---|---|---|
| Locked | Step 2 | Step 6 |
| Open | Steps 6 and 8 (step 8 from the L4 side) | **Step 9** |
| **Locked (current)** | Step 9 | |

`RETURN` is not used as evidence about doors, because the simulator lets it pass through a locked one.

### Comparing the two layers

`get_context` labels each matched lesson `agrees`, `differs` or `untested`. A conflict names the experience, the step and both claims. In demo 4, `exp_001` says north was open, but step 4 found it locked. `exp_007` says east was the living room, but step 3 saw a counter, fridge and sink there. The second conflict is marked `inferred`, because the room type is a guess from objects.

### Lessons

Three lesson ideas are written by hand and tested against the data. Confidence is `(for + 1) / (for + against + 2)`, so it never reaches 1. "A cup next to a saucer is usually in the dining room" scores 0.73, with 7 observations for and 2 against. All its support comes from one house, and the memory says so.

## Results

A scenario passes only if every answer written for it is matched. The numbers come from `round1/track1_memory/tests/evaluate.py`.

| Part | Supplied cases | My scenarios |
|---|---|---|
| Finding old lessons | 5/5 | 2/6 |
| Doors and route | 2/2 | 2/2 |
| Conflicts and unknowns | 2/2 | 1/1 |
| Objects | 1/1 | 3/3 |
| General lessons | not covered | 1/1 |
| **Total** | **10/10** | **9/13** |

The supplied score is weak evidence, because I built the memory while looking at those cases. Nine of my 13 scenarios are my own ideas. The agent suggested the other four, along with sharper answers for some of mine, and I approved every answer. They were committed before the first run, which scored **8/13**. One failure was a bug: a half-hidden cup took the red cup's place, so both became red. Fixing it gave 9/13. I did not patch the other four.

The weakest part is finding old lessons.

## Ablation

| Version | Supplied | Mine |
|---|---|---|
| Full memory | 10/10 | 9/13 |
| No cutoff | 9/10 | 9/13 |
| No door updates | 9/10 | 8/13 |
| Objects in one pile | 10/10 | **10/13** |

- **No cutoff:** unrelated lessons come back for the garage and the laundry room. It gains scenario 12, but only by returning all 22 lessons.
- **No door updates:** a door that opened later is still reported as locked.
- **One pile:** this did better than my final version. In scenario 1, a busy junction, the kitchen warning should come first. Comparing place by place gives `exp_001` a perfect object match and pushes the warning to sixth. One pile puts it first, but only by 0.57 to 0.56. I kept place by place because it finds the warning in another cluttered hallway (in `tests/test_retrieval.py`) where one pile misses it. One scenario is too little to settle this.

### Do the weights matter?

![Scenarios passed for 171 sets of weights](round1/track1_memory/tests/weights.svg)

I tried 171 sets of weights with the cutoff fixed at 0.45. No set passes more than 10 of my 13 scenarios. Nine sets do one better than mine overall, such as 0.35 / 0.40 / 0.25. They pass scenario 12 and still fail 1, 2 and 3. I kept my weights, because switching after seeing these results would be tuning to the test. The nine sets give less weight to the room type, which fits failure 3 below.

## Three failures

None of these is fixed.

**1. Opposite missions look the same (scenario 2).**
- **Input:** a hallway with a sign, and the mission "find the kitchen".
- **Did:** put `exp_012`, about avoiding the kitchen, first with a perfect 1.0.
- **Should have:** put `exp_011`, "follow signs", first. It came second with 0.8.
- **Why:** the mission is compared as a set of words, and "do not enter" is thrown away as filler.

**2. Unfamiliar words (scenario 3).**
- **Input:** a lounge with a couch, a television and a mug, looking for a mug next to a saucer.
- **Did:** returned nothing.
- **Should have:** returned `exp_006`, about a cup on a living room sofa that had no saucer.
- **Why:** similar words come from a short hand-written list that has mug and cup, but not couch and sofa.

**3. Room type not given (scenario 12).**
- **Input:** a simulator-style observation with a plant here, a counter, fridge and stove to the west, and the mission "find cup, avoid kitchen".
- **Did:** returned no lessons.
- **Should have:** returned the kitchen warning, `exp_022`.
- **Why:** the simulator never gives a room type, so 0.4 of the score is lost. The warning reached 0.43, just under the cutoff. This matters most, because Round 2 uses this format.

**Another limitation:** door confidence doesn't fade. A door checked 30 steps ago looks as certain as one checked just now, so `last_checked` is returned with it.

## What I would try next

1. Work out the room type from what the agent sees, marked as a guess.
2. Treat "avoid" and "do not" as part of the mission's meaning.
3. Compare the hand-written word list with a small embedding model.
4. Add `load()`, so memory can carry over between runs.
5. Test the nine better sets of weights on new scenarios.
