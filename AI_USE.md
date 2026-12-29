# AI use

| agent and model | what you used it for | which files / parts |
|---|---|---|
| Claude Code (desktop app), Claude Opus 5.6 | Reading the brief, laying out design options, writing code and tests, running experiments | `starter/memory.py` except the part below, everything in `tests/` |
| Same | Drafting documents, which I reviewed | `README.md`, `writeup.md`, `DECISIONS.md`, `DEVLOG.md`, `AI_USE.md`, `CLAUDE.md`, `agent/SETUP.md` |

**How you split the work before handing it to the agent:**

I split the memory into four pieces and finished one before starting the next: this run's events and doors, finding old lessons, comparing the two, and general lessons. For each piece, the agent wrote no code until it had given me examples, the pros and cons of each option, and its own verdict. I then chose. For example, I rejected its suggestion that door confidence should fade over time.

For testing, I came up with ten scenarios and the agent reviewed them. It replaced one with a harder version and suggested three more. I approved the answers, and they were committed before anything was run.

**One thing the agent got wrong, and how you caught it:**

The agent's scoring put every object in view into one pile. I noticed that objects seen through other doorways would water down a good match. We tested it, and in a cluttered hallway the kitchen warning was missed. The agent then suggested ignoring other doorways when the room types differ. I kept them in, and my version still finds the kitchen lesson when the room type is unknown.

My scenario with a half-hidden cup also exposed a bug in the agent's code: it said both cups were red. That is fixed. Other mistakes are in `DEVLOG.md`.

**One part you wrote or rewrote fully yourself, and why:**

The object part of `score()` in `starter/memory.py` (commit `d0c129a`). It compares places one by one when the room type matches, and as one pile otherwise.

I found the problem and proposed the fix, then wrote the change myself. When the room types differ, the agent's version ignored everything seen through the doorways. I decided to keep those objects, because the robot did see them.

**If you used a mock instead of a real model (Decision track), say which behaviour you tested without one:**

Not applicable. This is the Memory track, and the memory uses no model.
