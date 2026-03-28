from gym.envs.registration import register

register(
    id="DroneLander-v0",
    entry_point="drone_lander.drone_lander_env:DroneLanderEnv",
)
