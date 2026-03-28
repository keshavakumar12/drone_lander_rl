import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import gym
import numpy as np
import torch
import matplotlib.pyplot as plt
from collections import deque
import drone_lander
from agent.dqn_agent import Agent
import utils

def train(n_episodes=1000, max_t=500, eps_start=1.0, eps_end=0.01, eps_decay=0.995):
    """Deep Q-Learning training loop.
    
    Params
    ======
        n_episodes (int): maximum number of training episodes
        max_t (int): maximum number of timesteps per episode
        eps_start (float): starting value of epsilon, for epsilon-greedy action selection
        eps_end (float): minimum value of epsilon
        eps_decay (float): multiplicative factor (per episode) for decreasing epsilon
    """
    env = gym.make("DroneLander-v0", render_mode="human")
    
    state_size = env.observation_space.shape[0]
    action_size = env.action_space.n
    agent = Agent(state_size, action_size, utils.SEED)
    
    scores = []                        # list containing scores from each episode
    scores_window = deque(maxlen=100)  # last 100 scores
    eps = eps_start                    # initialize epsilon
    
    best_score = -float('inf')
    
    print(f"\n{'='*60}")
    print(f"🚁 TRAINING DRONE LANDER WITH DQN")
    print(f"{'='*60}")
    print(f"Episodes: {n_episodes}")
    print(f"Max steps per episode: {max_t}")
    print(f"Epsilon decay: {eps_start} → {eps_end} (decay: {eps_decay})")
    print(f"{'='*60}\n")
    
    for i_episode in range(1, n_episodes+1):
        state, _ = env.reset()
        score = 0
        done = False
        truncated = False
        steps = 0
        
        while not (done or truncated) and steps < max_t:
            action = agent.act(state, eps)
            next_state, reward, done, truncated, _ = env.step(action)
            agent.step(state, action, reward, next_state, done)
            state = next_state
            score += reward
            steps += 1
        
        scores_window.append(score)
        scores.append(score)
        eps = max(eps_end, eps_decay*eps)  # decrease epsilon
        
        # Save best model
        if score > best_score:
            best_score = score
            torch.save(agent.qnetwork_local.state_dict(), 'best_model.pth')
        
        # Print progress
        print(f'\rEpisode {i_episode:4d} | Avg Score: {np.mean(scores_window):7.2f} | '
              f'Current: {score:7.2f} | Best: {best_score:7.2f} | Eps: {eps:.3f} | Steps: {steps:3d}', 
              end="")
        
        if i_episode % 100 == 0:
            print(f'\rEpisode {i_episode:4d} | Avg Score: {np.mean(scores_window):7.2f} | '
                  f'Current: {score:7.2f} | Best: {best_score:7.2f} | Eps: {eps:.3f}')
            torch.save(agent.qnetwork_local.state_dict(), f'checkpoint_ep{i_episode}.pth')
        
        # Check if solved (average score >= 200 over last 100 episodes)
        if np.mean(scores_window) >= 200.0:
            print(f'\n🎉 Environment solved in {i_episode:d} episodes! '
                  f'Average Score: {np.mean(scores_window):.2f}')
            torch.save(agent.qnetwork_local.state_dict(), 'solved_model.pth')
            break
    
    env.close()
    
    # Plot the scores
    plot_scores(scores)
    
    return scores

def plot_scores(scores, save_path='training_scores.png'):
    """Plot training scores."""
    fig = plt.figure(figsize=(10, 6))
    plt.plot(np.arange(len(scores)), scores, alpha=0.6, label='Episode Score')
    
    # Moving average
    if len(scores) >= 100:
        moving_avg = np.convolve(scores, np.ones(100)/100, mode='valid')
        plt.plot(np.arange(99, len(scores)), moving_avg, 'r-', linewidth=2, label='Moving Avg (100 episodes)')
    
    plt.ylabel('Score')
    plt.xlabel('Episode')
    plt.title('DroneLander Training Progress')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    print(f"\n📊 Training plot saved to: {save_path}")
    plt.close()

if __name__ == "__main__":
    # Train for 1000 episodes (adjust based on your patience!)
    scores = train(n_episodes=1000, max_t=500, eps_start=1.0, eps_end=0.01, eps_decay=0.995)
    
    print("\n" + "="*60)
    print("✅ TRAINING COMPLETE!")
    print("="*60)
    print(f"Total episodes: {len(scores)}")
    print(f"Average score (last 100): {np.mean(scores[-100:]):.2f}")
    print(f"Best episode score: {max(scores):.2f}")
    print("\n📁 Saved models:")
    print("  - best_model.pth (best score)")
    print("  - checkpoint_ep*.pth (every 100 episodes)")
    print("\n💡 To test the trained agent, run: python test_agent.py")
