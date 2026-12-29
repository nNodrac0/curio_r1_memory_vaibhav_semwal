"""Current-run memory: doors, objects, route. Expected answers come from the agreed design examples."""
import sys
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DATA / "starter"))
from memory import Memory, load_events  # noqa: E402


def move(step, room, direction, arrived=None, reason="door_locked", **extra):
    outcome = {"status": "success"} if arrived else {"status": "failed", "reason": reason}
    return {"step": step, "location_id": room, "outcome": outcome, "arrived_at": arrived or room,
            "action": {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": direction}, **extra}


def look(step, room, *objects):
    return {"step": step, "location_id": room, "arrived_at": room, "action": {"action": "EXPLORE"},
            "outcome": {"status": "success"},
            "observed": [{"label": label, "attributes": attrs} for label, attrs in objects]}


def memory(events):
    mem = Memory(DATA / "prior_experiences.json")
    for event in events:
        mem.add_event(event)
    return mem


@pytest.fixture
def door_log():
    return memory(load_events(DATA / "current_run_door_changes.jsonl"))


@pytest.fixture
def example_log():
    return memory(load_events(DATA / "current_run_example.jsonl"))


# 1 and 2: linked doors, and a new belief for each change
def test_supplied_door_history(door_log):
    door = door_log.door_state("L1", "N")
    assert (door["state"], door["source"]) == ("locked", "step:9")
    assert [(h["state"], h["sources"], h["superseded_by"]) for h in door["history"]] == [
        ("locked", ["step:2"], "step:6"),
        ("open", ["step:6", "step:8"], "step:9"),
        ("locked", ["step:9"], None)]


def test_both_sides_of_a_door_agree(door_log):
    assert door_log.door_state("L4", "S")["state"] == "locked"


def test_door_locked_from_both_sides_then_opens():
    mem = memory([move(1, "A", "N"), move(2, "B", "S"), move(3, "A", "N", "B")])
    door = mem.door_state("B", "S")
    assert door["state"] == "open"
    assert [h["superseded_by"] for h in door["history"]] == ["step:3", "step:3", None]


def test_door_that_changes_three_times():
    mem = memory([move(1, "A", "N", "B"), move(2, "B", "S"), move(3, "B", "S", "A"), move(4, "A", "N")])
    assert [h["state"] for h in mem.door_state("A", "N")["history"]] == ["open", "locked", "open", "locked"]


def test_untried_door_is_unknown(example_log):
    assert example_log.door_state("L1", "E")["state"] == "unknown"


# 3: confidence stays fixed
def test_door_confidence_does_not_fade():
    mem = memory([move(1, "A", "N")])
    before = mem.door_state("A", "N")["confidence"]
    for step in range(2, 40):
        mem.add_event(look(step, "A"))
    assert mem.door_state("A", "N")["confidence"] == before


# 4: gaps
def test_route_uses_successful_moves_only(example_log):
    info = example_log.get_start_information()
    assert info["start"] == "L0"
    assert info["route"] == ["L0", "L1", "L3", "L5", "L4", "L7", "L4"]
    assert info["gaps"] == []


def test_jump_is_a_gap_not_a_move(example_log):
    example_log.add_event(look(12, "L1", ("plant", {})))
    info = example_log.get_start_information()
    assert info["route"][-1] == "L4"
    assert [(g["from"], g["to"]) for g in info["gaps"]] == [("L4", "L1")]
    assert example_log.current_room == "L1"
    assert example_log.door_state("L1", "N")["state"] == "locked"


def test_moves_after_a_gap_are_kept_but_not_joined_to_the_route():
    mem = memory([move(1, "A", "N", "B"), look(2, "C"), move(3, "C", "E", "D")])
    info = mem.get_start_information()
    assert info["route"] == ["A", "B"]
    assert [(m["from"], m["to"]) for m in info["moves"]] == [("A", "B"), ("C", "D")]


# 5: RETURN says nothing about doors
def test_return_moves_the_agent_but_does_not_open_doors():
    back = {"step": 3, "location_id": "B", "arrived_at": "A", "action": {"action": "RETURN"},
            "outcome": {"status": "success", "hops": 1, "route": ["B", "A"]}}
    mem = memory([move(1, "A", "N", "B"), move(2, "B", "S"), back])
    assert mem.door_state("B", "S")["state"] == "locked"
    assert mem.get_start_information()["route"] == ["A", "B", "A"]
    assert mem.current_room == "A"


# 6: a missing object is uncertain, not gone
def cup_belief(mem, color):
    return next(b for b in mem.beliefs if b.subject.get("attributes", {}).get("color") == color)


def test_missing_object_becomes_uncertain_then_known_again():
    mem = memory([look(8, "L5", ("cup", {"color": "red"})), look(20, "L5")])
    cup = cup_belief(mem, "red")
    assert (cup.status, cup.confidence, cup.last_confirmed) == ("unknown", 0.5, 8)
    assert cup.counterexamples == ["step:20"]
    mem.add_event(look(21, "L5", ("cup", {"color": "red"})))
    assert (cup.status, cup.last_confirmed) == ("known", 21)
    assert cup.counterexamples == ["step:20"]


def test_different_coloured_cup_is_a_different_object():
    mem = memory([look(1, "L5", ("cup", {"color": "red"})), look(2, "L5", ("cup", {"color": "blue"}))])
    assert cup_belief(mem, "red").status == "unknown"
    assert cup_belief(mem, "blue").status == "known"


# simple lookups
def test_failed_actions(example_log):
    assert [(f["step"], f["location_id"], f["reason"]) for f in example_log.failed_actions()] == [
        (4, "L1", "door_locked")]


def test_visited_and_last_seen(example_log):
    assert example_log.visited() == ["L0", "L1", "L3", "L5", "L4", "L7"]
    assert example_log.last_seen_at("L5")["step"] == 9
    assert example_log.last_seen_at("L99") is None


def test_cup_later_called_a_mug_is_the_same_object():
    mem = memory([look(1, "L5", ("cup", {"color": "red"})), look(2, "L5", ("mug", {"color": "red"}))])
    cups = [b for b in mem.beliefs if b.subject["type"] == "object"]
    assert len(cups) == 1
    assert cups[0].supporting == ["step:1", "step:2"]


def cup_colors(mem):
    return sorted(b.subject["attributes"].get("color", "unknown") for b in mem.beliefs
                  if b.subject.get("label") == "cup")


@pytest.mark.parametrize("hidden_first", [True, False])
def test_half_hidden_cup_does_not_take_the_red_cups_place(hidden_first):
    seen = [("cup", {}), ("cup", {"color": "red"})]
    mem = memory([look(1, "L5", ("cup", {"color": "red"})),
                  look(2, "L5", *(seen if hidden_first else reversed(seen)))])
    assert cup_colors(mem) == ["red", "unknown"]
    # inspecting the hidden cup fills in its colour and doesn't add a third cup
    mem.add_event(look(3, "L5", ("cup", {"color": "blue"}), ("cup", {"color": "red"})))
    assert cup_colors(mem) == ["blue", "red"]
