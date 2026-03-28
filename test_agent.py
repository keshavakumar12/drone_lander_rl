import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import gym
import torch
import numpy as np
import drone_lander
from agent.dqn_agent import Agent
import utils

def test_agent(model_path='best_model.pth', n_episodes=10):
    """Test a trained DQN agent.
    
    Params
    ======
        model_path (str): path to saved model weights
        n_episodes (int): number of episodes to test
    """
    env = gym.make("DroneLander-v0", render_mode="human")
    
    state_size = env.observation_space.shape[0]
    action_size = env.action_space.n
    agent = Agent(state_size, action_size, utils.SEED)
    
    # Load trained weights
    try:
        agent.qnetwork_local.load_state_dict(torch.load(model_path))
        print(f"✅ Loaded model from: {model_path}\n")
    except FileNotFoundError:
        print(f"❌ Model file not found: {model_path}")
        print("Please train the agent first using train.py")
        return
    
    agent.qnetwork_local.eval()  # Set to evaluation mode
    
    scores = []
    successful_landings = 0
    
    print(f"{'='*60}")
    print(f"🚁 TESTING TRAINED DRONE AGENT")
    print(f"{'='*60}\n")
    
    for i in range(1, n_episodes + 1):
        state, _ = env.reset()
        score = 0
        done = False
        truncated = False
        steps = 0
        
        while not (done or truncated):
            # Use trained policy (no exploration)
            action = agent.act(state, eps=0.0)
            next_state, reward, done, truncated, _ = env.step(action)
            state = next_state
            score += reward
            steps += 1
        
        scores.append(score)
        
        # Check if landing was successful (score > 50 indicates good landing)
        if score > 50:
            successful_landings += 1
            status = "✅ SUCCESS"
        else:
            status = "❌ FAILED"
        
        print(f"Episode {i:2d}/{n_episodes} | Score: {score:7.2f} | Steps: {steps:3d} | {status}")
    
    env.close()
    
    print(f"\n{'='*60}")
    print(f"📊 TEST RESULTS")
    print(f"{'='*60}")
    print(f"Average Score: {np.mean(scores):.2f}")
    print(f"Best Score: {max(scores):.2f}")
    print(f"Worst Score: {min(scores):.2f}")
    print(f"Success Rate: {successful_landings}/{n_episodes} ({100*successful_landings/n_episodes:.1f}%)")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Test trained DroneLander agent')
    parser.add_argument('--model', type=str, default='best_model.pth',
                        help='Path to model weights (default: best_model.pth)')
    parser.add_argument('--episodes', type=int, default=10,
                        help='Number of test episodes (default: 10)')
    
    args = parser.parse_args()
    
    test_agent(model_path=args.model, n_episodes=args.episodes)
