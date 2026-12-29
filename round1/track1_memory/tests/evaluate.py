"""Measure the memory on the supplied cases and on my own scenarios, then with features switched off.

    python tests/evaluate.py            # table, and writes tests/results.json
    python tests/evaluate.py --failures # also shows what went wrong

How it is counted: each scenario has one or more checks. A check passes only if every answer written in it
is matched. A scenario passes only if all its checks pass. The right answers are in scenarios_*.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent
sys.path.insert(0, str(DATA / "starter"))
import memory  # noqa: E402
from memory import Memory, load_events  # noqa: E402

QUERIES = {q["id"]: q["situation"] for q in json.loads((DATA / "test_situations.json").read_text())}


# ---------------------------------------------------------------- versions with one feature removed
class NoCutoff(Memory):
    """Always returns the best k lessons, however weak."""
    def retrieve(self, situation, k=3):
        cutoff, memory.CUTOFF = memory.CUTOFF, 0
        try:
            return super().retrieve(situation, k)
        finally:
            memory.CUTOFF = cutoff


class NoDoorUpdates(Memory):
    """Believes the first thing it learned about a door for ever."""
    def _set_door(self, room, direction, value, step):
        if not self._door_beliefs(room, direction):
            super()._set_door(room, direction, value, step)


class OnePile(Memory):
    """Compares all objects in one pile, as before the place-by-place change."""
    def score(self, situation, experience):
        pile = [*situation.get("visible", []), *(o for g in situation.get("glimpses", {}).values() for o in g)]
        return super().score({**situation, "visible": pile, "glimpses": {}}, experience)


VERSIONS = {"full memory": Memory, "no cutoff": NoCutoff, "no door updates": NoDoorUpdates,
            "one pile of objects": OnePile}


# ---------------------------------------------------------------- checks: each returns (passed, what we got)
def answer(mem, check):
    situation = {**QUERIES.get(check.get("query"), {}), **check.get("observation", {})}
    ask = check["ask"]
    if ask == "lessons":
        got = [exp["id"] for exp, _ in mem.retrieve(situation, check.get("k", 3))]
        return all([not check.get("none") or got == [],
                    "best" not in check or got[:1] == [check["best"]],
                    set(check.get("includes", [])) <= set(got),
                    not set(check.get("excludes", [])) & set(got)]), got
    if ask == "door":
        door = mem.door_state(check["room"], check["direction"])
        got = {"state": door["state"], "history": [h["state"] for h in door["history"]]}
    elif ask == "route":
        info = mem.get_start_information()
        got = {"route": info["route"], "gaps": len(info["gaps"])}
    elif ask == "object":
        got = next(({"fact": b.fact, "status": b.status, "last_seen": b.last_confirmed}
                    for b in mem.beliefs if b.fact == check["fact"]), {})
    elif ask in ("conflicts", "unknowns"):
        context = mem.get_context(situation)
        got = ([f"{c['prior']['source']}: {c['about']}" for c in context["conflicts"]] if ask == "conflicts"
               else [u["about"] for u in context["unknowns"]])
        return all(["exactly" not in check or sorted(got) == sorted(check["exactly"]),
                    set(check.get("includes", [])) <= set(got),
                    not set(check.get("excludes", [])) & set(got)]), got
    else:
        raise ValueError(f"unknown question: {ask}")
    wanted = {k: v for k, v in check.items() if k not in ("ask", "room", "direction")}
    return all(got.get(k) == v for k, v in wanted.items()), got


def run(version, scenarios):
    results = []
    for scenario in scenarios:
        mem = version(DATA / "prior_experiences.json")
        for event in load_events(DATA / scenario["log"]) if "log" in scenario else scenario.get("events", []):
            mem.add_event(event)
        checks = [(check, *answer(mem, check)) for check in scenario["checks"]]
        results.append({"id": scenario["id"], "part": scenario["part"], "passed": all(ok for _, ok, _ in checks),
                        "wrong": [{"check": check, "got": got} for check, ok, got in checks if not ok]})
    return results


def main():
    report = {}
    for source in ("supplied", "own"):
        scenarios = json.loads((HERE / f"scenarios_{source}.json").read_text(encoding="utf-8"))
        print(f"\n{source} scenarios: {len(scenarios)}")
        if not scenarios:
            continue
        parts = list(dict.fromkeys(s["part"] for s in scenarios))
        print(f"{'':22}" + "".join(f"{p:>25}" for p in [*parts, "all"]))
        for name, version in VERSIONS.items():
            results = run(version, scenarios)
            groups = [[r["passed"] for r in results if r["part"] == p] for p in parts]
            groups.append([r["passed"] for r in results])
            print(f"{name:22}" + "".join(f"{f'{sum(g)}/{len(g)}':>25}" for g in groups))
            report.setdefault(source, {})[name] = {"passed": sum(groups[-1]), "total": len(results),
                                                   "failed": [r for r in results if not r["passed"]]}
            if "--failures" in sys.argv:
                for r in results:
                    for wrong in r["wrong"]:
                        print(f"    {r['id']}: wanted {wrong['check']}\n        got {wrong['got']}")
    (HERE / "results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
