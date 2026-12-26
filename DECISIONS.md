# Decisions

## Both sides of a door are one door
- Chose: once the agent walks through a door, link the two sides so they share one history.
- Why: at step 8 the agent uses the L1/L4 door from L4, and at step 9 finds it locked from L1. Unlinked, memory would still say L4 south is open.
- Considered and rejected: separate doors per room and direction. Simpler, but the two sides can disagree.
- Assumes: there are no one-way doors.

## A changed door gets a new belief
- Chose: add a new belief and mark the old one `contradicted`, with the step that replaced it.
- Why: each belief keeps its own source, and we can name the event that replaced it.
- Considered and rejected: editing one belief in place, which loses detail about the old one.

## Door confidence does not fade
- Chose: confidence stays fixed until new evidence arrives.
- Why: fading needs a speed that we would have to guess.
- Considered and rejected: `0.5 + 0.45 * 0.95^steps`, fading towards "don't know".
- Trade-off: old door news looks as certain as fresh news, so `last_checked` is returned with it.

## A jump in the log is a gap, not a move
- Chose: record the gap and stop the route there. Later moves are still listed in `moves`.
- Why: the route should contain only moves that were recorded. A made-up step could pass through a locked door.
- Considered and rejected: adding the new room to the route anyway.

## RETURN is not evidence about doors
- Chose: RETURN updates the agent's position and route but not door beliefs.
- Why: the simulator lets RETURN pass through a locked door. We tested this.
- Considered and rejected: treating it like a normal move, which would give a false "open".

## An object that isn't seen again is uncertain
- Chose: mark it `unknown` with confidence 0.5, and keep where it was last seen.
- Why: it may have moved, been hidden or been missed.
- Considered and rejected: saying it is gone.

## Score matches out of 1, with fixed weights
- Chose: room 0.4, objects 0.4, mission 0.2. Room is match or no match; objects and mission use shared items divided by all items.
- Why: lessons are mostly about places, and objects describe what is around the agent. The mission says little, because 11 of the 22 experiences share "find cup". These are reasoned choices, not learned from data.
- Checked: of 171 weight combinations (including this one), 154 kept the same best match for q1 to q4, and 108 of those also left room for a cutoff.
- Considered and rejected: counting shared words (good and bad matches score close together), and counting rare objects more (hardly changed any ranking).

## Cutoff of 0.45
- Chose: return nothing below 0.45.
- Why: one clue gives at most 0.40, so one clue is never enough.
- Considered and rejected: 0.35, which returns a kitchen lesson for a garage with a cup in it.

## Similar words match
- Chose: a small list, mug = cup and corridor = hallway. Also used when tracking objects in the current run.
- Why: exp_019 shows the detector calling a cup a mug.
- Considered and rejected: exact words only, which misses these lessons.
- Limitation: the list is written by hand, so other similar words are missed.

## Objects seen through a doorway count
- Chose: add glimpsed objects to the visible ones.
- Why: for q2, the kitchen warning exp_022 rises from fifth place to first.
- Considered and rejected: using only the current room.

## "any" matches everything
- Chose: a lesson marked "any" matches every room or mission.
- Why: general lessons such as exp_016 (return to start) would otherwise never be found.
- Considered and rejected: treating "any" as an ordinary word. The cutoff stops these lessons matching on that alone.

## Ties
- Chose: most often observed first, then most recent.
- Why: file order is accidental.

## Conflicts cover doors and rooms
- Chose: compare old door results with today's doors, and old room types with what is behind a door today. Room conflicts are marked `inferred`.
- Why: exp_007 says east is the living room, but today east shows a fridge and sink. A door check alone would miss that.
- Considered and rejected: doors only.
- Limitation: room types come from a short hand-written list of objects, and the old room type is read from the lesson's wording.

## An old lesson is never marked wrong
- Chose: say it differs from this house, and that today's evidence is stronger here.
- Why: a locked door here doesn't undo four good results in house A.
- Considered and rejected: marking the old lesson contradicted.

## Every matched lesson is labelled
- Chose: `agrees`, `differs` or `untested`, for every match above the cutoff and not only the top three.
- Why: otherwise "agrees" and "never checked" look the same.

## Today's facts: this room plus objects the mission names
- Chose: doors, glimpses, objects and failures for the current room, plus mission objects seen elsewhere.
- Why: the full log keeps growing, but this room alone would hide the red cup already seen in L5.
- Considered and rejected: everything, and this room only.

## Remember what was seen in a room
- Chose: use remembered exits, glimpses and objects when the observation doesn't include them. A fresh view wins.
- Why: demo 4 lists no exits, but step 3 saw all four doorways.

## Room type is never guessed for the current room
- Chose: if the room type or mission isn't given, say so in `unknowns`.
- Why: a plant doesn't prove a room is a hallway.
- Limitation: simulator observations never include a room type or mission, so no lessons matched one we tried.

## Unknowns
- Chose: untried exits, exits never looked for, and missing query details.
- Why: in the door-change log the agent never looked around in L1, so there may be exits it hasn't seen.
