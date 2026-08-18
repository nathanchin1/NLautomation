# Scenarios — MiniWoB++ candidate tasks

Candidate tasks for the mock UI target (see [target-env/README.md](target-env/README.md) for
environment setup). Selected by inspecting the registered `browsergym/miniwob.*` task set
(125 tasks total) and sampling each candidate's generated goal text across several resets.
No custom test data was built — these are MiniWoB++'s own built-in/generated tasks and goals.

Selection criteria: more than a single click, and preferring form filling, multiple UI controls,
selecting/searching, changing input values, and multi-step interaction — chosen to stand in for
the assignment's "search → detail → action" and "multi-field form → confirmation" flow shapes.

## How these were inspected

Each task was reset 3× via `gym.make("browsergym/miniwob.<name>", headless=True)` and
`obs["goal"]` was read to see how the natural-language goal (and its embedded target values)
varies per episode. Success/failure mechanics were confirmed empirically: `env.step(...)`
returns `(obs, reward, terminated, truncated, info)`, and MiniWoB's own JS checks the DOM against
the internally-generated target state — `reward == 1.0` and `terminated == True` on success,
`reward <= 0` and `terminated == True` on timeout/incorrect completion. No custom success logic
was written; this is the benchmark's built-in signal.

---

## 1. `login-user`

- **Environment name**: `browsergym/miniwob.login-user`
- **Example NL instruction**: `Enter the username "deneen" and the password "3F" into the text fields and press login.`
- **What changes between runs**: the generated username and password strings (varying length/characters each episode).
- **Success**: both text fields contain the exact generated values and the login button was
  pressed — MiniWoB reports `reward=1.0`, `terminated=True`.
- **Why chosen**: simplest multi-field form baseline — two distinct controls (username field,
  password field) plus a submit action. Good first target to validate the discovery loop and
  artifact schema (typed inputs, checkpoint) before tackling more complex forms.

## 2. `search-engine`

- **Environment name**: `browsergym/miniwob.search-engine`
- **Example NL instruction**: `Use the textbox to enter "Truman" and press "Search", then find and click the 3rd search result.`
- **What changes between runs**: the search query string, and which result rank (1st, 2nd, 3rd, …) must be clicked.
- **Success**: the search was executed and the correctly-ranked result link was clicked —
  `reward=1.0`, `terminated=True`.
- **Why chosen**: directly analogous to a "look up member 12345" style flow — search →
  results list → select the right item. Closest match to the PDF's own example goal.

## 3. `email-inbox-forward`

- **Environment name**: `browsergym/miniwob.email-inbox-forward`
- **Example NL instruction**: `Find the email by Gisella and forward that email to Stevena.`
- **What changes between runs**: the sender name to locate in the inbox list, and the
  recipient name to forward to.
- **Success**: the correct email (matched by sender) was opened and forwarded to the correct
  recipient — `reward=1.0`, `terminated=True`.
- **Why chosen**: a search → detail → action sequence (scan/find a record in a list, open it,
  perform an action on it) — structurally close to a servicing task like "find member X's
  request and process it."

## 4. `book-flight`

- **Environment name**: `browsergym/miniwob.book-flight`
- **Example NL instruction**: `Book the cheapest one-way flight from: RDD to: Cincinnati, OH on 10/26/2016.`
- **What changes between runs**: origin, destination, date, and the sort criterion
  (cheapest vs. shortest).
- **Success**: the flight matching the requested sort criterion was selected and the booking
  was completed — `reward=1.0`, `terminated=True`.
- **Why chosen**: the deepest multi-field form + confirmation-step flow among the candidates —
  multiple inputs, a sort/selection decision, and a final confirmation — closest analog to
  "open a new sub-account for this member and reach the confirmation screen."

---

## Not yet decided

Which one (or more) of these becomes the actual discovery-run target is a later decision, not
made here. This document only narrows the candidate pool from MiniWoB++'s 125 built-in tasks
down to 4 that exercise more-than-single-click, multi-step interaction.

---

# Initial demo scenarios

Five scenario shapes the eventual system should demonstrate, defined against the four tasks
above. These are definitions only — no discovery, artifact, or replay logic exists yet
(see [REQUIREMENTS.md](REQUIREMENTS.md)).

### 1. Discovery success

LLM eventually completes one selected MiniWoB++ task.

- **Task**: `login-user`.
- **Shape**: goal `Enter the username "X" and the password "Y" into the text fields and press
  login.` is handed to the LLM-driven observe → decide → act loop with no scripted actions. The
  loop runs against the live environment until MiniWoB reports `reward=1.0, terminated=True`.
- **Why this task**: simplest of the four (two fields + submit) — the right first target to
  prove the discovery loop itself works before layering on more complex flows.

### 2. Parameterized variation

Same task type with different generated/input values.

- **Task**: `search-engine`.
- **Shape**: the recorded capability is invoked twice with different typed inputs — a different
  search query string and a different target result rank each time (e.g. `query="Truman",
  rank=3` vs. `query="Rex", rank=2`) — matching how the query/rank vary across MiniWoB's own
  generated episodes. Demonstrates that the artifact's typed input parameters, not a
  re-discovery, account for the variation.
- **Why this task**: `search-engine`'s goal already varies along two independent dimensions
  (query text, result rank), making it a clean minimal case for parameterization.

### 3. Replay success

Saved workflow later executes against another compatible task instance.

- **Task**: `login-user` (paired with scenario 1's discovery run).
- **Shape**: the artifact recorded during the scenario 1 discovery run is replayed — without the
  LLM in the loop — against a **freshly reset** `login-user` instance (a new episode, with its
  own newly-generated username/password supplied as the artifact's input parameters). Replay
  must reach `reward=1.0, terminated=True` on this new instance, not just the one it was
  recorded on.
- **Why this task**: reusing scenario 1's target keeps the discovery → artifact → replay thread
  end-to-end on a single capability, which is the core vertical slice the assignment asks for.

### 4. Failure

Incorrect/unexpected state is detected rather than reported as success.

- **Task**: `search-engine`.
- **Shape**: replay is run with a deliberately wrong parameter (e.g. the artifact is told to
  click the 2nd result when the task's actual target is the 3rd). MiniWoB reports `reward<=0` /
  the checkpoint condition is not met. The system must surface this as a detected failure in its
  result contract, not as a false "success."
- **Why this task**: `search-engine`'s rank-based target makes "clicked the wrong thing" trivial
  to induce on demand, without needing fault injection.

### 5. Timeout / dead-end

Discovery stops when it cannot safely complete the task.

- **Task**: `book-flight`.
- **Shape**: run LLM-driven discovery against `book-flight` (the most complex of the four —
  multi-field form, a sort decision, a confirmation step) with a deliberately tight step/time
  budget. When the budget is exhausted before the goal is met, discovery must stop cleanly and
  report a dead-end/timeout outcome rather than looping indefinitely or guessing at a
  false success.
- **Why this task**: `book-flight`'s depth gives discovery the most opportunity to stall or
  wander, making a bounded-budget stop condition easy to exercise.

---

## Explicitly out of scope for now

The PDF's full error taxonomy — validation errors, "record not found" outcomes, permission
denials, unexpected dialogs, session timeouts/slowness, and outright application errors — is
**not** being mapped to MiniWoB++ tasks yet. Whether MiniWoB++'s built-in reward/failure signal
is sufficient to demonstrate those cases, or whether lightweight fault injection or a second
local test surface is needed, is an open decision for later.
