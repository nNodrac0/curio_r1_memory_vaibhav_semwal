# Curio Round 1, Track 1 (memory)

Work in `round1/track1_memory/`. The main file is `starter/memory.py`.
Read `docs/interface_contract.md` before changing any input or output format.

## Working rules
- Discuss a design choice with me before writing code for it. I must be able to explain every line.
- Build one piece at a time, run it, and show me the result.
- Plain Python only. Ask before adding a dependency.
- Do not edit the supplied data files or `starter/run_demos.py`.
- Never read `layouts/*.json` from the memory code. That is the hidden map.
- Keep the signatures of `add_event`, `get_context` and `get_start_information`.
- Keep prior experience and current-run memory separate, and give every belief a source.
- Never delete contradicted evidence. Never present a guess as an observation.

## Records
- Add a dated `DEVLOG.md` entry each working day, including what broke.
- Add to `DECISIONS.md` only after I have made the decision.
- Small commits. Never squash or rewrite history.
- Raw session logs go in `agent/logs/`, changed only to replace secrets and personal details with `[REDACTED]`.

## Commands
Use the virtual environment, from the repository root:

    .venv\Scripts\python smoke_test.py
    cd round1\track1_memory
    ..\..\.venv\Scripts\python starter\run_demos.py
