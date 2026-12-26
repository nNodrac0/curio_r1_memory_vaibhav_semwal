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


def mission_words(mission):
    return {same_word(w) for w in re.findall(r"\w+", mission.lower())} - FILLER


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
        unknowns: what memory has no evidence about (a curiosity signal)."""
        raise NotImplementedError

    def consolidate(self, min_support=3):
        """Turn repeated observations into a cautious lesson (a persistent Belief).
        Keep the supporting sources. A counterexample lowers confidence, it doesn't delete."""
        raise NotImplementedError

    def save(self, path):
        Path(path).write_text(json.dumps({"events": self.events,
                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))


def load_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
