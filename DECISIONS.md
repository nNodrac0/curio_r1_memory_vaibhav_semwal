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
