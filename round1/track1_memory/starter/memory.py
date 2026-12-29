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
        same_room = past_room == "any" or (room is not None and same_word(room) == same_word(past_room))

        past_objects = objects_in(past)
        if same_room:   # compare each place on its own, so clutter next door can't hide a good match
            places = [situation.get("visible", []), *situation.get("glimpses", {}).values()]
            objects = max(overlap({same_word(obj) for obj in place}, past_objects) for place in places)
        else:           # one pile, so a single object next door can't look like a perfect match
            objects = overlap(objects_in(situation), past_objects)

        match = {
            "room": float(same_room),
            "objects": objects,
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
        # most detailed first, so a half-hidden cup can't take the place of the red one
        for obj in sorted(observed, key=lambda o: len(o.get("attributes", {})), reverse=True):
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
