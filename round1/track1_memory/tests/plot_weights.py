"""Try every set of retrieval weights in steps of 0.05 and plot how many scenarios pass.

    python tests/plot_weights.py      # writes tests/weights.svg and tests/weights.csv

Only the weights change. The cutoff stays at 0.45 and memory.py is not edited.
"""
import json

from evaluate import HERE, memory, run
from memory import Memory

STEPS = 20                                       # 20 steps of 0.05
CELL, LEFT, TOP, GAP = 24, 70, 116, 90
COLOURS = {7: ("#84b9f3", "#191919"), 8: ("#338ced", "#191919"),    # passed: (fill, number)
           9: ("#1b64be", "#ffffff"), 10: ("#0e3d7e", "#ffffff")}
INK, GREY = "#191919", "#666666"


def measure():
    """-> [(room, objects, supplied passed, own passed)], weights counted in steps"""
    sets = [json.loads((HERE / f"scenarios_{s}.json").read_text(encoding="utf-8")) for s in ("supplied", "own")]
    chosen, rows = dict(memory.WEIGHTS), []
    for room in range(1, STEPS - 1):
        for objects in range(1, STEPS - room):
            weights = (room, objects, STEPS - room - objects)
            memory.WEIGHTS.update(zip(("room", "objects", "mission"), (w / STEPS for w in weights)))
            rows.append((room, objects, *(sum(r["passed"] for r in run(Memory, s)) for s in sets)))
    memory.WEIGHTS.update(chosen)
    return rows, (round(chosen["room"] * STEPS), round(chosen["objects"] * STEPS)), [len(s) for s in sets]


def text(x, y, words, size=13, colour=INK, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" text-anchor="{anchor}" {extra}>{words}</text>'


def panel(rows, column, title, left, ours):
    n, bottom = STEPS - 2, TOP + (STEPS - 2) * CELL
    out = [text(left, TOP - 14, title, 15, extra='font-weight="600"')]
    for row in rows:
        room, objects, passed = row[0], row[1], row[column]
        x, y = left + (objects - 1) * CELL, bottom - room * CELL
        fill, ink = COLOURS[passed]
        out.append(f'<rect x="{x + 1}" y="{y + 1}" width="{CELL - 2}" height="{CELL - 2}" rx="2" fill="{fill}"/>')
        out.append(text(x + CELL / 2, y + 16, passed, 11, ink, "middle"))
    x, y = left + (ours[1] - 1) * CELL, bottom - ours[0] * CELL
    out.append(f'<rect x="{x - 1}" y="{y - 1}" width="{CELL + 2}" height="{CELL + 2}" rx="3" fill="none" '
               f'stroke="#ffffff" stroke-width="5"/><rect x="{x - 1}" y="{y - 1}" width="{CELL + 2}" '
               f'height="{CELL + 2}" rx="3" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    for step in range(2, n + 1, 2):
        out.append(text(left + (step - 0.5) * CELL, bottom + 18, f"{step / STEPS:.1f}", 12, GREY, "middle"))
        out.append(text(left - 8, bottom - (step - 0.5) * CELL + 4, f"{step / STEPS:.1f}", 12, GREY, "end"))
    out.append(text(left + n * CELL / 2, bottom + 40, "Weight on objects", 13, GREY, "middle"))
    middle = TOP + n * CELL / 2
    out.append(text(left - 42, middle, "Weight on room type", 13, GREY, "middle",
                    f'transform="rotate(-90 {left - 42} {middle})"'))
    return out


def draw(rows, ours, totals):
    n = STEPS - 2
    second = LEFT + n * CELL + GAP
    width, height = second + n * CELL + 24, TOP + n * CELL + 78
    best = max(r[3] for r in rows)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
           f'height="{height}" font-family="system-ui, Segoe UI, Arial, sans-serif" role="img">',
           f"<title>Scenarios passed for {len(rows)} sets of retrieval weights</title>",
           f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
           text(LEFT, 34, f"No set of weights passes more than {best} of my {totals[1]} scenarios", 20,
                extra='font-weight="600"'),
           text(LEFT, 58, f"Each cell is one of {len(rows)} sets of weights. The mission gets whatever is left, "
                          "so the three always add up to 1.", 13, GREY)]
    out += panel(rows, 2, f"Supplied cases passed, out of {totals[0]}", LEFT, ours)
    out += panel(rows, 3, f"My scenarios passed, out of {totals[1]}", second, ours)
    for left in (LEFT, second):   # key, in the empty corner where the weights would add up to more than 1
        x, y = left + 11.5 * CELL, TOP + 10
        out.append(text(x, y + 6, "Scenarios passed", 12, GREY))
        for i, (passed, (fill, ink)) in enumerate(COLOURS.items()):
            out.append(f'<rect x="{x + i * CELL + 1}" y="{y + 15}" width="{CELL - 2}" height="{CELL - 2}" rx="2" fill="{fill}"/>')
            out.append(text(x + (i + 0.5) * CELL, y + 30, passed, 11, ink, "middle"))
        out.append(f'<rect x="{x + 1}" y="{y + 50}" width="{CELL - 4}" height="{CELL - 4}" rx="3" fill="none" stroke="{INK}" stroke-width="2.5"/>')
        out.append(text(x + 30, y + 65, "Weights I use", 12, GREY))
    return "\n".join([*out, "</svg>"]) + "\n"


if __name__ == "__main__":
    rows, ours, totals = measure()
    (HERE / "weights.svg").write_text(draw(rows, ours, totals), encoding="utf-8")
    lines = ["room,objects,mission,supplied_passed,own_passed"]
    lines += [f"{r / STEPS},{o / STEPS},{(STEPS - r - o) / STEPS},{s},{w}" for r, o, s, w in rows]
    (HERE / "weights.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    mine = next(r for r in rows if r[:2] == ours)
    best = max(s + w for _, _, s, w in rows)
    print(f"{len(rows)} sets of weights. Mine: {mine[2]}/{totals[0]} supplied, {mine[3]}/{totals[1]} own.")
    print(f"Best total: {best}, reached by", [(r / STEPS, o / STEPS, (STEPS - r - o) / STEPS)
                                              for r, o, s, w in rows if s + w == best])
