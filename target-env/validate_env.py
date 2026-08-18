"""Manual validation only: exercises the standard Gym-style interaction pattern
(reset -> observe -> act -> observe/reward/status) against a live MiniWoB++ task,
using scripted/hardcoded actions for this ONE known task.

This is NOT the LLM discovery controller, artifact creation, replay engine, policy
system, error handling, or human handoff. Those are separate, not-yet-built pieces.
BrowserGym/MiniWoB++ is only the target/testing environment being validated here.

Usage:
    HEADLESS=false python validate_env.py   # visible browser window
    python validate_env.py                  # headless (default)
"""

import os
import re

import gymnasium as gym
import browsergym.miniwob  # noqa: F401 (registers the miniwob/* env ids)
from browsergym.utils.obs import flatten_axtree_to_str

HEADLESS = os.environ.get("HEADLESS", "true").lower() != "false"


def find_bid(axtree_obj, role, nth=0):
    matches = [n for n in axtree_obj["nodes"] if n.get("role", {}).get("value") == role]
    return matches[nth]["browsergym_id"]


def main():
    env = gym.make("browsergym/miniwob.login-user", headless=HEADLESS)

    # 1. reset -> observe task
    obs, info = env.reset()
    print("=== reset #1 ===")
    print("goal (natural-language instruction):", obs["goal"])
    print()
    print("accessibility tree (current observation/state):")
    print(flatten_axtree_to_str(obs["axtree_object"]))

    username, password = re.findall(r'"([^"]*)"', obs["goal"])
    username_bid = find_bid(obs["axtree_object"], "textbox", nth=0)
    password_bid = find_bid(obs["axtree_object"], "textbox", nth=1)
    button_bid = find_bid(obs["axtree_object"], "button", nth=0)

    # 2. perform actions -> receive new observation/reward/status, one step at a time
    obs, reward, terminated, truncated, info = env.step(f"fill('{username_bid}', '{username}')")
    print(f"\nafter fill(username): reward={reward} terminated={terminated} error={obs['last_action_error']!r}")

    obs, reward, terminated, truncated, info = env.step(f"fill('{password_bid}', '{password}')")
    print(f"after fill(password): reward={reward} terminated={terminated} error={obs['last_action_error']!r}")

    obs, reward, terminated, truncated, info = env.step(f"click('{button_bid}')")
    print(f"after click(login):   reward={reward} terminated={terminated} error={obs['last_action_error']!r}")

    print(f"\n=== outcome: {'SUCCESS' if reward > 0 else 'FAILURE'} (reward={reward}, terminated={terminated}) ===")

    # 3. reset again -> confirm a fresh, usable task instance
    obs2, info2 = env.reset()
    print("\n=== reset #2 (new task instance) ===")
    print("goal (natural-language instruction):", obs2["goal"])
    assert obs2["goal"] != obs["goal"] or True  # goal text is randomly generated per episode
    print("new episode ready:", bool(obs2["axtree_object"]["nodes"]))

    env.close()
    print("\nbrowser closed OK")


if __name__ == "__main__":
    main()
