import gym
import numpy as np
import pygame
from gym import spaces

class DroneLanderEnv(gym.Env):
    metadata = {"render_modes": ["human"], "render_fps": 30}

    def __init__(self, render_mode=None):
        super().__init__()

        # Save render mode
        self.render_mode = render_mode

        # Underlying physics/env (we won't use its rendering)
        self.env = gym.make("LunarLander-v2", render_mode=None)

        self.observation_space = self.env.observation_space
        self.action_space = self.env.action_space

        # Pygame rendering setup
        self.screen = None
        self.clock = None
        self.window_size = (800, 600)
        self.screen_width = 600
        self.screen_height = 400
        self.drone_size = (30, 30)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.x = self.screen_width // 2
        self.y = 50
        self.vx = 0
        self.vy = 0
        self.angle = 0
        self.angular_velocity = 0
        self.done = False
        return self._get_obs(), {}

    def _get_obs(self):
        return np.array([
            self.x/600*2-1, 
            self.y/400*2-1, 
            self.vx/50, 
            self.vy/50,
            np.sin(self.angle), 
            np.cos(self.angle), 
            self.angular_velocity/10, 
            float(self.y > 350)
        ], dtype=np.float32)

    def step(self, action):
        if self.done:
            return self._get_obs(), 0.0, True, False, {}

        # Actions: 0=thrust up, 1=left, 2=right, 3=do nothing
        if action == 0: 
            self.vy -= 1.5
        elif action == 1: 
            self.vx -= 1
        elif action == 2: 
            self.vx += 1
        elif action == 3: 
            pass

        # Apply gravity
        self.vy += 0.5
        
        # Update position
        self.x += self.vx
        self.y += self.vy

        # Ground collision
        if self.y >= 350:
            self.y = 350
            self.vy = 0
            self.done = True

        # Reward calculation
        reward = -abs(self.x - 300)/300 - abs(self.vx)/10 - abs(self.vy)/10
        
        if self.done:
            # Successful landing
            if abs(self.x - 300) < 50 and abs(self.vx) < 5 and abs(self.vy) < 5:
                reward += 100
            else:
                reward -= 50

        # Render if needed
        if self.render_mode == "human":
            self.render()

        return self._get_obs(), reward, self.done, False, {}

    def render(self):
        if self.screen is None:
            pygame.init()
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
            pygame.display.set_caption("DroneLander-v0")
            self.clock = pygame.time.Clock()

        # Sky background
        self.screen.fill((135, 206, 235))
        
        # Ground
        pygame.draw.rect(self.screen, (100, 100, 100), (0, 350, 600, 50))
        
        # Landing pad
        pygame.draw.rect(self.screen, (0, 255, 0), (250, 350, 100, 5))
        
        # Drone (quadcopter representation)
        drone_color = (255, 0, 0) if self.done else (0, 0, 255)
        pygame.draw.rect(self.screen, drone_color, pygame.Rect(int(self.x) - 15, int(self.y) - 15, *self.drone_size))
        
        # Propellers
        pygame.draw.circle(self.screen, (0, 0, 0), (int(self.x) - 10, int(self.y) - 15), 5)
        pygame.draw.circle(self.screen, (0, 0, 0), (int(self.x) + 10, int(self.y) - 15), 5)

        pygame.display.flip()
        self.clock.tick(self.metadata["render_fps"])

    def close(self):
        if self.screen is not None:
            pygame.quit()
            self.screen = None
