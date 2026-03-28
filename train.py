import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import gym
import drone_lander   # registers DroneLander-v0
from agent.dqn_agent import Agent
import utils

def train():
    env = gym.make("DroneLander-v0", render_mode="human")

    state_size = env.observation_space.shape[0]
    action_size = env.action_space.n
    agent = Agent(state_size, action_size, utils.SEED)

    for i in range(5):
        state, _ = env.reset()
        score = 0
        done = False
        truncated = False

        while not (done or truncated):
            action = agent.act(state, eps=0.1)
            next_state, reward, done, truncated, _ = env.step(action)
            agent.step(state, action, reward, next_state, done)
            state = next_state
            score += reward

        print(f"Episode {i+1} Score: {score:.2f}")

    env.close()

if __name__ == "__main__":
    train()
