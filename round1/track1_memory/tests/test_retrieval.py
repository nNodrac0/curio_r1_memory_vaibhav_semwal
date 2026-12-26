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
