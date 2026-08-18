# NLautomation

Computer-Use Automation System — interface.ai take-home. See [REQUIREMENTS.md](REQUIREMENTS.md)
for the assignment checklist and [SCENARIOS.md](SCENARIOS.md) for the candidate mock-UI tasks.

## Overview

TODO: describe what this project does (fill in once the agent/artifact/replay system exists).

## Target/testing environment: BrowserGym + MiniWoB++

Before any automation logic is built, the mock UI target environment (BrowserGym driving
MiniWoB++ tasks) was set up and manually validated in isolation. See
[target-env/README.md](target-env/README.md) for full setup details.

**Status:** this is only the target/testing environment. It is not, and does not replace, the
eventual LLM discovery controller, artifact creation, deterministic replay engine, policy
system, error handling, or human handoff — none of those exist yet.

### Setup

```bash
python3.11 -m venv target-env/.venv
target-env/.venv/bin/pip install -r target-env/requirements.txt
target-env/.venv/bin/playwright install chromium
git clone https://github.com/Farama-Foundation/miniwob-plusplus.git target-env/miniwob-plusplus
export MINIWOB_URL="file://$(pwd)/target-env/miniwob-plusplus/miniwob/html/miniwob/"
```

### Run

```bash
# Headless smoke test: confirms the browser launches and a task loads
target-env/.venv/bin/python target-env/smoke_test.py

# Manual validation: full reset -> observe -> act -> reward/status -> reset cycle
# against the login-user task. Set HEADLESS=false to watch it in a visible browser window.
HEADLESS=false target-env/.venv/bin/python target-env/validate_env.py
```

`validate_env.py` exercises BrowserGym's standard Gym-style interaction pattern end to end:

```
reset environment
→ observe task (natural-language goal + accessibility tree/state)
→ perform action (fill/click, via bid-addressed elements)
→ receive new observation/reward/status
→ reset again → confirms a fresh, usable task instance
```

## Getting started

TODO: add setup instructions for the main automation system once it exists.
