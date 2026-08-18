# target-env — BrowserGym + MiniWoB++ (mock UI target)

An isolated Python environment used only to run BrowserGym's MiniWoB++ task suite as the
initial mock target application. Separate from the main project's language/tooling
(Node.js/TypeScript) — this exists purely to stand up a browser-based UI to automate against.

## Setup

```bash
# 1. Create the isolated venv (Python 3.11 — Playwright's pinned greenlet==3.0.3
#    has no prebuilt wheel for Python 3.13, so avoid 3.13 here)
python3.11 -m venv target-env/.venv
target-env/.venv/bin/pip install -r target-env/requirements.txt

# 2. Install the Chromium browser binary Playwright drives
target-env/.venv/bin/playwright install chromium

# 3. Get the MiniWoB++ HTML task files (browsergym-miniwob ships the gym
#    registration code only, not the task HTML — these are served locally)
git clone https://github.com/Farama-Foundation/miniwob-plusplus.git target-env/miniwob-plusplus

# 4. Point MINIWOB_URL at the local task files and run the smoke test
export MINIWOB_URL="file://$(pwd)/target-env/miniwob-plusplus/miniwob/html/miniwob/"
target-env/.venv/bin/python target-env/smoke_test.py
```

Expected output:

```
browser launched OK
task goal: Click the button.
browser closed OK
```

## Manual validation (reset → observe → act → reward/status → reset)

`validate_env.py` exercises the full Gym-style interaction cycle against the `login-user`
task using scripted/hardcoded actions (not an LLM), to manually confirm the environment
works before any automation logic is built:

```bash
# headless
target-env/.venv/bin/python target-env/validate_env.py

# with a visible browser window
HEADLESS=false target-env/.venv/bin/python target-env/validate_env.py
```

It prints, in order: the natural-language goal, the current accessibility-tree observation,
the result (reward/terminated/error) of each `fill`/`click` action, the success outcome, and
confirms that resetting again yields a fresh usable task instance with a new goal.

## Notes

- `target-env/.venv/` and `target-env/miniwob-plusplus/` are git-ignored — both are
  reproducible from this README and are not project source.
- `smoke_test.py` and `validate_env.py` only verify the environment; neither contains the
  LLM discovery controller, artifact creation, replay engine, policy system, error handling,
  or human handoff — those don't exist yet.
