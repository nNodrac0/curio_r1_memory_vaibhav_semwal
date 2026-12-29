# Side chat: development checklist

Exported from Claude Code. Times are IST. Messages, tool calls and tool results are complete and unedited, except that private details are replaced with `[REDACTED]`. Left out: the app's internal records and reminders, the model's hidden reasoning, and image files. This chat began as a copy of the main session, so only its own part is shown.

## User (2026-12-26 22:52)

tell me all the functions and code we need to write in a chronological order and give that as a checklist.

## Claude (2026-12-26 22:52)

Here's the build order. Everything is in `round1/track1_memory/starter/memory.py` unless noted. Items marked *(helper)* are my suggestions; the rest are in the starter or the brief.

**Part 1: Today's notebook (current run)**
- [ ] `Belief`: add fields for which door it's about and which step replaced it
- [ ] `_door_key()` *(helper)*: treat both sides of a door as one door
- [ ] `_update_beliefs(event)`: turn each event into beliefs, and mark old ones as replaced
- [ ] `visited()`: rooms the robot has been in
- [ ] `last_seen_at(location_id)`: what was last seen in a room, and when
- [ ] `failed_actions()`: what failed, where, when and why → **demo 3**, and **demo 2** should now work too
- [ ] `get_start_information()`: start room and route, from successful moves only → **demo 5**

`add_event()` is already written; it just calls `_update_beliefs()`.

**Part 2: Old notebook (past experiences)**
- [ ] `_normalise()` *(helper)*: treat "mug" as "cup" and "corridor" as "hallway"
- [ ] `_score()` *(helper)*: compare room, objects and mission
- [ ] `retrieve(situation, k=3)`: rank matches and drop weak ones → **demos 1 and 6**

**Part 3: Compare the two notebooks**
- [ ] `_read_observation()` *(helper)*: handle the different exit and glimpse formats
- [ ] `_find_conflicts()` *(helper)*: pair an old lesson with today's evidence against it
- [ ] `_find_unknowns()` *(helper)*: list exits not tried yet
- [ ] `get_context(current_observation)`: return prior, current run, conflicts and unknowns → **demos 4 and 7**

**Part 4: General lessons**
- [ ] `_confidence()` *(helper)*: more support raises it, counterexamples lower it
- [ ] `consolidate(min_support=3)`: turn repeated evidence into cautious lessons → **demo 8**

**Part 5: Save and reload**
- [ ] `save(path)`: already written; check that it covers any new fields
- [ ] `load(path)`: missing from the starter; optional now, useful for Round 2

**Part 6: Prove it works** (in a new `tests/` folder)
- [ ] Your own scenarios, with the right answers written first
- [ ] A test file that checks them
- [ ] A metrics script that calculates your numbers
- [ ] An on/off switch for one feature, such as the retrieval threshold, for the ablation
- [ ] Run all 8 demos and check that the output is correct, not just marked `ok`

Write the tests for each part as you finish it, rather than leaving them all for Part 6. For the part you write yourself, `_score()` or `_confidence()` would be a good choice: both are short, and you'll need to explain them.

## User (2026-12-27 00:01)

mark what all is done till now.

## Claude (2026-12-27 00:01)

The original session may have moved on since the fork, so I'll check the actual files.

### Tool call: Bash (2026-12-27 00:01)

```
command: cd "/d/College/Winter 2nd year/Curio Task/Curio_Recruitment_Kit"; git log --format='%h %ad %s' --date=iso | head -30; echo "--- status"; git status --short | grep -v '^A ' ; echo "--- files"; ls -la round1/track1_memory round1/track1_memory/{starter,tests,outputs} tests agent/logs 2>/dev/null; echo "--- memory.py"; cat round1/track1_memory/starter/memory.py; echo "--- docs"; cat DEVLOG.md DECISIONS.md
description: Check commits, files, memory code and logs
```

### Tool result: Bash

```
<persisted-output>
Output too large (37.6KB). Full output saved to: C:\Users\[REDACTED]\.claude\projects\D--College-Winter-2nd-year-Curio-Task\6e8e08b1-fdf8-48c9-8890-33781ab0572f\tool-results\bw2epzbdi.txt

Preview (first 2KB):
1a9d80b 2026-12-26 23:57:47 +0530 Add consolidate: three lessons from prior experiences
104cc59 2026-12-26 23:49:59 +0530 Note the room type gap to revisit
6e8c527 2026-12-26 23:44:06 +0530 Add get_context: compare prior lessons with this run
0888862 2026-12-26 23:28:16 +0530 Correct two notes in the decision and dev logs
ab0e29d 2026-12-26 23:28:09 +0530 Add retrieval of prior experiences
2db7931 2026-12-26 23:11:51 +0530 Build current-run memory: doors, objects and route
f166670 2026-12-26 23:11:51 +0530 Add Curio kit and project setup
--- status
--- files
agent/logs:
total 1
drwxr-xr-x 1 [REDACTED] 197609   0 Dec 26 20:30 .
drwxr-xr-x 1 [REDACTED] 197609   0 Dec 26 22:45 ..
-rw-r--r-- 1 [REDACTED] 197609 135 Dec 26 20:30 README.md

round1/track1_memory:
total 32
drwxr-xr-x 1 [REDACTED] 197609     0 Dec 26 23:05 .
drwxr-xr-x 1 [REDACTED] 197609     0 Dec 26 20:30 ..
drwxr-xr-x 1 [REDACTED] 197609     0 Dec 26 23:05 .pytest_cache
-rw-r--r-- 1 [REDACTED] 197609  2613 Dec 26 20:30 current_run_door_changes.jsonl
-rw-r--r-- 1 [REDACTED] 197609  3378 Dec 26 20:30 current_run_example.jsonl
drwxr-xr-x 1 [REDACTED] 197609     0 Dec 26 23:05 outputs
-rw-r--r-- 1 [REDACTED] 197609 11357 Dec 26 20:30 prior_experiences.json
drwxr-xr-x 1 [REDACTED] 197609     0 Dec 26 20:30 starter
-rw-r--r-- 1 [REDACTED] 197609  1588 Dec 26 20:30 test_situations.json
drwxr-xr-x 1 [REDACTED] 197609     0 Dec 26 23:57 tests

round1/track1_memory/outputs:
total 39
drwxr-xr-x 1 [REDACTED] 197609    0 Dec 26 23:05 .
drwxr-xr-x 1 [REDACTED] 197609    0 Dec 26 23:05 ..
-rw-r--r-- 1 [REDACTED] 197609 2395 Dec 26 23:57 demo_1_retrieve.json
-rw-r--r-- 1 [REDACTED] 197609  651 Dec 26 23:57 demo_2_add_observation.json
-rw-r--r-- 1 [REDACTED] 197609  351 Dec 26 23:57 demo_3_failed_actions.json
-rw-r--r-- 1 [REDACTED] 197609 9382 Dec 26 23:57 demo_4_conflict.json
-rw-r--r-- 1 [REDACTED] 197609 1209 Dec 26 23:57 demo_5_start_and_route.json
-rw-r--r-- 1 [REDACTED] 197609  371 Dec 26 23:57 demo_6_nothing_relevant.json
-rw-r--r-- 1 [REDACTED] 197609 3566 Dec 26 23:57 demo_7_door_now.json
...
</persisted-output>
```

## Claude (2026-12-27 00:01)

A lot has been built. I'll read the code itself and run the tests before ticking anything.

### Tool call: Bash (2026-12-27 00:01)

```
command: cd "/d/College/Winter 2nd year/Curio Task/Curio_Recruitment_Kit"; cat round1/track1_memory/starter/memory.py | head -c 29000
description: Read the current memory code
```

### Tool call: Bash (2026-12-27 00:02)

```
command: cd "/d/College/Winter 2nd year/Curio Task/Curio_Recruitment_Kit"; ls round1/track1_memory/tests; grep -n "def test_" -r round1/track1_memory/tests; cd round1/track1_memory; ../../.venv/Scripts/python -B -m pytest -q -p no:cacheprovider 2>&1 | tail -8; grep -H '"status": "\(ok\|error\|not_implemented\)"' outputs/*.json; git remote -v; ls ../..
description: Run the tests and check demo statuses
```

### Tool call: Bash (2026-12-27 00:02)

```
command: cd "/d/College/Winter 2nd year/Curio Task/Curio_Recruitment_Kit"; cat DEVLOG.md DECISIONS.md; cd round1/track1_memory/outputs; cat demo_2*.json demo_3*.json demo_5*.json demo_6*.json demo_8*.json
description: Read the logs and demo outputs
```

### Tool call: Bash (2026-12-27 00:02)

```
command: cd "/d/College/Winter 2nd year/Curio Task/Curio_Recruitment_Kit/round1/track1_memory/outputs"; cat demo_1*.json demo_4*.json demo_7*.json
description: Read the retrieval and context demo outputs
```

### Tool result: Bash

```
"""Track 1 starter. Loading, storage and the interface are done. The thinking is yours.

Replace every `raise NotImplementedError`. You may change anything, as long as the three
Round 2 functions (add_event, get_context, get_start_information) keep their inputs and outputs.
"""
import json
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path

OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}
OBSERVED_CONFIDENCE = 0.95   # we saw it happen; fixed until new evidence arrives
UNSURE_CONFIDENCE = 0.5      # evidence for and against, so we can't tell

# Retrieval. Weights chosen by reasoning (see DECISIONS.md), not learned from the data.
WEIGHTS = {"room": 0.4, "objects": 0.4, "mission": 0.2}
CUTOFF = 0.45                # above any single clue, so one clue is never enough
SAME_WORD = {"mug": "cup", "corridor": "hallway"}
FILLER = {"a", "and", "any", "do", "enter", "find", "next", "not", "of", "the", "to"}

# Objects that suggest a room type. Written by hand, so a room guessed this way is "inferred".
ROOM_CUES = {"fridge": "kitchen", "stove": "kitchen", "sink": "kitchen",
             "sofa": "living_room", "tv": "living_room", "dining_table": "dining_room",
             "desk": "study", "bookshelf": "study"}


def same_word(word):
    return SAME_WORD.get(word, word)


def overlap(a, b):
    """Shared items divided by all items: 1.0 means identical sets, 0.0 means nothing in common."""
    return len(a & b) / len(a | b) if a | b else 0.0


def objects_in(situation):
    """Objects in the room plus anything seen through its doorways."""
    seen = list(situation.get("visible", []))
    for through_door in situation.get("glimpses", {}).values():
        seen += through_door
    return {same_word(obj) for obj in seen}


def guess_room(objects):
    """The room type these objects suggest, or None if they suggest nothing or disagree."""
    rooms = {ROOM_CUES[obj] for obj in objects if obj in ROOM_CUES}
    return rooms.pop() if len(rooms) == 1 else None


def mission_words(mission):
    return {same_word(w) for w in re.findall(r"\w+", mission.lower())} - FILLER


# Lesson ideas. Each check looks at one past experience and answers:
# True = supports the lesson, False = counterexample, None = says nothing about it.
def fridge_means_kitchen(exp):
    situation = exp["situation"]
    if not {"fridge", "stove"} & set(situation["visible"]):
        return None
    if situation["location_type"] == "kitchen" or "kitchen" in exp["tags"]:
        return True
    # from a hallway the fridge is in some room next door, and we aren't told which
    return None if same_word(situation["location_type"]) == "hallway" else False


def cup_and_saucer_in_dining_room(exp):
    objects = objects_in(exp["situation"])
    text = exp["lesson"].lower()
    together = {"cup", "saucer"} <= objects or "next to a saucer" in text or "cup and saucer" in text
    return exp["situation"]["location_type"] == "dining_room" if together else None


def storage_not_worth_exploring(exp):
    if exp["situation"]["location_type"] not in ("closet", "storage"):
        return None
    return exp["outcome"] == "failure"


LESSONS = {
    "A fridge or stove usually means a kitchen.": fridge_means_kitchen,
    "A cup next to a saucer is usually in the dining room.": cup_and_saucer_in_dining_room,
    "Closets and storage rooms are usually not worth exploring.": storage_not_worth_exploring,
}


@dataclass
class Belief:
    """One remembered fact, with where it came from (provenance)."""
    fact: str                      # e.g. "door N of L1 is locked"
    location: str | None           # e.g. "L1"
    source: str                    # step number ("step:9") or experience id ("exp_001")
    observed_at: int | str         # step number, or a date for prior experiences
    confidence: float              # 0 to 1
    status: str = "known"          # known | unknown | inferred | contradicted
    kind: str = "observed"         # observed | inferred
    persistence: str = "temporary" # persistent (e.g. "kitchens have fridges") | temporary (e.g. "door locked now")
    supporting: list = field(default_factory=list)   # sources that agree
    counterexamples: list = field(default_factory=list)
    # Added to the starter's fields:
    subject: dict = field(default_factory=dict)      # what the fact is about, for lookups
    value: str = ""                # doors: open | locked | no_doorway. objects: present
    last_confirmed: int | None = None                # latest step that agreed with this belief
    superseded_by: str | None = None                 # source that replaced it, e.g. "step:9"


class Memory:
    def __init__(self, prior_path):
        self.prior = json.loads(Path(prior_path).read_text())
        self.events = []      # current-run events, in order
        self.beliefs = []     # Belief objects, built from events and consolidation
        self.door_links = {}  # (room, direction) -> the same door seen from the other room
        self.glimpses = {}    # room -> {"step": n, "doors": {direction: [objects seen]}}
        self.start = None
        self.current_room = None
        self.moves = []       # every real room-to-room move
        self.route = []       # rooms walked from the start, up to the first gap
        self.gaps = []        # places where the log jumps between rooms

    # ------------------------------------------------------------ prior layer
    def score(self, situation, experience):
        """How well a past experience fits, from 0 to 1, with the parts that make it up."""
        past = experience["situation"]
        room, past_room = situation.get("location_type"), past["location_type"]
        match = {
            "room": float(past_room == "any" or
                          (room is not None and same_word(room) == same_word(past_room))),
            "objects": overlap(objects_in(situation), objects_in(past)),
            "mission": 1.0 if past["mission"] == "any" else
                       overlap(mission_words(situation.get("mission", "")), mission_words(past["mission"])),
        }
        parts = {name: round(WEIGHTS[name] * match[name], 3) for name in WEIGHTS}
        return round(sum(parts.values()), 3), parts

    def retrieve(self, situation, k=3):
        """Return up to k relevant prior experiences as [(experience, score), ...], best first.
        Returns [] when nothing reaches the cutoff. k=None returns every match."""
        scored = [(exp, self.score(situation, exp)[0]) for exp in self.prior]
        matches = [(exp, score) for exp, score in scored if score >= CUTOFF]
        # ties: seen most often first, then most recent
        matches.sort(key=lambda m: (m[1], m[0]["times_observed"], m[0]["last_seen"]), reverse=True)
        return matches[:k]

    # ------------------------------------------------------- current-run layer
    def add_event(self, event):
        self.events.append(event)
        self._update_beliefs(event)

    def _update_beliefs(self, event):
        """Turn one event into beliefs. `observed` was seen in location_id, before the action."""
        self._check_for_gap(event)
        if "observed" in event:
            self._update_objects(event["location_id"], event["observed"], event["step"])
        if "glimpses" in event["outcome"]:
            self.glimpses[event["location_id"]] = {"step": event["step"],
                                                   "doors": event["outcome"]["glimpses"]}
        self._update_door(event)
        self._update_position(event)

    # -- doors
    def _update_door(self, event):
        """Only a MOVE tells us about a door. RETURN doesn't: the simulator lets it pass locked doors."""
        action, outcome = event["action"], event["outcome"]
        direction = action.get("direction")
        if action["action"] != "MOVE_TO_ADJACENT_LOCATION" or direction not in OPPOSITE:
            return
        room = event["location_id"]
        if outcome["status"] == "success":
            arrived = event.get("arrived_at")
            if arrived:   # now we know which door this is from the other side
                other_side = (arrived, OPPOSITE[direction])
                self.door_links[(room, direction)] = other_side
                self.door_links[other_side] = (room, direction)
            self._set_door(room, direction, "open", event["step"])
        elif outcome.get("reason") == "door_locked":
            self._set_door(room, direction, "locked", event["step"])
        elif outcome.get("reason") == "no_doorway":
            self._set_door(room, direction, "no_doorway", event["step"])

    def _set_door(self, room, direction, value, step):
        source = f"step:{step}"
        current = [b for b in self._door_beliefs(room, direction) if b.superseded_by is None]
        agreeing = [b for b in current if b.value == value]
        for belief in current:
            if belief.value != value:   # keep the old belief, but say what replaced it
                belief.status = "contradicted"
                belief.superseded_by = source
                belief.counterexamples.append(source)
        if agreeing:
            agreeing[-1].supporting.append(source)
            agreeing[-1].last_confirmed = step
            return
        fact = (f"there is no doorway {direction} of {room}" if value == "no_doorway"
                else f"door {direction} of {room} is {value}")
        self.beliefs.append(Belief(
            fact=fact, location=room, source=source, observed_at=step,
            confidence=OBSERVED_CONFIDENCE, supporting=[source],
            persistence="persistent" if value == "no_doorway" else "temporary",
            subject={"type": "door", "room": room, "direction": direction},
            value=value, last_confirmed=step))

    def _door_beliefs(self, room, direction):
        """All beliefs about a door, oldest first, recorded from either side."""
        sides = [(room, direction), self.door_links.get((room, direction))]
        return [b for b in self.beliefs if b.subject.get("type") == "door"
                and (b.subject["room"], b.subject["direction"]) in sides]

    def door_state(self, room, direction):
        """What we believe about a door now, plus everything we believed before."""
        history = self._door_beliefs(room, direction)
        now = next((b for b in reversed(history) if b.superseded_by is None), None)
        return {
            "room": room, "direction": direction,
            "state": now.value if now else "unknown",
            "confidence": now.confidence if now else None,
            "last_checked": now.last_confirmed if now else None,
            "source": now.supporting[-1] if now else None,
            "history": [{"state": b.value, "sources": list(b.supporting), "status": b.status,
                         "superseded_by": b.superseded_by} for b in history],
        }

    # -- objects
    def _update_objects(self, room, observed, step):
        source = f"step:{step}"
        unmatched = [b for b in self.beliefs
                     if b.subject.get("type") == "object" and b.location == room]
        for obj in observed:
            attributes = obj.get("attributes", {})
            belief = self._match_object(obj["label"], attributes, unmatched)
            if belief is None:
                belief = Belief(fact="", location=room, source=source, observed_at=step,
                                confidence=OBSERVED_CONFIDENCE, value="present",
                                subject={"type": "object", "label": obj["label"], "attributes": {}})
                self.beliefs.append(belief)
            else:
                unmatched.remove(belief)
            belief.subject["attributes"].update(attributes)
            name = " ".join([*map(str, belief.subject["attributes"].values()), obj["label"]])
            belief.fact = f"{name} is in {room}"
            belief.status = "known"
            belief.confidence = obj.get("confidence", OBSERVED_CONFIDENCE)
            belief.supporting.append(source)
            belief.last_confirmed = step
        for belief in unmatched:   # not seen this time: moved, hidden or missed, so not "gone"
            belief.status = "unknown"
            belief.confidence = UNSURE_CONFIDENCE
            belief.counterexamples.append(source)

    @staticmethod
    def _match_object(label, attributes, candidates):
        """Same label and no attribute that disagrees. Prefer the most attributes in common."""
        def shared(belief):
            return attributes.keys() & belief.subject["attributes"].keys()
        possible = [b for b in candidates if same_word(b.subject["label"]) == same_word(label)
                    and all(b.subject["attributes"][k] == attributes[k] for k in shared(b))]
        return max(possible, key=lambda b: len(shared(b)), default=None)

    # -- position and route
    def _check_for_gap(self, event):
        room = event["location_id"]
        if self.start is None:
            self.start = self.current_room = room
            self.route = [room]
        elif room != self.current_room:
            self.gaps.append({"before_step": event["step"], "from": self.current_room, "to": room,
                              "note": "no recorded move explains this"})
            self.current_room = room

    def _update_position(self, event):
        room, action, outcome = event["location_id"], event["action"], event["outcome"]
        if action["action"] == "MOVE_TO_ADJACENT_LOCATION" and outcome["status"] == "success":
            arrived = event.get("arrived_at")
            if arrived:
                self._add_move(event, room, arrived)
            self.current_room = arrived   # None if the log doesn't say
        elif action["action"] == "RETURN" and outcome.get("route"):
            path = outcome["route"][:outcome.get("hops", len(outcome["route"])) + 1]
            for a, b in zip(path, path[1:]):
                self._add_move(event, a, b)
            self.current_room = path[-1]

    def _add_move(self, event, from_room, to_room):
        self.moves.append({"step": event["step"], "from": from_room, "to": to_room,
                           "action": event["action"]["action"]})
        if not self.gaps:   # after a gap the rooms no longer join up, so the route stops there
            self.route.append(to_room)

    # -- questions about this run
    def visited(self):
        """Rooms the agent has been in, in order of first visit."""
        rooms = []
        for event in self.events:
            outcome = event["outcome"]
            passed = outcome.get("route", [])[:outcome.get("hops", 0) + 1]
            rooms += [event["location_id"], *passed, event.get("arrived_at")]
        return [r for r in dict.fromkeys(rooms) if r]

    def last_seen_at(self, location_id):
        """The latest thing recorded in a room, or None if nothing was."""
        for event in reversed(self.events):
            if event["location_id"] == location_id:
                return {"location_id": location_id, "step": event["step"],
                        "source": f"step:{event['step']}", "observed": event.get("observed", []),
                        "action": event["action"], "outcome": event["outcome"]}
        return None

    def failed_actions(self):
        return [{"step": e["step"], "source": f"step:{e['step']}", "location_id": e["location_id"],
                 "action": e["action"], "reason": e["outcome"].get("reason", "not given")}
                for e in self.events if e["outcome"]["status"] == "failed"]

    def get_start_information(self):
        """-> {"start": "L0", "route": ["L0", "L1", ...]} plus every real move and any gaps.
        The route holds successful moves only and stops at the first gap."""
        return {"start": self.start, "route": list(self.route),
                "moves": list(self.moves), "gaps": list(self.gaps)}

    # ------------------------------------------------------------- both layers
    def get_context(self, current_observation):
        """-> {"prior": [...], "current_run": [...], "conflicts": [...], "unknowns": [...]}
        Only reads memory. Every entry says which step or experience it came from."""
        obs = current_observation
        room = obs.get("location_id")
        glimpses, glimpse_source = self._glimpses_for(obs)
        situation = {"location_type": obs.get("location_type"), "mission": obs.get("mission") or "",
                     "visible": self._visible_for(obs), "glimpses": glimpses}

        prior, conflicts = [], []
        for exp, score in self.retrieve(situation, k=None):   # every match, so no conflict is missed
            relation, found = self._compare(exp, room, situation, glimpse_source)
            conflicts += found
            prior.append({"id": exp["id"], "environment": exp["environment"], "score": score,
                          "relation": relation, "lesson": exp["lesson"], "action": exp["action"],
                          "outcome": exp["outcome"], "times_observed": exp["times_observed"],
                          "last_seen": exp["last_seen"]})
        return {"prior": prior,
                "current_run": self._facts_for(room, situation, glimpse_source),
                "conflicts": conflicts,
                "unknowns": self._unknowns_for(room, obs, glimpses)}

    # -- what we can say about the current room, from the observation or else from memory
    def _glimpses_for(self, obs):
        now = obs.get("glimpses") or (obs.get("last_outcome") or {}).get("glimpses")
        if now:
            return now, f"step:{obs['step']}" if "step" in obs else "current_observation"
        remembered = self.glimpses.get(obs.get("location_id"))
        return (remembered["doors"], f"step:{remembered['step']}") if remembered else ({}, None)

    def _visible_for(self, obs):
        if "visible" in obs:
            return obs["visible"]
        if "detections" in obs:
            return [d["label"] for d in obs["detections"]]
        return [b.subject["label"] for b in self._objects_in(obs.get("location_id")) if b.status == "known"]

    def _objects_in(self, room):
        return [b for b in self.beliefs if b.subject.get("type") == "object" and b.location == room]

    # -- comparing an old lesson with today
    def _compare(self, exp, room, situation, glimpse_source):
        """-> ("agrees" | "differs" | "untested", conflicts). Only lessons about a move from this
        kind of room can be checked. The lesson stays true where it was learned."""
        direction = exp["action"].get("direction")
        here = situation["location_type"]
        if direction is None or here is None or same_word(here) != same_word(exp["situation"]["location_type"]):
            return "untested", []
        agrees, conflicts = False, []

        # the door: a success says it was open, a "blocked" tag says it was locked
        claim = "open" if exp["outcome"] == "success" else "locked" if "blocked" in exp["tags"] else None
        door = self.door_state(room, direction)
        if claim and door["state"] != "unknown":
            if door["state"] == claim:
                agrees = True
            else:
                conflicts.append(self._conflict(
                    exp, "door", f"door {direction} of {room}", f"was {claim} in {exp['environment']}",
                    f"{door['state']} when last checked", door["source"], "known"))

        # the room behind the door
        claimed_room = self._room_in_lesson(exp)
        today_room, seen, source = self._room_beyond(room, direction, situation["glimpses"], glimpse_source)
        if claimed_room and today_room:
            if claimed_room == today_room:
                agrees = True
            else:
                conflicts.append(self._conflict(
                    exp, "room", f"room {direction} of {room}", f"was a {claimed_room} in {exp['environment']}",
                    f"looks like a {today_room} (saw {', '.join(seen)})", source, "inferred"))
        return ("differs" if conflicts else "agrees" if agrees else "untested"), conflicts

    @staticmethod
    def _conflict(exp, kind, about, prior_claim, current_claim, source, status):
        return {"kind": kind, "about": about,
                "prior": {"source": exp["id"], "claim": prior_claim, "lesson": exp["lesson"],
                          "times_observed": exp["times_observed"], "last_seen": exp["last_seen"]},
                "current": {"source": source, "claim": current_claim, "status": status},
                "stronger": "current",
                "why": "today's evidence is from this house; the old lesson is from another one"}

    @staticmethod
    def _room_in_lesson(exp):
        """The first room type a successful move's lesson names, other than the room it started in."""
        if exp["outcome"] != "success":
            return None
        text = exp["lesson"].lower().replace(" ", "_")
        named = {r: text.find(r) for r in set(ROOM_CUES.values())
                 if r in text and r != exp["situation"]["location_type"]}
        return min(named, key=named.get, default=None)

    def _room_beyond(self, room, direction, glimpses, glimpse_source):
        """-> (guessed room type, objects behind the guess, source). Being in the room beats a glimpse."""
        other_side = self.door_links.get((room, direction))
        inside = [b for b in self._objects_in(other_side[0]) if b.status == "known"] if other_side else []
        guess = guess_room([b.subject["label"] for b in inside])
        if guess:
            return guess, [b.subject["label"] for b in inside], inside[-1].supporting[-1]
        seen = glimpses.get(direction, [])
        return guess_room(seen), seen, glimpse_source

    # -- today's facts: this room, plus objects elsewhere that the mission names
    def _facts_for(self, room, situation, glimpse_source):
        doors = [self.door_state(room, d) for d in OPPOSITE]
        facts = [{"type": "door", **door} for door in doors if door["state"] != "unknown"]
        for direction, seen in situation["glimpses"].items():
            facts.append({"type": "glimpse", "room": room, "direction": direction, "seen": seen,
                          "status": "known", "source": glimpse_source,
                          "looks_like": {"room_type": guess_room(seen), "status": "inferred"}
                          if guess_room(seen) else None})
        facts += [self._object_fact(b, "in this room") for b in self._objects_in(room)]
        words = mission_words(situation["mission"])
        for b in self.beliefs:
            if b.subject.get("type") == "object" and b.location != room:
                if {same_word(w) for w in b.subject["label"].split("_")} <= words:
                    facts.append(self._object_fact(b, "named in the mission"))
        facts += [{"type": "failed_action", **f} for f in self.failed_actions() if f["location_id"] == room]
        return facts

    @staticmethod
    def _object_fact(belief, why):
        return {"type": "object", "fact": belief.fact, "location": belief.location, "status": belief.status,
                "confidence": belief.confidence, "last_seen": belief.last_confirmed,
                "source": belief.supporting[-1], "not_seen_at": list(belief.counterexamples), "why": why}

    # -- what memory can't answer
    def _unknowns_for(self, room, obs, glimpses):
        listed = {e if isinstance(e, str) else e["direction"] for e in obs.get("exits", [])}
        exits = listed | set(glimpses)
        unknowns = [{"about": f"door {d} of {room}", "note": "seen but never tried"}
                    for d in OPPOSITE if d in exits and self.door_state(room, d)["state"] == "unknown"]
        if not exits:
            unknowns.append({"about": f"exits of {room}", "note": "never looked for, so there may be others"})
        for detail in ("location_type", "mission"):
            if not obs.get(detail):
                unknowns.append({"about": detail, "note": "not given, so fewer old lessons can be matched"})
        return [{**u, "status": "unknown"} for u in unknowns]

    def consolidate(self, min_support=3):
        """Test each lesson idea against the prior experiences. Ideas with enough support become
        persistent beliefs. Counterexamples lower the confidence and are kept.
        Today's run doesn't count: its logs never confirm a room type, so using it would be circular."""
        self.beliefs = [b for b in self.beliefs if b.subject.get("type") != "lesson"]   # safe to run again
        lessons = []
        for fact, check in LESSONS.items():
            agree = [e for e in self.prior if check(e) is True]
            against = [e for e in self.prior if check(e) is False]
            n_for = sum(e["times_observed"] for e in agree)
            n_against = sum(e["times_observed"] for e in against)
            if n_for < min_support:
                continue
            # starts at 0.5 with no evidence and can never reach 1.0
            confidence = round((n_for + 1) / (n_for + n_against + 2), 2)
            houses_for = sorted({e["environment"] for e in agree})
            houses_against = sorted({e["environment"] for e in against})
            note = (f"{n_for} observations for, {n_against} against: "
                    f"({n_for} + 1) / ({n_for} + {n_against} + 2) = {confidence}.")
            if len(houses_for) == 1:
                note += f" All support is from {houses_for[0]}, so it may not hold in other houses."
            lessons.append(Belief(
                fact=fact, location=None, source=max(agree, key=lambda e: e["times_observed"])["id"],
                observed_at=max(e["last_seen"] for e in agree + against), confidence=confidence,
                status="inferred", kind="inferred", persistence="persistent",
                supporting=[e["id"] for e in agree], counterexamples=[e["id"] for e in against],
                subject={"type": "lesson", "observations_for": n_for, "observations_against": n_against,
                         "houses_for": houses_for, "houses_against": houses_against, "note": note}))
        self.beliefs += lessons
        return lessons

    def save(self, path):
        Path(path).write_text(json.dumps({"events": self.events,
                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))


def load_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
```

### Tool result: Bash

```
test_consolidate.py
test_context.py
test_current_run.py
test_retrieval.py
round1/track1_memory/tests/test_consolidate.py:32:def test_supplied_lessons(mem, name, agree, against, confidence):
round1/track1_memory/tests/test_consolidate.py:38:def test_no_lesson_about_doors(mem):
round1/track1_memory/tests/test_consolidate.py:43:def test_support_from_one_house_is_pointed_out(mem):
round1/track1_memory/tests/test_consolidate.py:50:def test_a_counterexample_lowers_confidence_and_is_kept(mem):
round1/track1_memory/tests/test_consolidate.py:58:def test_fridge_seen_from_a_hallway_says_nothing_about_which_room(mem):
round1/track1_memory/tests/test_consolidate.py:63:def test_too_little_support_gives_no_lesson(mem):
round1/track1_memory/tests/test_consolidate.py:68:def test_running_twice_does_not_duplicate(mem):
round1/track1_memory/tests/test_consolidate.py:74:def test_todays_run_changes_no_lesson_and_lessons_change_no_facts(mem):
round1/track1_memory/tests/test_context.py:48:def test_door_conflicts_name_both_sources(conflict):
round1/track1_memory/tests/test_context.py:53:def test_room_conflicts_are_marked_as_guesses(conflict):
round1/track1_memory/tests/test_context.py:60:def test_asking_changes_nothing(example):
round1/track1_memory/tests/test_context.py:67:def test_each_lesson_is_labelled(conflict):
round1/track1_memory/tests/test_context.py:74:def test_lesson_about_another_kind_of_room_is_not_compared(example):
round1/track1_memory/tests/test_context.py:80:def test_a_failure_that_was_not_a_lock_says_nothing_about_the_door(example):
round1/track1_memory/tests/test_context.py:88:def test_only_this_room_and_mission_objects(conflict):
round1/track1_memory/tests/test_context.py:93:def test_no_mission_means_this_room_only(door_now):
round1/track1_memory/tests/test_context.py:98:def test_remembered_glimpses_bring_up_the_kitchen_lesson(conflict):
round1/track1_memory/tests/test_context.py:105:def test_a_fresh_view_beats_memory(example):
round1/track1_memory/tests/test_context.py:114:def test_door_now(door_now):
round1/track1_memory/tests/test_context.py:122:def test_door_now_with_the_full_question():
round1/track1_memory/tests/test_context.py:129:def test_untried_exit_is_unknown(conflict):
round1/track1_memory/tests/test_context.py:134:def test_both_exit_formats_work(exits):
round1/track1_memory/tests/test_context.py:139:def test_simulator_observation_works(example):
round1/track1_memory/tests/test_current_run.py:42:def test_supplied_door_history(door_log):
round1/track1_memory/tests/test_current_run.py:51:def test_both_sides_of_a_door_agree(door_log):
round1/track1_memory/tests/test_current_run.py:55:def test_door_locked_from_both_sides_then_opens():
round1/track1_memory/tests/test_current_run.py:62:def test_door_that_changes_three_times():
round1/track1_memory/tests/test_current_run.py:67:def test_untried_door_is_unknown(example_log):
round1/track1_memory/tests/test_current_run.py:72:def test_door_confidence_does_not_fade():
round1/track1_memory/tests/test_current_run.py:81:def test_route_uses_successful_moves_only(example_log):
round1/track1_memory/tests/test_current_run.py:88:def test_jump_is_a_gap_not_a_move(example_log):
round1/track1_memory/tests/test_current_run.py:97:def test_moves_after_a_gap_are_kept_but_not_joined_to_the_route():
round1/track1_memory/tests/test_current_run.py:105:def test_return_moves_the_agent_but_does_not_open_doors():
round1/track1_memory/tests/test_current_run.py:119:def test_missing_object_becomes_uncertain_then_known_again():
round1/track1_memory/tests/test_current_run.py:129:def test_different_coloured_cup_is_a_different_object():
round1/track1_memory/tests/test_current_run.py:136:def test_failed_actions(example_log):
round1/track1_memory/tests/test_current_run.py:141:def test_visited_and_last_seen(example_log):
round1/track1_memory/tests/test_current_run.py:147:def test_cup_later_called_a_mug_is_the_same_object():
round1/track1_memory/tests/test_retrieval.py:27:def test_best_match_for_supplied_queries(query, best):
round1/track1_memory/tests/test_retrieval.py:31:def test_worked_example_from_the_design():
round1/track1_memory/tests/test_retrieval.py:35:def test_garage_has_nothing_relevant():
round1/track1_memory/tests/test_retrieval.py:39:def test_garage_with_a_cup_is_still_nothing():
round1/track1_memory/tests/test_retrieval.py:43:def test_one_clue_can_never_reach_the_cutoff():
round1/track1_memory/tests/test_retrieval.py:48:def test_corridor_matches_hallway():
round1/track1_memory/tests/test_retrieval.py:53:def test_lesson_for_any_room_is_found_when_the_mission_fits():
round1/track1_memory/tests/test_retrieval.py:57:def test_ties_go_to_most_observed_then_newest():
round1/track1_memory/tests/test_retrieval.py:61:def test_k_none_returns_every_match():
round1/track1_memory/tests/test_retrieval.py:65:def test_missing_details_do_not_crash():
......................................................                   [100%]
54 passed in 0.18s
outputs/demo_1_retrieve.json:  "status": "ok",
outputs/demo_2_add_observation.json:  "status": "ok",
outputs/demo_3_failed_actions.json:  "status": "ok",
outputs/demo_4_conflict.json:  "status": "ok",
outputs/demo_5_start_and_route.json:  "status": "ok",
outputs/demo_6_nothing_relevant.json:  "status": "ok",
outputs/demo_7_door_now.json:  "status": "ok",
outputs/demo_8_consolidation.json:  "status": "ok",
AI_USE_TEMPLATE.md
CLAUDE.md
DECISIONS.md
DECISIONS_TEMPLATE.md
DEVLOG.md
DEVLOG_TEMPLATE.md
README.md
agent
curio_env
docs
example_agents
layouts
requirements-dev.txt
requirements.txt
round1
run_agent.py
smoke_test.py
```

### Tool result: Bash

```
{
  "demo": "1_retrieve",
  "input": {
    "id": "q1_retrieve",
    "situation": {
      "location_type": "dining_room",
      "visible": [
        "dining_table",
        "cup"
      ],
      "mission": "find cup next to saucer"
    }
  },
  "output": [
    [
      {
        "id": "exp_003",
        "environment": "house_A",
        "situation": {
          "location_type": "dining_room",
          "visible": [
            "dining_table",
            "cup",
            "saucer"
          ],
          "mission": "find cup next to saucer"
        },
        "action": {
          "action": "TAKE_PICTURE",
          "target": "cup"
        },
        "outcome": "success",
        "lesson": "Cups next to saucers were usually on the dining table.",
        "times_observed": 5,
        "last_seen": "2026-11-28",
        "tags": [
          "cup",
          "saucer",
          "dining_room"
        ]
      },
      0.867
    ],
    [
      {
        "id": "exp_019",
        "environment": "house_A",
        "situation": {
          "location_type": "dining_room",
          "visible": [
            "mug",
            "saucer"
          ],
          "mission": "find cup next to saucer"
        },
        "action": {
          "action": "INSPECT",
          "target": "mug"
        },
        "outcome": "success",
        "lesson": "The detector called a cup a 'mug'. Inspecting it confirmed it was the target cup.",
        "times_observed": 1,
        "last_seen": "2026-11-29",
        "tags": [
          "detector_error",
          "cup"
        ]
      },
      0.733
    ],
    [
      {
        "id": "exp_013",
        "environment": "house_A",
        "situation": {
          "location_type": "dining_room",
          "visible": [
            "shelf",
            "cup"
          ],
          "mission": "find cup next to saucer"
        },
        "action": {
          "action": "TAKE_PICTURE",
          "target": "cup"
        },
        "outcome": "failure",
        "lesson": "A green cup on the shelf was a distractor. The right cup was on the table next to a saucer.",
        "times_observed": 1,
        "last_seen": "2026-11-27",
        "tags": [
          "distractor",
          "cup"
        ]
      },
      0.733
    ]
  ],
  "status": "ok",
  "note": ""
}{
  "demo": "4_conflict",
  "input": {
    "id": "q3_conflict",
    "situation": {
      "location_type": "hallway",
      "visible": [
        "plant",
        "doorway"
      ],
      "mission": "find cup"
    },
    "note": "Prior exp_001 says go north. The current-run example shows north from L1 failed (door_locked)."
  },
  "output": {
    "prior": [
      {
        "id": "exp_001",
        "environment": "house_A",
        "score": 0.714,
        "relation": "differs",
        "lesson": "Going north from the first hallway led to a second hallway with more rooms.",
        "action": {
          "action": "MOVE_TO_ADJACENT_LOCATION",
          "direction": "N"
        },
        "outcome": "success",
        "times_observed": 4,
        "last_seen": "2026-11-28"
      },
      {
        "id": "exp_007",
        "environment": "house_A",
        "score": 0.657,
        "relation": "differs",
        "lesson": "East from the first hallway was the living room. From there, north reached the dining room.",
        "action": {
          "action": "MOVE_TO_ADJACENT_LOCATION",
          "direction": "E"
        },
        "outcome": "success",
        "times_observed": 2,
        "last_seen": "2026-11-26"
      },
      {
        "id": "exp_017",
        "environment": "house_B",
        "score": 0.657,
        "relation": "untested",
        "lesson": "An unexplored corridor led to a sunroom with a cup on a bench.",
        "action": {
          "action": "MOVE_TO_ADJACENT_LOCATION",
          "direction": "E"
        },
        "outcome": "success",
        "times_observed": 1,
        "last_seen": "2026-12-07"
      },
      {
        "id": "exp_010",
        "environment": "house_B",
        "score": 0.657,
        "relation": "differs",
        "lesson": "The north door of the hallway was open on a later day.",
        "action": {
          "action": "MOVE_TO_ADJACENT_LOCATION",
          "direction": "N"
        },
        "outcome": "success",
        "times_observed": 1,
        "last_seen": "2026-12-05"
      },
      {
        "id": "exp_009",
        "environment": "house_B",
        "score": 0.657,
        "relation": "agrees",
        "lesson": "The north door of the hallway was locked once.",
        "action": {
          "action": "MOVE_TO_ADJACENT_LOCATION",
          "direction": "N"
        },
        "outcome": "failure",
        "times_observed": 1,
        "last_seen": "2026-12-03"
      },
      {
        "id": "exp_002",
        "environment": "house_A",
        "score": 0.65,
        "relation": "differs",
        "lesson": "The room west of the hallway had a fridge and stove. It was the kitchen.",
        "action": {
          "action": "MOVE_TO_ADJACENT_LOCATION",
          "direction": "W"
        },
        "outcome": "success",
        "times_observed": 3,
        "last_seen": "2026-11-28"
      },
      {
        "id": "exp_022",
        "environment": "house_A",
        "score": 0.5,
        "relation": "untested",
        "lesson": "Seeing a fridge, stove or sink through a doorway was a reliable sign of a kitchen.",
        "action": {
          "action": "EXPLORE"
        },
        "outcome": "success",
        "times_observed": 4,
        "last_seen": "2026-11-28"
      }
    ],
    "current_run": [
      {
        "type": "door",
        "room": "L1",
        "direction": "N",
        "state": "locked",
        "confidence": 0.95,
        "last_checked": 4,
        "source": "step:4",
        "history": [
          {
            "state": "locked",
            "sources": [
              "step:4"
            ],
            "status": "known",
            "superseded_by": null
          }
        ]
      },
      {
        "type": "door",
        "room": "L1",
        "direction": "S",
        "state": "open",
        "confidence": 0.95,
        "last_checked": 2,
        "source": "step:2",
        "history": [
          {
            "state": "open",
            "sources": [
              "step:2"
            ],
            "status": "known",
            "superseded_by": null
          }
        ]
      },
      {
        "type": "door",
        "room": "L1",
        "direction": "W",
        "state": "open",
        "confidence": 0.95,
        "last_checked": 5,
        "source": "step:5",
        "history": [
          {
            "state": "open",
            "sources": [
              "step:5"
            ],
            "status": "known",
            "superseded_by": null
          }
        ]
      },
      {
        "type": "glimpse",
        "room": "L1",
        "direction": "S",
        "seen": [
          "shoe_rack"
        ],
        "status": "known",
        "source": "step:3",
        "looks_like": null
      },
      {
        "type": "glimpse",
        "room": "L1",
        "direction": "E",
        "seen": [
          "counter",
          "fridge",
          "sink"
        ],
        "status": "known",
        "source": "step:3",
        "looks_like": {
          "room_type": "kitchen",
          "status": "inferred"
        }
      },
      {
        "type": "glimpse",
        "room": "L1",
        "direction": "W",
        "seen": [
          "sofa"
        ],
        "status": "known",
        "source": "step:3",
        "looks_like": {
          "room_type": "living_room",
          "status": "inferred"
        }
      },
      {
        "type": "glimpse",
        "room": "L1",
        "direction": "N",
        "seen": [],
        "status": "known",
        "source": "step:3",
        "looks_like": null
      },
      {
        "type": "object",
        "fact": "green plant is in L1",
        "location": "L1",
        "status": "known",
        "confidence": 0.95,
        "last_seen": 12,
        "source": "step:12",
        "not_seen_at": [],
        "why": "in this room"
      },
      {
        "type": "object",
        "fact": "red cup is in L5",
        "location": "L5",
        "status": "known",
        "confidence": 0.95,
        "last_seen": 9,
        "source": "step:9",
        "not_seen_at": [],
        "why": "named in the mission"
      },
      {
        "type": "failed_action",
        "step": 4,
        "source": "step:4",
        "location_id": "L1",
        "action": {
          "action": "MOVE_TO_ADJACENT_LOCATION",
          "direction": "N"
        },
        "reason": "door_locked"
      }
    ],
    "conflicts": [
      {
        "kind": "door",
        "about": "door N of L1",
        "prior": {
          "source": "exp_001",
          "claim": "was open in house_A",
          "lesson": "Going north from the first hallway led to a second hallway with more rooms.",
          "times_observed": 4,
          "last_seen": "2026-11-28"
        },
        "current": {
          "source": "step:4",
          "claim": "locked when last checked",
          "status": "known"
        },
        "stronger": "current",
        "why": "today's evidence is from this house; the old lesson is from another one"
      },
      {
        "kind": "room",
        "about": "room E of L1",
        "prior": {
          "source": "exp_007",
          "claim": "was a living_room in house_A",
          "lesson": "East from the first hallway was the living room. From there, north reached the dining room.",
          "times_observed": 2,
          "last_seen": "2026-11-26"
        },
        "current": {
          "source": "step:3",
          "claim": "looks like a kitchen (saw counter, fridge, sink)",
          "status": "inferred"
        },
        "stronger": "current",
        "why": "today's evidence is from this house; the old lesson is from another one"
      },
      {
        "kind": "door",
        "about": "door N of L1",
        "prior": {
          "source": "exp_010",
          "claim": "was open in house_B",
          "lesson": "The north door of the hallway was open on a later day.",
          "times_observed": 1,
          "last_seen": "2026-12-05"
        },
        "current": {
          "source": "step:4",
          "claim": "locked when last checked",
          "status": "known"
        },
        "stronger": "current",
        "why": "today's evidence is from this house; the old lesson is from another one"
      },
      {
        "kind": "room",
        "about": "room W of L1",
        "prior": {
          "source": "exp_002",
          "claim": "was a kitchen in house_A",
          "lesson": "The room west of the hallway had a fridge and stove. It was the kitchen.",
          "times_observed": 3,
          "last_seen": "2026-11-28"
        },
        "current": {
          "source": "step:7",
          "claim": "looks like a living_room (saw sofa)",
          "status": "inferred"
        },
        "stronger": "current",
        "why": "today's evidence is from this house; the old lesson is from another one"
      }
    ],
    "unknowns": [
      {
        "about": "door E of L1",
        "note": "seen but never tried",
        "status": "unknown"
      }
    ]
  },
  "status": "ok",
  "note": ""
}{
  "demo": "7_door_now",
  "input": {
    "id": "q6_door_now",
    "situation": {
      "location_type": "hallway",
      "location_id": "L1",
      "mission": "find cup"
    },
    "note": "Use current_run_door_changes.jsonl. North from L1 was locked (step 2), worked (step 6), then locked again (step 9). What does your memory say about that door now, and what history does it keep?"
  },
  "output": {
    "prior": [],
    "current_run": [
      {
        "type": "door",
        "room": "L1",
        "direction": "N",
        "state": "locked",
        "confidence": 0.95,
        "last_checked": 9,
        "source": "step:9",
        "history": [
          {
            "state": "locked",
            "sources": [
              "step:2"
            ],
            "status": "contradicted",
            "superseded_by": "step:6"
          },
          {
            "state": "open",
            "sources": [
              "step:6",
              "step:8"
            ],
            "status": "contradicted",
            "superseded_by": "step:9"
          },
          {
            "state": "locked",
            "sources": [
              "step:9"
            ],
            "status": "known",
            "superseded_by": null
          }
        ]
      },
      {
        "type": "door",
        "room": "L1",
        "direction": "S",
        "state": "open",
        "confidence": 0.95,
        "last_checked": 1,
        "source": "step:1",
        "history": [
          {
            "state": "open",
            "sources": [
              "step:1"
            ],
            "status": "known",
            "superseded_by": null
          }
        ]
      },
      {
        "type": "door",
        "room": "L1",
        "direction": "W",
        "state": "open",
        "confidence": 0.95,
        "last_checked": 5,
        "source": "step:5",
        "history": [
          {
            "state": "open",
            "sources": [
              "step:3",
              "step:5"
            ],
            "status": "known",
            "superseded_by": null
          }
        ]
      },
      {
        "type": "object",
        "fact": "green plant is in L1",
        "location": "L1",
        "status": "known",
        "confidence": 0.95,
        "last_seen": 9,
        "source": "step:9",
        "not_seen_at": [],
        "why": "in this room"
      },
      {
        "type": "failed_action",
        "step": 2,
        "source": "step:2",
        "location_id": "L1",
        "action": {
          "action": "MOVE_TO_ADJACENT_LOCATION",
          "direction": "N"
        },
        "reason": "door_locked"
      },
      {
        "type": "failed_action",
        "step": 9,
        "source": "step:9",
        "location_id": "L1",
        "action": {
          "action": "MOVE_TO_ADJACENT_LOCATION",
          "direction": "N"
        },
        "reason": "door_locked"
      }
    ],
    "conflicts": [],
    "unknowns": [
      {
        "about": "exits of L1",
        "note": "never looked for, so there may be others",
        "status": "unknown"
      },
      {
        "about": "location_type",
        "note": "not given, so fewer old lessons can be matched",
        "status": "unknown"
      },
      {
        "about": "mission",
        "note": "not given, so fewer old lessons can be matched",
        "status": "unknown"
      }
    ]
  },
  "status": "ok",
  "note": ""
}
```

### Tool result: Bash

```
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

## Lessons are ideas we write and the data tests
- Chose: three written ideas (kitchen cue, cup and saucer, storage rooms), each checked against every prior experience.
- Why: counting object and room pairs automatically gave "a fridge means a hallway" at 0.89, because the agent stood in a hallway and looked through a door.
- Considered and rejected: automatic counting.
- Changed while building: "on a dining table" became "in the dining room", because exp_019 never mentions a table.
- Limitation: it only finds lessons we thought of, and one check reads the wording of the old lesson.

## Support counts observations
- Chose: add up `times_observed`, with at least 3 needed.
- Why: the kitchen lesson has 7 observations but only 2 experiences, so counting experiences would drop it.
- Limitation: two experiences may describe the same visit.

## Lesson confidence
- Chose: `(for + 1) / (for + against + 2)`.
- Why: it starts at 0.5, never reaches 1.0, and each counterexample lowers it.
- Considered and rejected: `for / (for + against)`, which is fully certain after a few sightings.

## Support from a single house is stated, not penalised
- Chose: list the houses and say when all support comes from one.
- Why: every example for the cup and saucer lesson is from house A, and both against are from house B. The score of 0.73 hides that.
- Considered and rejected: lowering the score, because the penalty would be a guess.

## Today's run does not support lessons
- Why: we guess "kitchen" because of the fridge, so counting it as proof would be circular. The logs never confirm a room type.

## No lessons from compass directions
- Why: north has no meaning across houses. "North doors are usually open" would score 0.75, mostly from one door in house A.
- Not ruled out: a lesson such as "a locked door may open later", if more evidence appears.
{
  "demo": "2_add_observation",
  "input": {
    "step": 12,
    "location_id": "L1",
    "observed": [
      {
        "label": "plant",
        "attributes": {}
      }
    ],
    "action": {
      "action": "EXPLORE"
    },
    "outcome": {
      "status": "success"
    },
    "arrived_at": "L1"
  },
  "output": {
    "location_id": "L1",
    "step": 12,
    "source": "step:12",
    "observed": [
      {
        "label": "plant",
        "attributes": {}
      }
    ],
    "action": {
      "action": "EXPLORE"
    },
    "outcome": {
      "status": "success"
    }
  },
  "status": "ok",
  "note": ""
}{
  "demo": "3_failed_actions",
  "input": "current_run_example.jsonl",
  "output": [
    {
      "step": 4,
      "source": "step:4",
      "location_id": "L1",
      "action": {
        "action": "MOVE_TO_ADJACENT_LOCATION",
        "direction": "N"
      },
      "reason": "door_locked"
    }
  ],
  "status": "ok",
  "note": ""
}{
  "demo": "5_start_and_route",
  "input": null,
  "output": {
    "start": "L0",
    "route": [
      "L0",
      "L1",
      "L3",
      "L5",
      "L4",
      "L7",
      "L4"
    ],
    "moves": [
      {
        "step": 2,
        "from": "L0",
        "to": "L1",
        "action": "MOVE_TO_ADJACENT_LOCATION"
      },
      {
        "step": 5,
        "from": "L1",
        "to": "L3",
        "action": "MOVE_TO_ADJACENT_LOCATION"
      },
      {
        "step": 7,
        "from": "L3",
        "to": "L5",
        "action": "MOVE_TO_ADJACENT_LOCATION"
      },
      {
        "step": 9,
        "from": "L5",
        "to": "L4",
        "action": "MOVE_TO_ADJACENT_LOCATION"
      },
      {
        "step": 10,
        "from": "L4",
        "to": "L7",
        "action": "MOVE_TO_ADJACENT_LOCATION"
      },
      {
        "step": 11,
        "from": "L7",
        "to": "L4",
        "action": "MOVE_TO_ADJACENT_LOCATION"
      }
    ],
    "gaps": [
      {
        "before_step": 12,
        "from": "L4",
        "to": "L1",
        "note": "no recorded move explains this"
      }
    ]
  },
  "status": "ok",
  "note": ""
}{
  "demo": "6_nothing_relevant",
  "input": {
    "id": "q5_unknown",
    "situation": {
      "location_type": "garage",
      "visible": [
        "car"
      ],
      "mission": "find cup"
    },
    "note": "Nothing relevant exists. A good system says so instead of returning random experiences."
  },
  "output": [],
  "status": "ok",
  "note": ""
}{
  "demo": "8_consolidation",
  "input": "all prior experiences + current run",
  "output": [
    {
      "fact": "A fridge or stove usually means a kitchen.",
      "location": null,
      "source": "exp_022",
      "observed_at": "2026-11-28",
      "confidence": 0.89,
      "status": "inferred",
      "kind": "inferred",
      "persistence": "persistent",
      "supporting": [
        "exp_002",
        "exp_022"
      ],
      "counterexamples": [],
      "subject": {
        "type": "lesson",
        "observations_for": 7,
        "observations_against": 0,
        "houses_for": [
          "house_A"
        ],
        "houses_against": [],
        "note": "7 observations for, 0 against: (7 + 1) / (7 + 0 + 2) = 0.89. All support is from house_A, so it may not hold in other houses."
      },
      "value": "",
      "last_confirmed": null,
      "superseded_by": null
    },
    {
      "fact": "A cup next to a saucer is usually in the dining room.",
      "location": null,
      "source": "exp_003",
      "observed_at": "2026-12-06",
      "confidence": 0.73,
      "status": "inferred",
      "kind": "inferred",
      "persistence": "persistent",
      "supporting": [
        "exp_003",
        "exp_013",
        "exp_019"
      ],
      "counterexamples": [
        "exp_008",
        "exp_014"
      ],
      "subject": {
        "type": "lesson",
        "observations_for": 7,
        "observations_against": 2,
        "houses_for": [
          "house_A"
        ],
        "houses_against": [
          "house_B"
        ],
        "note": "7 observations for, 2 against: (7 + 1) / (7 + 2 + 2) = 0.73. All support is from house_A, so it may not hold in other houses."
      },
      "value": "",
      "last_confirmed": null,
      "superseded_by": null
    },
    {
      "fact": "Closets and storage rooms are usually not worth exploring.",
      "location": null,
      "source": "exp_005",
      "observed_at": "2026-12-07",
      "confidence": 0.83,
      "status": "inferred",
      "kind": "inferred",
      "persistence": "persistent",
      "supporting": [
        "exp_005",
        "exp_018"
      ],
      "counterexamples": [],
      "subject": {
        "type": "lesson",
        "observations_for": 4,
        "observations_against": 0,
        "houses_for": [
          "house_A",
          "house_B"
        ],
        "houses_against": [],
        "note": "4 observations for, 0 against: (4 + 1) / (4 + 0 + 2) = 0.83."
      },
      "value": "",
      "last_confirmed": null,
      "superseded_by": null
    }
  ],
  "status": "ok",
  "note": ""
}
```

## Claude (2026-12-27 00:02)

**Parts 1–4 are finished.** I checked the code, ran the tests (all 54 pass) and read the saved output of all 8 demos, which answers what the brief asks. Everything is committed locally.

**Part 1: Today's notebook**
- [x] `Belief` extra fields
- [x] Both sides of a door count as one (`door_links`, instead of `_door_key()`)
- [x] `_update_beliefs()`
- [x] `visited()`
- [x] `last_seen_at()` → demo 2
- [x] `failed_actions()` → demo 3
- [x] `get_start_information()` → demo 5

**Part 2: Old notebook**
- [x] Similar words match (`same_word()`)
- [x] `score()`
- [x] `retrieve()` → demos 1 and 6

**Part 3: Compare the notebooks**
- [x] Handle the different observation formats (`_glimpses_for()`, `_visible_for()`)
- [x] Find conflicts (`_compare()`)
- [x] Find unknowns (`_unknowns_for()`)
- [x] `get_context()` → demos 4 and 7
- [ ] **Known gap:** simulator observations don't include the room type or mission, so old lessons don't get matched. Your dev log marks this "must revisit".

**Part 4: General lessons**
- [x] Confidence formula (inside `consolidate()`)
- [x] `consolidate()` → demo 8

**Part 5: Save and reload**
- [x] `save()` includes the new belief fields
- [ ] `load()` *(optional for Round 1)*

**Part 6: Prove it works**
- [x] Test files for each part
- [x] All 8 demos run, with output checked
- [ ] Your own harder scenarios with expected answers (the tests cover some, such as a door that changes three times)
- [ ] Metrics script
- [ ] Ablation: switch one feature off and compare the numbers
- [ ] Three failure cases

**Submission**
- [x] `DEVLOG.md` and `DECISIONS.md` are up to date for the 26th
- [ ] Today's dev log entry (27th)
- [ ] Export the chat logs: `agent/logs/` has only its README
- [ ] `AI_USE.md`, including the part you wrote yourself
- [ ] `writeup.md`, about two pages
- [ ] Your own `README.md`: it's still the kit's version
- [ ] Screen recording, 5–10 minutes
- [ ] Push to GitHub (no remote is set up yet), then test a fresh clone

The deadline is tomorrow at 23:59. I'd do the scenarios and metrics script next, because the ablation, failure cases and write-up all depend on them.
