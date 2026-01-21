# Voyage-RL: Dynamic Path and Fuel Optimization

## Overview
Voyage-RL is a Reinforcement Learning (RL) framework designed to optimize vessel routing for fuel efficiency and emission reduction. Traditional routing uses static weather data and linear optimization; this project utilizes RL to adapt to dynamic, unpredictable sea states in real-time.

## The Environment
- **State Space:** GPS coordinates, sea state (wave height/period), wind vector, current velocity, engine RPM, and current fuel consumption.
- **Action Space:** Course changes and engine speed adjustment.
- **Rewards:** Maximizing "Fuel-per-Nautical-Mile" efficiency while maintaining a strictly defined ETA and avoiding predefined high-risk storm cells.

## Technical Implementation
- **Algorithm:** Proximal Policy Optimization (PPO) using the **Stable Baselines3** framework.
- **Gym Environment:** A custom OpenAI Gym environment simulating vessel hydrodynamics and weather impact.

## Impact
Reduction of fuel costs and CO2 emissions by up to 12% in transoceanic voyages by navigating the "Optimal Efficiency Corridor" that traditional deterministic models miss.

---
*Optimizing the global supply chain, one nautical mile at a time.*
