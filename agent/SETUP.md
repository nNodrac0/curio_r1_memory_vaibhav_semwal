# Agent setup

## Tools
- Agent and model: Claude Code (desktop app), Claude Opus 5.6 (`claude-opus-5-6`)
- Editor and extensions: VS Code with Python, Pylance, Python Debugger and Python Environments (all from Microsoft). GitHub Theme and Live Server were also installed but are not needed.
- Python version: 3.11.9 on Windows 11

## Recreate the environment
From a fresh clone, in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python smoke_test.py
```

## Agent instructions and config

| file | what it tells the agent |
|---|---|
| `CLAUDE.md` | Project scope, working rules, record keeping and commands |

## Logs
Raw session logs are in `agent/logs/`, with secrets and personal details replaced by `[REDACTED]`.

## Screen recording
Link: https://drive.google.com/file/d/1ZVUF1jRdrGk6q8wv5OdZAQrolxiW6R8K/view?usp=sharing
