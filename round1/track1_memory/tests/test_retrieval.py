"""Finding relevant prior experiences. Expected answers come from the agreed design examples."""
import json
import sys
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DATA / "starter"))
from memory import CUTOFF, WEIGHTS, Memory  # noqa: E402

MEM = Memory(DATA / "prior_experiences.json")
QUERIES = {q["id"]: q["situation"] for q in json.loads((DATA / "test_situations.json").read_text())}


def ids(situation, k=3):
    return [exp["id"] for exp, _ in MEM.retrieve(situation, k)]


def score_of(exp_id, situation):
    return MEM.score(situation, next(e for e in MEM.prior if e["id"] == exp_id))[0]


@pytest.mark.parametrize("query, best", [
    ("q1_retrieve", "exp_003"), ("q2_kitchen_glimpse", "exp_022"),
    ("q3_conflict", "exp_001"), ("q4_occlusion", "exp_008")])
def test_best_match_for_supplied_queries(query, best):
    assert ids(QUERIES[query])[0] == best


def test_worked_example_from_the_design():
    assert score_of("exp_003", QUERIES["q1_retrieve"]) == pytest.approx(0.4 + 0.4 * 2 / 3 + 0.2, abs=0.001)


def test_garage_has_nothing_relevant():
    assert ids(QUERIES["q5_unknown"]) == []


def test_garage_with_a_cup_is_still_nothing():
    assert ids({"location_type": "garage", "visible": ["cup"], "mission": "find cup"}) == []


def test_one_clue_can_never_reach_the_cutoff():
    assert max(WEIGHTS.values()) < CUTOFF
    assert ids({"location_type": "hallway", "visible": ["painting"], "mission": "find printer"}) == ["exp_011"]


def test_corridor_matches_hallway():
    corridor = {"location_type": "corridor", "visible": ["doorway"], "mission": "find cup"}
    assert score_of("exp_007", corridor) == 1.0


def test_lesson_for_any_room_is_found_when_the_mission_fits():
    assert ids({"location_type": "study", "visible": ["desk"], "mission": "return to start"})[0] == "exp_016"


def test_ties_go_to_most_observed_then_newest():
    assert ids(QUERIES["q3_conflict"]) == ["exp_001", "exp_007", "exp_017"]


def test_k_none_returns_every_match():
    assert {"exp_009", "exp_010"} <= set(ids(QUERIES["q3_conflict"], k=None))


def test_missing_details_do_not_crash():
    assert ids({}) == []
    assert ids({"visible": ["fridge", "stove"], "mission": "find cup"}) == ["exp_002"]


# Objects are compared place by place in the same type of room, and as one pile otherwise
def hallway(**glimpses):
    return {"location_type": "hallway", "visible": ["plant", "doorway"], "glimpses": glimpses,
            "mission": "find cup"}


def test_clutter_next_door_does_not_weaken_a_perfect_match():
    cluttered = hallway(N=["fridge", "stove", "counter"], E=["sofa", "tv", "lamp"],
                        W=["desk", "bookshelf", "chair", "printer"])
    assert score_of("exp_001", cluttered) == 1.0


def test_clutter_does_not_hide_the_kitchen_warning():
    cluttered = hallway(N=["fridge", "sink"], E=["sofa", "tv", "lamp"],
                        W=["desk", "bookshelf", "chair", "printer", "box"])
    assert "exp_022" in ids(cluttered, k=None)


def test_one_object_next_door_is_not_a_perfect_match_for_another_room_type():
    garage = {"location_type": "garage", "visible": ["car"], "glimpses": {"E": ["sofa"], "N": ["box"]},
              "mission": "find cup"}
    assert ids(garage, k=None) == []


def test_unknown_room_type_still_uses_what_is_next_door():
    unknown = {"visible": ["plant"], "glimpses": {"E": ["fridge", "stove"]}, "mission": "find cup"}
    assert ids(unknown, k=None) == ["exp_002"]


@pytest.mark.xfail(strict=True, reason="known weakness: with nothing else in view, the sofa is the whole pile")
def test_empty_garage_with_a_sofa_next_door_matches_nothing():
    garage = {"location_type": "garage", "visible": [], "glimpses": {"E": ["sofa"]}, "mission": "find cup"}
    assert ids(garage, k=None) == []
