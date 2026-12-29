# Forked session: walking through the work so far

Exported from Claude Code. Times are IST. Messages, tool calls and tool results are complete and unedited, except that private details are replaced with `[REDACTED]`. Left out: the app's internal records and reminders, the model's hidden reasoning, and image files. This chat began as a copy of the main session, so only its own part is shown.

## User (2026-12-28 17:42)

I am coming back to this project after some time can you go from the start about what all have we done and what all is left?

## Claude (2026-12-28 17:42)

I'll check the project as it stands now rather than rely on my earlier notes.

### Tool call: mcp__ccd_turn__update_plan (2026-12-28 17:42)

```
intro: I'll check the current state of the project, then recap what's done and what's left.
items: [{"content": "Check commits, tests, demos and missing files", "status": "in_progress"}, {"content": "Recap what's done and what's left", "status": "pending"}]
scope: continuation
```

### Tool result: mcp__ccd_turn__update_plan

```
Plan shown (2 steps). If a plan the user agreed has steps left, end your answer on whether to go on with it.
```

### Tool call: Bash (2026-12-28 17:42)

```
command: cd "/d/College/Winter 2nd year/Curio Task/Curio_Recruitment_Kit" || exit 1
date; git log --format='%h %ad %s' --date=format:'%d %b %H:%M'; echo "status:"; git status --short; git branch -a; echo "remotes:"; git remote -v
echo "--- submission files"; for f in README.md writeup.md writeup.pdf AI_USE.md DEVLOG.md DECISIONS.md CLAUDE.md agent/SETUP.md; do [ -e $f ] && echo "yes $f" || echo "NO  $f"; done; ls agent/logs round1/track1_memory/tests; grep -n TODO -r agent/SETUP.md; grep -n "def load\|def save" round1/track1_memory/starter/memory.py; tail -8 DEVLOG.md
echo "--- tests"; cd round1/track1_memory; ../../.venv/Scripts/python -B -m pytest -q -p no:cacheprovider tests | tail -2
../../.venv/Scripts/python -c "
import json,glob
for f in sorted(glob.glob('outputs/*.json')): print(json.load(open(f))['status'],f)"
description: Check commits, submission files, tests and demo status
```

### Tool result: Bash

```
Mon Dec 28 17:42:58 IST 2026
1a9d80b 26 Dec 23:57 Add consolidate: three lessons from prior experiences
104cc59 26 Dec 23:49 Note the room type gap to revisit
6e8c527 26 Dec 23:44 Add get_context: compare prior lessons with this run
0888862 26 Dec 23:28 Correct two notes in the decision and dev logs
ab0e29d 26 Dec 23:28 Add retrieval of prior experiences
2db7931 26 Dec 23:11 Build current-run memory: doors, objects and route
f166670 26 Dec 23:11 Add Curio kit and project setup
status:
* main
remotes:
--- submission files
yes README.md
NO  writeup.md
NO  writeup.pdf
NO  AI_USE.md
yes DEVLOG.md
yes DECISIONS.md
yes CLAUDE.md
yes agent/SETUP.md
agent/logs:
README.md

round1/track1_memory/tests:
test_consolidate.py
test_context.py
test_current_run.py
test_retrieval.py
5:- Editor and extensions: TODO
27:Link: TODO
488:    def save(self, path):
493:def load_events(path):
- Broke / got stuck on: simulator observations have no room type or mission, so get_context matches no old lessons for them.
- Broke / got stuck on: demo 2 adds an event in L1 when the agent was last in L4, so demo 5 shows a gap in the route.
- Agent got wrong: it first suggested counting rare objects more and a 0.35 cutoff. Its own test runs did not support either, so we dropped both.
- Agent got wrong: glimpsed objects were labelled as guesses, and its tests missed a bug that treated every old failure as a locked door. Both are fixed.
- Agent got wrong: it worded a lesson as "on a dining table", but one supporting example never mentions a table.
- Next: revisit the room type gap, then add load(), my own test scenarios and the metrics script.
- Later (out of scope for now): plot results for different weights.
- Later, must revisit: how get_context learns the room type. Simulator observations don't include it, so no old lessons match.
--- tests
......................................................                   [100%]
54 passed in 0.34s
ok outputs\demo_1_retrieve.json
ok outputs\demo_2_add_observation.json
ok outputs\demo_3_failed_actions.json
ok outputs\demo_4_conflict.json
ok outputs\demo_5_start_and_route.json
ok outputs\demo_6_nothing_relevant.json
ok outputs\demo_7_door_now.json
ok outputs\demo_8_consolidation.json
```

## Claude (2026-12-28 17:43)

**The deadline is tonight at 23:59, about 6 hours from now (it's 17:43).** The code works: all 8 demos run and all 54 tests pass. But most of the submission material isn't started, and nothing is on GitHub yet.

## What we're building

A **memory** for a robot looking for a cup in a house. It keeps two notebooks: 22 **old lessons** from other houses, and **what happened today**. When they disagree, it shows both and where each came from.

## What's done (all on the 26th)

| Part | What it does | Example |
|---|---|---|
| **Today's notebook** | Tracks doors, objects and the route | North door: locked, then open, then locked **now**, with full history |
| **Finding old lessons** | Scores room 0.4, objects 0.4, mission 0.2; ignores anything under 0.45 | A garage matches nothing |
| **Comparing old and new** | Marks each lesson agrees, differs or untested | "Go north" conflicts with today's locked door |
| **Forming lessons** | Combines repeated evidence, keeping counterexamples | "A fridge or stove usually means a kitchen" (0.89) |

You made the main design choices, and they're in [DECISIONS.md](../../DECISIONS.md) with reasons. There are 7 local commits.

## What's left, in the order I'd do it

1. **Your own test scenarios and a results script:** 8–10 cases where you decide the right answers.
2. **Ablation:** switch off one feature, such as the cutoff, and compare the results.
3. **Three failure cases:** we already have candidates:
   - Simulator views don't include the room type, so no old lessons matched.
   - Unlisted similar words, such as "couch" and "sofa", don't match.
   - A door checked 30 steps ago still shows 0.95 confidence.
4. **Documents:** a two-page write-up, `AI_USE.md`, today's dev log entry, and a README of your own (it's still the kit's original).
5. **Things only you can do:**
   - Record the 5–10 minute screen video.
   - Tell me your editor for `agent/SETUP.md`.
   - Write or rewrite one part yourself, because `AI_USE.md` asks about it.
6. **Submit:** export our chats to `agent/logs/` with personal details removed, push to GitHub, test a fresh clone, and fill in the form.

**Start screen recording now**, while there's still work left to show.

## What I'd skip tonight

- **The room type gap.** You wanted to revisit it, but the Round 1 demos don't need it. I'd report it as a limitation, and fix it only if everything else is finished.
- **`load()` and the weight plot.** `load()` is for Round 2, and the plot is optional.

I'd aim to push by about 22:00, to leave time for the fresh-clone check and any upload problems.

Shall I start by drafting the test scenarios, with the answers left blank for you to fill in?

## User (2026-12-29 17:05)

Okay, can we now go from the start one step at a time about what all we did, and what we implemented, what tests we added etc bascialy i want to know each and every detail of what we did, from the very start we will go prompt by prompt, before anything tell me what came in the starter pack. If you want i can provide to you the starter code and all or you can see from each git commit what we added, start from the very start what was given to us and the problem at hand.

## Claude (2026-12-29 17:05)

I can use the first commit, `f166670`, which has the original kit, so you don't need to send anything. I'll check it now.

### Tool call: mcp__ccd_turn__update_plan (2026-12-29 17:05)

```
intro: I'll read the original starter from the first commit, then explain what you were given and the problem.
items: [{"content": "Read the original kit from Git", "status": "in_progress"}, {"content": "Explain starter pack and problem", "status": "pending"}]
scope: continuation
```

### Tool result: mcp__ccd_turn__update_plan

```
Plan shown (2 steps). If a plan the user agreed has steps left, end your answer on whether to go on with it.
```

### Tool call: Bash (2026-12-29 17:05)

```
command: cd "/d/College/Winter 2nd year/Curio Task/Curio_Recruitment_Kit" || exit 1
date; git log --oneline | head -3; git status --short; git remote -v; echo "--- first commit files"; git show --name-only --format= f166670 | grep -v images/
echo "--- original memory.py"; git show f166670:round1/track1_memory/starter/memory.py | grep -nE 'def |class |raise|pass$|: .*#|self\.'
echo "--- run_demos changed since?"; git diff --stat f166670 HEAD -- round1/track1_memory/starter/run_demos.py round1/track1_memory/*.json*
description: Read the original kit from the first commit and check the current state
```

### Tool result: Bash

```
Tue Dec 29 17:05:32 IST 2026
1a9d80b Add consolidate: three lessons from prior experiences
104cc59 Note the room type gap to revisit
6e8c527 Add get_context: compare prior lessons with this run
--- first commit files
.gitignore
AI_USE_TEMPLATE.md
CLAUDE.md
DECISIONS_TEMPLATE.md
DEVLOG_TEMPLATE.md
README.md
agent/SETUP.md
agent/SETUP_TEMPLATE.md
agent/logs/README.md
curio_env/__init__.py
curio_env/env.py
curio_env/render.py
curio_env/vision.py
docs/interface_contract.md
example_agents/keyboard_agent.py
example_agents/random_agent.py
layouts/practice.json
requirements-dev.txt
requirements.txt
round1/common/demo_output.py
round1/track1_memory/current_run_door_changes.jsonl
round1/track1_memory/current_run_example.jsonl
round1/track1_memory/prior_experiences.json
round1/track1_memory/starter/memory.py
round1/track1_memory/starter/run_demos.py
round1/track1_memory/test_situations.json
round1/track2_decision/prior_experiences.json
round1/track2_decision/scenarios.json
round1/track2_decision/starter/decision.py
round1/track2_decision/starter/llm.py
round1/track2_decision/starter/run_demos.py
round1/track3_spatial/observations.jsonl
round1/track3_spatial/starter/run_demos.py
round1/track3_spatial/starter/world_model.py
run_agent.py
smoke_test.py
--- original memory.py
3:Replace every `raise NotImplementedError`. You may change anything, as long as the three
12:class Belief:
14:    fact: str                      # e.g. "door N of L1 is locked"
15:    location: str | None           # e.g. "L1"
16:    source: str                    # step number ("step:9") or experience id ("exp_001")
17:    observed_at: int | str         # step number, or a date for prior experiences
18:    confidence: float              # 0 to 1
19:    status: str = "known"          # known | unknown | inferred | contradicted
20:    kind: str = "observed"         # observed | inferred
21:    persistence: str = "temporary" # persistent (e.g. "kitchens have fridges") | temporary (e.g. "door locked now")
22:    supporting: list = field(default_factory=list)   # sources that agree
26:class Memory:
27:    def __init__(self, prior_path):
28:        self.prior = json.loads(Path(prior_path).read_text())
29:        self.events = []      # current-run events, in order
30:        self.beliefs = []     # Belief objects, built from events and consolidation
33:    def retrieve(self, situation, k=3):
36:        raise NotImplementedError("retrieve: score prior experiences against the situation")
39:    def add_event(self, event):
40:        self.events.append(event)
41:        self._update_beliefs(event)
43:    def _update_beliefs(self, event):
46:        pass
48:    def visited(self):
49:        raise NotImplementedError
51:    def last_seen_at(self, location_id):
52:        raise NotImplementedError
54:    def failed_actions(self):
55:        raise NotImplementedError
57:    def get_start_information(self):
59:        raise NotImplementedError
62:    def get_context(self, current_observation):
65:        raise NotImplementedError
67:    def consolidate(self, min_support=3):
70:        raise NotImplementedError
72:    def save(self, path):
73:        Path(path).write_text(json.dumps({"events": self.events,
74:                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))
77:def load_events(path):
--- run_demos changed since?
```

## Claude (2026-12-29 17:05)

**First, the deadline:** the brief says 28 December, 23:59, which has passed. This project has no GitHub remote and no new commits since the 26th. If you haven't submitted or got extra time, message the organisers now, before we go through the rest.

# Step 1: What you were given

## The problem

A robot moves through a simulated house, one room at a time. Its mission is to **find the cup next to the saucer, photograph it, and return to the start without entering the kitchen**. It never sees the full map.

There were three tracks: memory, decision and spatial. You chose **memory**, so your job isn't to move the robot. It's to answer: **"What do we know, how do we know it, and is it still true?"**

The hard part is that old knowledge can be wrong here. The brief puts it this way: "yesterday's open door is today's locked door."

## The files for your track

All of these are in `round1/track1_memory/`:

| File | What's in it |
|---|---|
| `prior_experiences.json` | **22 old lessons** from two houses and an office |
| `current_run_example.jsonl` | **11 events** from one run, where the north door of L1 is locked |
| `current_run_door_changes.jsonl` | **9 events** where that door is locked, then open, then locked |
| `test_situations.json` | **6 test questions** (q1–q6), such as a garage that matches nothing |
| `starter/memory.py` | The unfinished code |
| `starter/run_demos.py` | Runs the 8 required demos and saves the results |

**An old lesson** (`exp_001`, shortened):
> In house A, in a hallway with a plant, the robot went north. It worked, and was seen 4 times.

**An event from today** (step 4, shortened):
> In L1, saw a plant, tried to go north, **failed: door locked**.

The kit also has a house simulator, a document describing the shared data formats, and the files for the other two tracks.

## What the starter code already did

- Loaded the 22 old lessons
- Stored each event in a list
- Had a basic `save()`
- Defined a `Belief`: one remembered fact, with its source, step, confidence and status

## What was missing

Eight functions, which were the actual task:

| Function | What it had to do | Demo |
|---|---|---|
| `retrieve` | Find useful old lessons | 1, 6 |
| `_update_beliefs` | Turn events into facts, and handle changes | 7 |
| `visited` | List the rooms visited | none |
| `last_seen_at` | Say what was last seen in a room | 2 |
| `failed_actions` | List what failed, where and why | 3 |
| `get_start_information` | Give the start room and route | 5 |
| `get_context` | Compare old lessons with today | 4, 7 |
| `consolidate` | Turn repeated evidence into lessons | 8 |

The kit's README says every demo starts as `not_implemented`. We haven't changed the supplied data or `run_demos.py` since; our code went into `memory.py`, with our tests in a new `tests/` folder.

**Step 2** is your first prompt: reading everything, the traps we found in the data, and the plan we made.

Is this part clear, and shall I go on to step 2?

## User (2026-12-29 17:10)

explain step 1 more, especially the json and jsonl files first tell me what exactly in each and how are we going to use each in our solution, by showing the actual content in it (take one example from it). Then when proceed to the memory.py and run_demos.py file after i say so.

## Claude (2026-12-29 17:11)

**JSON vs JSONL:** a `.json` file holds one complete block of data. A `.jsonl` file holds one JSON record **per line**, which suits a diary: each new event is just a new line.

| File | Think of it as | Changes during a run? |
|---|---|---|
| `prior_experiences.json` | The old notebook | No |
| `current_run_example.jsonl` | Today's diary, run 1 | Yes, one event at a time |
| `current_run_door_changes.jsonl` | Today's diary, run 2 | Yes, one event at a time |
| `test_situations.json` | The exam questions | No |

## 1. `prior_experiences.json`: the old notebook

It has 22 lessons: 13 from house A, 8 from house B and 1 from an office. 14 were successes and 8 were failures. Here's one:

```json
{
  "id": "exp_001",
  "environment": "house_A",
  "situation": {
    "location_type": "hallway",
    "visible": ["plant", "doorway"],
    "mission": "find cup"
  },
  "action": {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "N"},
  "outcome": "success",
  "lesson": "Going north from the first hallway led to a second hallway with more rooms.",
  "times_observed": 4,
  "last_seen": "2026-11-28",
  "tags": ["hallway", "route"]
}
```

**In plain words:** "In house A, I was in a hallway with a plant, looking for a cup. I went north and it worked. I've seen this 4 times."

**How we use each part:**

| Field | Used for |
|---|---|
| `situation` | Scoring how similar it is to now: room 0.4, objects 0.4, mission 0.2 |
| `action` and `outcome` | Comparing with today: "north worked" against "north is locked" |
| `id` and `environment` | Saying exactly where a claim came from |
| `times_observed` | Breaking ties, and counting support for general lessons |
| `last_seen` | Breaking any ties that remain |
| `lesson` and `tags` | Finding details, such as which room was behind a door, or that a failure was a locked door |

## 2. `current_run_example.jsonl`: today's diary, run 1

It has 11 events. The robot starts in L0 and walks L0 → L1 → L3 → L5 → L4 → L7 → L4. This is step 4 (one line in the file, spread out here):

```json
{
  "step": 4,
  "location_id": "L1",
  "pose": {"x": 0.0, "y": 4.0, "heading": "N"},
  "observed": [{"label": "plant", "attributes": {"color": "green"}, "partially_visible": false}],
  "action": {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "N"},
  "outcome": {"status": "failed", "reason": "door_locked"},
  "arrived_at": "L1"
}
```

**In plain words:** "At step 4 I was in L1 and saw a green plant. I tried to go north, but the door was locked, so I'm still in L1."

**How we use each part:**

| Field | Used for |
|---|---|
| `step` | The source of each fact, such as `step:4` |
| `location_id` and `arrived_at` | Building the route and spotting jumps in the log |
| `observed` | Remembering objects, such as the red cup in L5 |
| `action` and `outcome` | Deciding whether a door is open or locked |
| `pose` | Not used; room IDs were enough |

When the action is `EXPLORE`, the outcome also has **glimpses**: what the robot saw through each doorway. Step 3 has:

```json
"glimpses": {"S": ["shoe_rack"], "E": ["counter", "fridge", "sink"], "W": ["sofa"], "N": []}
```

That's how memory can say "east looks like a kitchen" without the robot going in.

**Main use:** demos 2 to 5. It's loaded for the other demos that share this memory too, but they don't depend on it.

## 3. `current_run_door_changes.jsonl`: today's diary, run 2

The format is the same, with 9 events from a separate run. It focuses on **one door that keeps changing**, between L1 and L4:

| Step | What happened | Door |
|---|---|---|
| 2 | Went north from L1, **failed** | Locked |
| 6 | Went north from L1, reached L4 | Open |
| 8 | Went south from L4, reached L1 | Open (other side of the same door) |
| 9 | Went north from L1, **failed** | Locked |

**How we use it:** to check that memory says "locked **now**" while keeping the full history. This is demo 7.

## 4. `test_situations.json`: the exam questions

It has 6 questions. This is q3:

```json
{
  "id": "q3_conflict",
  "situation": {
    "location_type": "hallway",
    "visible": ["plant", "doorway"],
    "mission": "find cup"
  },
  "note": "Prior exp_001 says go north. The current-run example shows north from L1 failed (door_locked)."
}
```

The `situation` has the same shape as the one in an old lesson, which is what lets us compare them. The `note` is a hint for us, and our code never reads it.

| Question | What it checks | Where it's used |
|---|---|---|
| q1 | Finding dining room and cup lessons | Demo 1 |
| q2 | Noticing a kitchen through a doorway | Our tests only |
| q3 | Old advice against today's locked door | Demo 4 |
| q4 | Finding the "cup hidden behind a lamp" lesson | Our tests only |
| q5 | A garage: saying "nothing relevant" | Demo 6 |
| q6 | What do we know about the L1 door now? | Demo 7, which only passes in "L1" |

## How they fit together (demo 4)

1. **The diary** says north from L1 is locked (step 4).
2. **The question** (q3) says: I'm in a hallway with a plant, looking for a cup.
3. **The old notebook** gives `exp_001`: north worked in a similar hallway.
4. **Memory answers** with both, their sources, and a note that today's evidence is stronger here.

Tell me when you're ready, and I'll go through `memory.py` and `run_demos.py`.

## User (2026-12-29 17:26)

So, from what i understood:

1. the robots performs 2 actions, it goes to a location then it first EXPLORE then note what all it can see in glimpses, then in the next step it MOVE_TO_ADJACENT_LOCATION like N if that fails then to say W etc. (this is for the 2 files current_run_example.jsonl, current_run_door_changes.jsonl)
2. Now in prior_experiences.json it has the data about different scenarios and we use it and our current situation, score all the experiences and take the best few to make a decision (which we don't make that is for track 2).
3.  test_situations.json I am not too clear about this.

First clarify me on these 4 files only.

## Claude (2026-12-29 17:26)

You've got 1 and 2 mostly right, with a few details to fix.

## 1. The two diary files: mostly right

You're right that each step is one action, and that these two files only contain `EXPLORE` and `MOVE_TO_ADJACENT_LOCATION`. Your example is real too: in run 1, north failed at step 4, so the robot went west at step 5.

Two corrections:

**It doesn't always explore first.** Exploring is optional and costs a step. In run 1 it never explored L4 or L7. In run 2 it never explored L1, which is why memory says "L1 may have other exits".

**There are two kinds of "seeing":**

| | What it shows | When it's recorded |
|---|---|---|
| `observed` | Things **in the room it's in** | Every step |
| `glimpses` | Large things **in the next rooms**, seen through doorways | Only after `EXPLORE` |

So in L1, the plant is `observed`, and the fridge to the east is a `glimpse`.

## 2. `prior_experiences.json`: right

We score all 22 lessons against the current situation and keep the good matches. Choosing the next move is Track 2's job, as you said.

One addition: we don't always return something. If nothing scores at least 0.45, we return an **empty list**, which is better than giving bad advice.

## 3. `test_situations.json`: the questions we test memory with

The other files are what memory **knows**. This one is what we **ask** it.

Think of an open-book exam:
- **The books:** the old lessons and today's diary
- **The question paper:** `test_situations.json`
- **The student:** our memory code

Each entry describes a moment the robot could be in, and we check what memory says. This is q5:

```json
{
  "id": "q5_unknown",
  "situation": {"location_type": "garage", "visible": ["car"], "mission": "find cup"},
  "note": "Nothing relevant exists. A good system says so instead of returning random experiences."
}
```

1. **We ask:** "I'm in a garage, I see a car, and I'm looking for a cup. Any useful lessons?"
2. **Memory scores** all 22 lessons. None is about a garage or a car, so none reaches 0.45.
3. **Memory answers:** `[]`, meaning nothing relevant. That's correct.

Now compare q1: "I'm in a dining room, I see a table and a cup, and I'm looking for a cup next to a saucer." Here memory returns `exp_003`, about cups next to saucers on the dining table, with a score of 0.87.

The robot never went through these six situations as a run. They're made-up questions, and the file has **no answer key**, only a hint in some of the notes. That's why we had to decide what a good answer looks like.

## All four in one line each

| File | Role |
|---|---|
| `prior_experiences.json` | What we learned **before** |
| `current_run_example.jsonl` | What happened **today**, run 1 |
| `current_run_door_changes.jsonl` | What happened **today**, run 2 |
| `test_situations.json` | The **questions** we ask memory |

Is `test_situations.json` clear now? If so, tell me and I'll move on to `memory.py` and `run_demos.py`.

## User (2026-12-29 17:31)

Yes, continue
I'll explain memory.py and run_demos.py as they came in the starter

## Claude (2026-12-29 17:32)

`memory.py` is the **student**, and `run_demos.py` is the **examiner** that asks it 8 questions. This is how both looked before we changed anything.

# 1. `memory.py` as it came

It had two classes and one small helper.

## `Belief`: one remembered fact

```python
@dataclass
class Belief:
    fact: str                      # e.g. "door N of L1 is locked"
    location: str | None           # e.g. "L1"
    source: str                    # step number ("step:9") or experience id ("exp_001")
    observed_at: int | str         # step number, or a date for prior experiences
    confidence: float              # 0 to 1
    status: str = "known"          # known | unknown | inferred | contradicted
    kind: str = "observed"         # observed | inferred
    persistence: str = "temporary" # persistent or temporary
    supporting: list = field(default_factory=list)   # sources that agree
    counterexamples: list = field(default_factory=list)
```

An event says **what happened**; a belief says **what we now think is true**. Step 4 of run 1 becomes:

| Field | Value |
|---|---|
| `fact` | "door N of L1 is locked" |
| `location` | L1 |
| `source` | step:4 |
| `status` | known |
| `kind` | observed (it happened; we didn't guess) |
| `persistence` | temporary (doors can change) |

A `@dataclass` is just a short way to write a class that mainly holds data.

## `Memory`: the two notebooks

```python
class Memory:
    def __init__(self, prior_path):
        self.prior = json.loads(Path(prior_path).read_text())
        self.events = []      # current-run events, in order
        self.beliefs = []     # Belief objects, built from events and consolidation
```

- **`self.prior`:** the old notebook, all 22 lessons, loaded straight away
- **`self.events`:** today's diary, empty at first
- **`self.beliefs`:** what we currently think, also empty

**Already working:**

```python
    def add_event(self, event):
        self.events.append(event)
        self._update_beliefs(event)
```

This writes the event in the diary, then calls `_update_beliefs` to work out what it means. But that function was empty (`pass`), so memory **recorded everything and understood nothing**.

`save()` also worked, writing the events and beliefs to a file. So did the helper `load_events()`, which reads a `.jsonl` diary line by line.

**Not written yet:** `_update_beliefs`, plus seven functions that looked like this:

```python
    def failed_actions(self):
        raise NotImplementedError
```

`raise NotImplementedError` means "this isn't built yet", and it stops the function with an error.

# 2. `run_demos.py`: we never changed this

**Step 1: build the first memory** and feed it run 1, one event at a time:

```python
mem = Memory(DATA / "prior_experiences.json")
for ev in load_events(DATA / "current_run_example.jsonl"):
    mem.add_event(ev)
```

**Step 2: ask the questions.** Each demo calls one of our functions:

```python
run_demo("1_retrieve", lambda: mem.retrieve(situations["q1_retrieve"]["situation"]), situations["q1_retrieve"])
```

The three parts are the demo's name, the function to run, and the input to save with the result.

| Demo | What it asks |
|---|---|
| 1 | Which old lessons fit q1? |
| 2 | Add a new event (step 12), then read it back |
| 3 | What failed? |
| 4 | What do you know in L1, given q3? |
| 5 | Where did we start, and what route did we take? |
| 6 | Which old lessons fit the garage (q5)? |
| 7 | What do you know about L1, in run 2? |
| 8 | Which general lessons can you form? |

**Step 3: a second memory for demo 7.** It creates `mem2` and feeds it run 2, so the two runs never mix.

**Step 4: save each answer** to `outputs/demo_<name>.json`, with one of three statuses:

| Status | Meaning |
|---|---|
| `ok` | The function ran without an error |
| `not_implemented` | It isn't built yet |
| `error` | It crashed |

**`ok` doesn't mean the answer is right**, only that nothing crashed. That's why we also read the outputs and wrote our own 54 tests.

## One catch: the demos share a memory

Demos 1–6 and 8 all use the same `mem`, so demo 2's new event stays there for the later ones. That event puts the robot in L1, but the diary ended in L4, with no move between them. That unexplained jump shows up in demo 5, and we had to decide how to handle it.

That's the whole starter pack. Next is **step 2**: your first prompt, the traps we found in the data, and the plan we made.

Is this clear, and shall I go on to step 2?

## User (2026-12-29 17:36)

understood nothing.

## Claude (2026-12-29 17:37)

That was too much code at once, sorry. Let's forget the code and start with one idea.

## Imagine a friend with a notebook

You send your friend into a house to look for a cup. They phone you after every step, and you write down what they say.

**Friend:** "I'm in room L1. I tried the north door. It's locked."

You do two things:

1. **Write down what happened:** "Step 4: tried north in L1, locked."
2. **Update what you believe:** "The north door of L1 is locked."

Later, your friend asks: **"What do you know about L1?"** You check your notes and answer: "The north door is locked. You tried it at step 4."

**`memory.py` is you, with the notebook.** It does three jobs:

| Job | In the story |
|---|---|
| **Write** | Note down what happened |
| **Understand** | Work out what is true now |
| **Answer** | Reply when asked |

In the starter pack, only **Write** worked. It could note things down, but it couldn't understand them or answer questions. **Building those two was our task.**

## So what is `run_demos.py`?

It's a **teacher testing you**. It does this:

1. Reads the friend's phone calls to you, one by one (the diary file).
2. Asks you 8 questions, such as "What failed?" or "What do you know about L1?"
3. Saves your answers in the `outputs` folder.

At the start, the answer to all 8 was "I haven't learned this yet". Now all 8 get an answer.

## Putting it together

> **Diary file** → read to → **`memory.py`** → answers questions from → **`run_demos.py`** → saved in **`outputs`**

That's all you need for now. We can look at the code later, one small piece at a time.

Does the notebook story make sense, or which part is still unclear?

## User (2026-12-29 17:39)

understood so, where are we writing this all to ?

## Claude (2026-12-29 17:39)

**In the computer's temporary memory (RAM), while the program is running.** It doesn't go into a file.

`memory.py` keeps three lists, like three pages of the notebook:

| Page | Name in the code | What's on it | Example |
|---|---|---|---|
| 1 | `prior` | Old lessons, read from a file at the start | "North worked in house A" |
| 2 | `events` | What happened today | "Step 4: tried north in L1, locked" |
| 3 | `beliefs` | What we think is true now | "The north door of L1 is locked" |

When your friend phones, the event goes on page 2, and page 3 is updated.

## What happens when the program ends?

**All three pages disappear.** That's fine here, because the diary files are still on disk. Each time you run `run_demos.py`, it reads them again and refills the pages from the start.

**What does stay on disk** is the answers. `run_demos.py` writes each one to a file in `round1/track1_memory/outputs/`, such as `demo_3_failed_actions.json`.

> Diary file (disk) → pages 2 and 3 (temporary) → answers in `outputs` (disk)

## Can we keep the notebook itself?

Partly. The starter came with a `save()` function that writes pages 2 and 3 to a file, but the demos never use it. There's also no `load()` to read that file back in. We left that out because it's only needed for Round 2, where the robot may need to remember things between runs.

Does that answer it? If so, next I'll show how one phone call, step 4, gets onto pages 2 and 3.

## User (2026-12-29 17:42)

just to clarify run_demos.py uses test_situations.jsonl ?

## Claude (2026-12-29 17:42)

Yes, but the file is `test_situations.json`, not `.jsonl`: it's one block of data, not one record per line.

`run_demos.py` uses three kinds of files:

| File | What it does with it |
|---|---|
| The two diary `.jsonl` files | Reads the events to memory, one by one |
| `test_situations.json` | Takes some of its **questions** from here |
| `prior_experiences.json` | Tells memory where it is, and memory loads it |

**Only some of the 8 demos use `test_situations.json`:**

| Demo | Question it uses |
|---|---|
| 1 | q1 (dining room) |
| 4 | q3 (north door conflict) |
| 6 | q5 (garage) |
| 7 | q6, but only as a label; it really just asks "What do you know about L1?" |
| 2, 3, 5, 8 | None. They ask directly, such as "What failed?" |

**q2 and q4 are never used by `run_demos.py`.** We check those in our own tests instead.

Shall I show how step 4 gets onto pages 2 and 3 next?

## User (2026-12-29 17:42)

Perfect, now i have understood the starter code completely proceed to the next commit.

## Claude (2026-12-29 17:43)

The first commit was the starter pack plus our setup files. The next one is **`2db7931`: "Build current-run memory: doors, objects and route"**. It taught memory to **understand today's diary**. Old lessons come in the commit after this.

## 1. How one phone call is handled

Your friend says: "Step 4: I'm in L1, I see a green plant, I tried north, it's locked." Memory now does four things:

1. **Checks for a jump:** were they already in L1? Yes, so all is fine.
2. **Updates objects:** "green plant is in L1".
3. **Updates the door:** "door N of L1 is locked".
4. **Updates the position:** the move failed, so they're still in L1.

## 2. When a door changes

This is the most important part. In run 2, memory builds up this list for the north door:

| Belief | Seen at | Replaced by |
|---|---|---|
| Locked | step 2 | step 6 |
| Open | steps 6 and 8 | step 9 |
| **Locked** | step 9 | nothing, so it's **current** |

Old beliefs are never deleted, only marked as replaced.

## 3. The six choices you made

| Question | Your choice |
|---|---|
| Are both sides of a door one door? | Yes, once the robot has walked through it |
| What if a door changes? | Add a new belief and keep the old one |
| Does confidence fade with time? | No, it stays at 0.95 |
| What if the diary jumps between rooms? | Record a gap; don't invent a move |
| Does `RETURN` prove a door is open? | No, because the simulator lets it pass locked doors |
| What if an object isn't there any more? | "Not sure" (0.5), rather than "gone" |

## 4. The questions it could now answer

| Function | Answer for run 1 |
|---|---|
| `visited` | L0, L1, L3, L5, L4, L7 |
| `last_seen_at("L5")` | Step 9: red cup and dining table |
| `failed_actions` | Step 4, L1, north, door locked |
| `get_start_information` | Started in L0, with route L0 → L1 → L3 → L5 → L4 → L7 → L4 |
| `door_state` (our own addition) | A door's current state and full history |

This made **demos 2, 3 and 5** work.

## 5. The 14 tests we added

They're in `tests/test_current_run.py`:

| Topic | Tests | What they check |
|---|---|---|
| Doors | 5 | The history above, both sides agreeing, a door locked from both sides, one that changes three times, and an untried door being "unknown" |
| Confidence | 1 | It doesn't fade |
| Route and gaps | 3 | Only real moves count, and jumps become gaps |
| `RETURN` | 1 | It moves the robot but doesn't "open" doors |
| Objects | 2 | A missing cup becomes "not sure", and a blue cup isn't the red cup |
| Simple questions | 2 | Failed actions, visited rooms and last seen |

We then **broke the code on purpose in six ways**, and at least one test failed each time. That showed the tests really do catch mistakes.

The same commit also added `DECISIONS.md`, with these six choices and the reasons for them, and `DEVLOG.md`.

Is there any part you'd like explained more, or shall I go on to the next commit, finding useful old lessons?

## User (2026-12-29 17:45)

Next commit
I'll explain how old lessons are scored, and the tests we added for it

## Claude (2026-12-29 17:45)

This commit is **`ab0e29d`: "Add retrieval of prior experiences"**. It taught memory to find useful pages in the **old notebook**.

## 1. The idea

Your friend says: "I'm in a dining room. I see a table and a cup. I'm looking for a cup next to a saucer." (This is q1.)

Memory gives each of the 22 old lessons a score from 0 to 1, based on three clues:

| Clue | Most it can add |
|---|---|
| Same kind of **room**? | 0.4 |
| Same **objects**? | 0.4 |
| Same **mission**? | 0.2 |

Mission counts least because 11 of the 22 lessons have the same one, "find cup", so matching it tells us little.

## 2. One score worked out

**q1 against `exp_003`**, where the robot saw a table, cup and saucer in a dining room:

| Clue | Comparison | Score |
|---|---|---|
| Room | Both are dining rooms | 0.40 |
| Objects | 2 of 3 match (no saucer in q1) | 0.27 |
| Mission | The same | 0.20 |
| **Total** | | **0.87** |

## 3. Which lessons are returned

- **Below 0.45:** dropped. One clue alone gives at most 0.40, so **one clue is never enough**.
- **The rest:** sorted best first, and the top 3 are returned.
- **Nothing left:** returns an empty list, as with the garage (q5).

## 4. The choices you made

| Question | Your choice |
|---|---|
| Count shared words, or score out of 1? | Score out of 1 |
| Should rare objects count more? | No, it hardly changed any ranking |
| Do similar words match? | Yes: mug = cup, corridor = hallway |
| Do things seen through a doorway count? | Yes, so a fridge next door brings up the kitchen warning |
| What's the cutoff? | 0.45 |
| What about lessons marked "any" room or mission? | They match every room or mission |
| Who wins a tie? | The one seen most often, then the newest |

This made **demos 1 and 6** work.

## 5. The 14 tests we added

13 are in a new file, `tests/test_retrieval.py`:

| Topic | Tests | What they check |
|---|---|---|
| Best match | 4 | q1 → `exp_003`, q2 → `exp_022`, q3 → `exp_001`, q4 → `exp_008` |
| The sum | 1 | The 0.87 above |
| Nothing relevant | 2 | An empty answer for the garage, even with a cup in it |
| Cutoff | 1 | One clue can't reach 0.45 |
| Word and "any" matching | 2 | Corridor matches hallway, and "any room" lessons can be found |
| Order and number | 2 | Ties are settled correctly, and we can ask for every match |
| Missing details | 1 | No crash when the room or mission isn't given |

The last one, in `test_current_run.py`, checks that a red cup later called a "mug" is still the same object. That brought the total to **28 tests**. We also broke the code in seven ways, and the tests caught every one.

## 6. The small commit after it

**`0888862`** only corrected two sentences in the notes. No code changed.

Is the scoring clear, or shall I go on to the next commit, where memory compares the old notebook with today?

## User (2026-12-29 17:47)

Next commit
I'll explain how memory compares old lessons with today, and its tests

## Claude (2026-12-29 17:47)

This commit is **`6e8c527`: "Add get_context: compare prior lessons with this run"**. It puts the **two notebooks side by side**.

## 1. The idea

Your friend asks: "I'm in L1, a hallway, looking for a cup. What should I know?" Memory replies with four lists:

| List | What it means | Example in L1 |
|---|---|---|
| `prior` | Old lessons that fit | "North worked in house A" |
| `current_run` | What we know from today | "North is locked, step 4" |
| `conflicts` | Where the two disagree | Those two together |
| `unknowns` | What we don't know | "East door never tried" |

Memory doesn't say where to go. That's Track 2's job.

## 2. How it compares

Each old lesson that fits gets a label:

| Old lesson | Today | Label |
|---|---|---|
| `exp_001`: north was open | North is locked | **differs** |
| `exp_009`: north was locked | North is locked | **agrees** |
| `exp_017`: east led to a sunroom | East never tried | **untested** |

It compares **doors** and also **rooms**. `exp_007` says east is the living room, but today the robot saw a fridge and sink there, so it's probably a kitchen. That's a **guess**, so it's marked `inferred`, not `known`.

This matters because following `exp_007` could take the robot into the forbidden kitchen.

## 3. The choices you made

| Question | Your choice |
|---|---|
| What counts as a conflict? | Doors and rooms |
| Is the old lesson marked wrong? | No, it just doesn't fit this house |
| Do we also show agreement? | Yes: agrees, differs or untested |
| How much of today do we return? | This room, plus objects the mission names, such as the red cup in L5 |
| Do we use what we remember about the room? | Yes, such as doorways seen earlier |
| What if we aren't told the room type? | Don't guess; say it's missing |
| What goes in unknowns? | Untried doors, exits never looked for, missing details |

This made **demos 4 and 7** work.

## 4. The 16 tests we added

They're in `tests/test_context.py`:

| Topic | Tests | What they check |
|---|---|---|
| Conflicts | 2 | Both sources are named, and room conflicts are marked as guesses |
| Asking is safe | 1 | Asking a question doesn't change memory |
| Labels | 3 | The labels are right, and lessons that don't apply aren't compared |
| Today's facts | 2 | Only this room, plus the red cup when the mission mentions a cup |
| Remembering | 2 | Earlier views are used, but a fresh view wins |
| The L1 door | 2 | Locked now, with its full history |
| Unknowns and formats | 4 | Untried doors are listed, and different input formats work |

That brought the total to **44 tests**.

## 5. A mistake the tests missed

We broke the code in nine ways, and the tests caught only eight. The one they missed treated **every old failure as a locked door**. But `exp_012` failed because of a misread sign. We added a test for it, included in the 16 above.

## 6. A gap we found

The simulator never tells memory the **room type or mission**. When we tried a simulator-style view, no old lessons came up. The next small commit, **`104cc59`**, only adds a note to come back to this.

Is this clear, or shall I go on to the last commit, where memory forms general lessons?

## User (2026-12-29 17:50)

Next commit
I'll explain how general lessons are formed, and the tests for them

## Claude (2026-12-29 17:50)

This is the last commit so far: **`1a9d80b`: "Add consolidate: three lessons from prior experiences"**. It turns repeated experiences into **general lessons**.

## 1. The idea

If a friend sees a fridge through a door several times, and it's always a kitchen, they learn: "a fridge usually means a kitchen." Memory does the same, but carefully.

## 2. How a lesson is formed

1. **We write the idea**, such as "a fridge or stove usually means a kitchen".
2. **Memory checks all 22 old lessons.** Each one supports it, goes against it, or says nothing about it.
3. **It adds up how often each was seen.** An idea needs at least 3 sightings in support.
4. **It works out the confidence:** `(for + 1) / (for + against + 2)`

For the kitchen idea, that's 7 for and 0 against: `(7 + 1) / (7 + 0 + 2) = 0.89`.

With no evidence, the formula gives 0.5 ("don't know"). It never reaches 1, so memory is never 100% sure.

## 3. The three lessons

| Lesson | For / against | Confidence |
|---|---|---|
| A fridge or stove usually means a kitchen | 7 / 0 | 0.89 |
| A cup next to a saucer is usually in the dining room | 7 / 2 | 0.73 |
| Closets and storage rooms are usually not worth exploring | 4 / 0 | 0.83 |

**The second lesson has a weakness:** all its support is from house A, and both counterexamples are from house B. Memory says so in a note.

## 4. The choices you made

| Question | Your choice |
|---|---|
| Find lessons automatically? | No, we write the ideas. Automatic counting said "fridge means **hallway**", because the robot was standing in one |
| How many lessons? | Three |
| Count experiences or sightings? | Sightings |
| How is confidence worked out? | The formula above |
| What if all support is from one house? | Say so, but don't lower the score |
| Does today's run count as support? | No, because "kitchen" today is only a guess |
| Lessons about north doors? | No, north means nothing in another house |

This made **demo 8** work, so all 8 now run.

## 5. The 10 tests we added

They're in `tests/test_consolidate.py`:

| Topic | Tests | What they check |
|---|---|---|
| The three lessons | 3 | The right sources and confidence |
| What shouldn't happen | 2 | No door lessons, and a fridge seen from a hallway doesn't count against "kitchen" |
| Weak evidence | 3 | Counterexamples lower confidence, too little support gives no lesson, and one-house support is pointed out |
| Safe to run | 2 | Running it twice makes no duplicates, and today's facts stay unchanged |

That brought the total to **54 tests**. We broke the code in eight ways, and the tests caught them all.

## The whole story

| Commit | What memory learned to do |
|---|---|
| `f166670` | Nothing yet: the starter pack and our setup |
| `2db7931` | Understand today |
| `ab0e29d` | Find useful old lessons |
| `6e8c527` | Compare old with today |
| `1a9d80b` | Form general lessons |

That's all the code. Still missing are your own test scenarios, the results and ablation, three failure cases, the write-up, `AI_USE.md`, your own README, the chat logs, the video and the GitHub upload.

What we do next depends on the deadline, which was the 28th. Have you been given extra time, or do you still need to ask the organisers?

## User (2026-12-29 17:53)

Thanks for the recap, can you tell me percentage wise how much is complete and what all is still left to do.

## Claude (2026-12-29 17:53)

**Roughly 55% complete.** That's my own estimate, not an official score: the code is finished, but most of what proves and presents it isn't.

| Part | Done | What's there |
|---|---|---|
| **Memory code** | 100% | All 8 functions work |
| **Required demos** | 100% | All 8 run |
| **Testing and evidence** | About 25% | 54 tests, but no measured results yet |
| **Documents** | About 40% | Decisions, setup notes and the first dev log entry |
| **Chat logs and video** | 0% | Nothing yet |
| **GitHub and submission** | 0% | 7 commits, only on your laptop |

## What's left

**Testing and evidence**
- [ ] Your own test scenarios, where **you** decide the right answers
- [ ] A script that measures results, such as how often the right lesson is found
- [ ] Ablation: switch off one feature and compare the numbers
- [ ] Three failure cases, written up (we already have good candidates)

**Documents**
- [ ] Write-up of about two pages
- [ ] `AI_USE.md`
- [ ] Your own `README.md` (it's still the kit's)
- [ ] New dev log entries for the days you work
- [ ] Your editor's name in `agent/SETUP.md`

**Only you can do**
- [ ] Record the 5–10 minute screen video
- [ ] Write or rewrite one part of the code yourself, because `AI_USE.md` asks about it

**Submission**
- [ ] Export our chats to `agent/logs/`, with personal details removed
- [ ] Check your GitHub `noreply` address, then push
- [ ] Test it from a fresh clone, then fill in the form

**Optional:** fixing the room type gap (or just reporting it as a limitation), `load()` for Round 2, and the weight plot.

## What to do first

1. **Message the organisers**, if you haven't already. The deadline was the 28th, so ask whether they'll accept a late submission.
2. **Start the screen recording** before we do any more work, so there's something to show.
3. **Do the results script and ablation next**, because the write-up needs those numbers.

I can do most of the remaining testing and document work with you. The video, the right answers for your scenarios and the part you write yourself have to come from you.

Shall I start on the results script and ablation?

## User (2026-12-29 17:55)

tell me in what order you recommend we proceed ?

## Claude (2026-12-29 17:55)

I'd go in this order, because each step feeds the next:

| # | Step | Who | Why here |
|---|---|---|---|
| 1 | **Message the organisers** about a late submission | You | Their answer decides how much time we have |
| 2 | **Start screen recording** | You | It has to capture us working, so it can't be left to the end |
| 3 | **Push to a private GitHub repo** | Both | Your work is only on your laptop; check your `noreply` address first |
| 4 | **Rewrite one function yourself** | You | Any code change should come before we measure. I suggest `score`: it's short, important, and the tests will tell you if it's right |
| 5 | **Write 8–10 test scenarios** | Both | I draft the situations, and you fill in the right answers **before** we run them |
| 6 | **Results script** | Me | Needs your answers from step 5 |
| 7 | **Ablation** | Me | Runs the same script with one feature switched off |
| 8 | **Three failure cases** | Both | Steps 5–7 may show better ones than we have now |
| 9 | **Write-up, `AI_USE.md`, README, setup notes** | Both | Needs the numbers and failures. I draft, and you check you can explain it all |
| 10 | **Edit and upload the video** | You | The README needs its link |
| 11 | **Export the chat logs** | Both | Done late so they include everything, with personal details removed |
| 12 | **Final push, fresh-clone test, then the form** | Both | Make sure the reviewers can open the repo |

We'd also commit after each step and add a dev log entry each day you work.

**One change from my last message:** I said to do the results script first, but your scenarios should come before it. If you see the results first, it's hard to choose the right answers fairly.

**If time is very short,** don't skip any of the required items. Make them smaller instead: 5–6 scenarios, one ablation and a shorter video. Leave out the room type fix, `load()` and the weight plot, and report the room type gap as one of your three failures.

Steps 1 and 2 are yours and can start now. While you do those, shall I draft the scenarios for step 5, with the answers left blank?
