# Curio Round 1: agent memory (Track 1)

A memory for an agent exploring a house. It finds relevant lessons from earlier houses, remembers what happened in this run, and shows both with their sources when they disagree. Plain Python, no model.

- **Write-up:** [writeup.md](writeup.md)
- **Screen recording:** [watch on Google Drive](https://drive.google.com/file/d/1ZVUF1jRdrGk6q8wv5OdZAQrolxiW6R8K/view?usp=sharing)
- **Code:** [round1/track1_memory/starter/memory.py](round1/track1_memory/starter/memory.py)

## Set up

Needs Python 3.10 or newer. Tested with Python 3.11.9 on Windows 11. Run these from the repository root.

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python smoke_test.py
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python smoke_test.py
```

`requirements-dev.txt` installs Pillow and pytest. The memory itself uses only the standard library.

## Run

With the virtual environment active, from `round1/track1_memory`:

```bash
cd round1/track1_memory
python starter/run_demos.py            # writes outputs/demo_*.json
python -m pytest -q tests              # 60 pass, 1 expected failure
python tests/evaluate.py               # results and ablation, writes tests/results.json
python tests/evaluate.py --failures    # also shows what each failed scenario returned
python tests/plot_weights.py           # tries 171 sets of weights, writes tests/weights.svg and .csv
```

## Results

| | Supplied cases | My scenarios |
|---|---|---|
| Full memory | 10/10 | 9/13 (8/13 on the first run) |

All eight required demos run. The [write-up](writeup.md) covers the ablation and three failures.

## Where things are

| Path | What it is |
|---|---|
| `round1/track1_memory/starter/memory.py` | The memory |
| `round1/track1_memory/outputs/` | Demo outputs |
| `round1/track1_memory/tests/` | Tests, scenarios with their answers, and the results script |
| `DECISIONS.md`, `DEVLOG.md` | Decisions with rejected options, and the daily log |
| `AI_USE.md`, `CLAUDE.md`, `agent/` | How the AI agent was used, its instructions, setup and logs |
| `KIT_README.md` | The kit's original README |

The kit's folder layout is unchanged.

## Interface changes

No fields were renamed or removed. These were added:

- `get_start_information()` also returns `moves` (every real move) and `gaps` (jumps in the log with no recorded move). `route` stops at the first gap.
- `get_context()` also reads `location_type` and `mission` from the observation, if they are given. Entries in all four lists are dictionaries.
- `Belief` has four more fields: `subject`, `value`, `last_confirmed` and `superseded_by`.
- `door_state(room, direction)` is a new function that returns a door's current state and history.

## Not finished

- **No `load()`.** `save()` writes events and beliefs, but nothing reads them back yet.
- **Room type:** simulator observations don't include it, so few old lessons match in that format. This is failure 3 in the write-up.
- **General lessons** from `consolidate()` are stored as beliefs but not returned by `get_context()`.
