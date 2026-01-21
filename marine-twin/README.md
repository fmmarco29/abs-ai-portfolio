# Marine-Twin: Physics-Informed Neural Networks (PINNs)

## Overview
Marine-Twin demonstrates the application of Physics-Informed Neural Networks (PINNs) to maritime structural engineering. Traditional deep learning models are "black boxes" that can predict unphysical outcomes when data is sparse. PINNs resolve this by embedding the underlying physical laws—expressed as Partial Differential Equations (PDEs)—directly into the neural network's loss function.

## Why PINNs for Naval Architecture?
In vessel classification and structural health monitoring (SHM), we often deal with:
1. **Sparse Sensor Data:** We cannot place strain gauges on every square inch of the hull.
2. **Strict Physical Constraints:** Results must satisfy the laws of mechanics (e.g., beam theory, hydrodynamics).
3. **Safety Criticality:** Models must be interpretable and physically grounded to be trusted by classification societies.

## Implementation Detail
This project implements a PINN to predict the deflection and stress distribution of a ship's hull modeled as a non-uniform Euler-Bernoulli beam under varying hydrodynamic loads.

- **Loss Function:** $L = L_{data} + \lambda L_{physics}$
- **Physics Constraint:** $EI(x) \frac{d^4 w}{dx^4} = q(x)$, where $w(x)$ is deflection and $q(x)$ is the hydrodynamic load.
- **Goal:** Predict the structural state of the vessel in real-time, even when some hull sensors fail.

## Tech Stack
- **Framework:** PyTorch / DeepXDE
- **Optimization:** Adam & L-BFGS
- **Visualization:** Matplotlib for stress-contour mapping.

---
*Bridging the gap between classical finite element analysis (FEA) and modern deep learning.*
