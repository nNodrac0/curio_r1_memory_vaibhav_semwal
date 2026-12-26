"""Turning repeated experiences into lessons. Expected answers come from the agreed design."""
import sys
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DATA / "starter"))
from memory import Memory, load_events  # noqa: E402


def lessons(mem, **kw):
    """Lessons by their main word."""
    return {next(w for w in ("kitchen", "saucer", "storage") if w in b.fact): b for b in mem.consolidate(**kw)}


@pytest.fixture
def mem():
    return Memory(DATA / "prior_experiences.json")


def experience(room, visible, tags=(), outcome="success", times=1, house="house_C"):
    return {"id": "exp_new", "environment": house, "outcome": outcome, "lesson": "", "tags": list(tags),
            "situation": {"location_type": room, "visible": visible, "mission": "find cup"},
            "action": {"action": "EXPLORE"}, "times_observed": times, "last_seen": "2026-12-10"}


@pytest.mark.parametrize("name, agree, against, confidence", [
    ("kitchen", ["exp_002", "exp_022"], [], 0.89),
    ("saucer", ["exp_003", "exp_013", "exp_019"], ["exp_008", "exp_014"], 0.73),
    ("storage", ["exp_005", "exp_018"], [], 0.83)])
def test_supplied_lessons(mem, name, agree, against, confidence):
    lesson = lessons(mem)[name]
    assert (lesson.supporting, lesson.counterexamples, lesson.confidence) == (agree, against, confidence)
    assert (lesson.persistence, lesson.kind, lesson.status) == ("persistent", "inferred", "inferred")


def test_no_lesson_about_doors(mem):
    assert len(lessons(mem)) == 3
    assert not any("door" in b.fact.lower() or "north" in b.fact.lower() for b in mem.consolidate())


def test_support_from_one_house_is_pointed_out(mem):
    found = lessons(mem)
    assert "All support is from house_A" in found["saucer"].subject["note"]
    assert found["saucer"].subject["houses_against"] == ["house_B"]
    assert "All support" not in found["storage"].subject["note"]


def test_a_counterexample_lowers_confidence_and_is_kept(mem):
    before = lessons(mem)["kitchen"].confidence
    mem.prior.append(experience("garage", ["fridge"], times=2))
    after = lessons(mem)["kitchen"]
    assert after.confidence == 0.73 < before
    assert after.counterexamples == ["exp_new"]


def test_fridge_seen_from_a_hallway_says_nothing_about_which_room(mem):
    mem.prior.append(experience("corridor", ["fridge"], times=9))
    assert lessons(mem)["kitchen"].confidence == 0.89


def test_too_little_support_gives_no_lesson(mem):
    assert set(lessons(mem, min_support=5)) == {"kitchen", "saucer"}
    assert mem.consolidate(min_support=8) == []


def test_running_twice_does_not_duplicate(mem):
    mem.consolidate()
    mem.consolidate()
    assert len(mem.beliefs) == 3


def test_todays_run_changes_no_lesson_and_lessons_change_no_facts(mem):
    before = [b.confidence for b in mem.consolidate()]
    for event in load_events(DATA / "current_run_example.jsonl"):
        mem.add_event(event)
    facts = [b for b in mem.beliefs if b.subject["type"] != "lesson"]
    assert [b.confidence for b in mem.consolidate()] == before
    assert [b for b in mem.beliefs if b.subject["type"] != "lesson"] == facts
    assert mem.door_state("L1", "N")["state"] == "locked"
