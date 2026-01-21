# HullFatigue-BoTorch: Bayesian Fatigue Optimization

## Overview
HullFatigue-BoTorch addresses the probabilistic nature of fatigue life prediction in marine structures. Fatigue is a stochastic process influenced by sea-state variability, material uncertainty, and operational history. This project uses Bayesian Optimization with Gaussian Processes to provide not just a prediction, but a measure of uncertainty.

## Technical Approach
1. **Gaussian Process Regressors (GPR):** Modeling the S-N curves (Stress vs. Cycles) and Palmgren-Miner linear damage accumulation with uncertainty bounds.
2. **Bayesian Optimization:** Using BoTorch to identify the most critical structural inspection points on a vessel given limited historical data.
3. **Active Learning:** The model suggests where a surveyor should take the next ultrasonic thickness measurement to maximize the reduction in structural risk profile.

## Impact for Classification
By quantifying uncertainty, ABS can transition from "Interval-based Inspections" (e.g., every 5 years) to "Risk-Based Inspections" (RBI) with mathematical rigor, optimized for the specific operational profile of each vessel.

## Tech Stack
- **Library:** BoTorch / GPyTorch
- **Compute:** PyTorch (GPU accelerated)
- **Physics Engine Integration:** Results validated against classical fatigue analysis software results.

---
*Moving maritime safety from deterministic rules to probabilistic intelligence.*
