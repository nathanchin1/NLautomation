"""Smoke test only: confirms BrowserGym + MiniWoB++ can launch a browser and
step a task. No agent logic — see REQUIREMENTS.md for what comes next.
"""

import gymnasium as gym
import browsergym.miniwob  # noqa: F401 (registers the miniwob/* env ids)

env = gym.make("browsergym/miniwob.click-test", headless=True)
obs, info = env.reset()
print("browser launched OK")
print("task goal:", obs["goal"])
env.close()
print("browser closed OK")
