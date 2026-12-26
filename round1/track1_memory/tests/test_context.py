"""get_context: comparing prior lessons with this run. Expected answers come from the agreed design."""
import copy
import json
import sys
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DATA / "starter"))
from memory import Memory, load_events  # noqa: E402

QUERIES = {q["id"]: q["situation"] for q in json.loads((DATA / "test_situations.json").read_text())}


def memory(log):
    mem = Memory(DATA / "prior_experiences.json")
    for event in load_events(DATA / log):
        mem.add_event(event)
    return mem


@pytest.fixture
def example():
    return memory("current_run_example.jsonl")


@pytest.fixture
def conflict(example):
    return example.get_context({"location_id": "L1", **QUERIES["q3_conflict"]})


@pytest.fixture
def door_now():
    return memory("current_run_door_changes.jsonl").get_context({"location_id": "L1"})


def pairs(context, kind):
    return {(c["prior"]["source"], c["about"], c["current"]["source"])
            for c in context["conflicts"] if c["kind"] == kind}


def about(context):
    return [u["about"] for u in context["unknowns"]]


# 1: conflicts about doors and about rooms
def test_door_conflicts_name_both_sources(conflict):
    assert pairs(conflict, "door") == {("exp_001", "door N of L1", "step:4"),
                                       ("exp_010", "door N of L1", "step:4")}


def test_room_conflicts_are_marked_as_guesses(conflict):
    assert ("exp_007", "room E of L1", "step:3") in pairs(conflict, "room")
    assert "exp_002" in {source for source, _, _ in pairs(conflict, "room")}
    assert {c["current"]["status"] for c in conflict["conflicts"] if c["kind"] == "room"} == {"inferred"}


# 2: the old lesson is not changed
def test_asking_changes_nothing(example):
    before = copy.deepcopy(example.__dict__)
    example.get_context({"location_id": "L1", **QUERIES["q3_conflict"]})
    assert example.__dict__ == before


# 3: agrees, differs, untested
def test_each_lesson_is_labelled(conflict):
    relation = {p["id"]: p["relation"] for p in conflict["prior"]}
    assert relation["exp_001"] == "differs"
    assert relation["exp_009"] == "agrees"
    assert relation["exp_017"] == "untested"


def test_lesson_about_another_kind_of_room_is_not_compared(example):
    context = example.get_context({"location_id": "L1", "location_type": "hallway",
                                   "visible": ["sofa"], "glimpses": {"N": []}, "mission": "find cup"})
    assert {p["id"]: p["relation"] for p in context["prior"]}["exp_021"] == "untested"


def test_a_failure_that_was_not_a_lock_says_nothing_about_the_door(example):
    """exp_012 failed because a sign was misread, so it can't agree that north is locked."""
    context = example.get_context({"location_id": "L1", "location_type": "hallway",
                                   "visible": ["sign"], "mission": "avoid kitchen"})
    assert {p["id"]: p["relation"] for p in context["prior"]}["exp_012"] == "untested"


# 4: this room, plus objects the mission names
def test_only_this_room_and_mission_objects(conflict):
    objects = {f["fact"]: f["source"] for f in conflict["current_run"] if f["type"] == "object"}
    assert objects == {"green plant is in L1": "step:5", "red cup is in L5": "step:9"}


def test_no_mission_means_this_room_only(door_now):
    assert {f["location"] for f in door_now["current_run"] if f["type"] == "object"} == {"L1"}


# 5: remembered exits and glimpses are used
def test_remembered_glimpses_bring_up_the_kitchen_lesson(conflict):
    assert "exp_022" in [p["id"] for p in conflict["prior"]]
    east = next(f for f in conflict["current_run"] if f["type"] == "glimpse" and f["direction"] == "E")
    assert (east["seen"], east["status"], east["source"]) == (["counter", "fridge", "sink"], "known", "step:3")
    assert east["looks_like"] == {"room_type": "kitchen", "status": "inferred"}


def test_a_fresh_view_beats_memory(example):
    context = example.get_context({"location_id": "L1", "step": 13, **QUERIES["q3_conflict"],
                                   "last_outcome": {"status": "success", "glimpses": {"E": ["sofa"]}}})
    east = next(f for f in context["current_run"] if f["type"] == "glimpse")
    assert (east["looks_like"]["room_type"], east["source"]) == ("living_room", "step:13")
    assert "exp_007" not in {source for source, _, _ in pairs(context, "room")}


# 6 and demo 7: no guessing the room type, but the door is answered in full
def test_door_now(door_now):
    north = next(f for f in door_now["current_run"] if f["type"] == "door" and f["direction"] == "N")
    assert (north["state"], north["source"]) == ("locked", "step:9")
    assert [h["state"] for h in north["history"]] == ["locked", "open", "locked"]
    assert door_now["prior"] == []
    assert about(door_now) == ["exits of L1", "location_type", "mission"]


def test_door_now_with_the_full_question():
    context = memory("current_run_door_changes.jsonl").get_context(QUERIES["q6_door_now"])
    assert pairs(context, "door") == {("exp_001", "door N of L1", "step:9"), ("exp_010", "door N of L1", "step:9")}
    assert pairs(context, "room") == {("exp_002", "room W of L1", "step:5")}


# 7: unknowns
def test_untried_exit_is_unknown(conflict):
    assert about(conflict) == ["door E of L1"]


@pytest.mark.parametrize("exits", [["E", "N"], [{"direction": "E", "doorway": True}, {"direction": "N"}]])
def test_both_exit_formats_work(exits):
    context = Memory(DATA / "prior_experiences.json").get_context({"location_id": "X", "exits": exits})
    assert about(context)[:2] == ["door N of X", "door E of X"]


def test_simulator_observation_works(example):
    context = example.get_context({
        "step": 12, "location_id": "L1", "pose": {"x": 0, "y": 4, "heading": "S"}, "last_action": None,
        "last_outcome": None, "exits": [{"direction": "E", "doorway": True}], "actions_remaining": 48,
        "detections": [{"det_id": "d0", "label": "plant"}], "done": False})
    json.dumps(context)
    assert "door E of L1" in about(context)
