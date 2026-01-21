"""
Physics-Informed Neural Network for Hull Structural Analysis

Implements PINN architecture that respects Euler-Bernoulli beam theory
for real-time structural health monitoring of vessel hulls.
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Tuple, Optional
import matplotlib.pyplot as plt


class PINN(nn.Module):
    """
    Physics-Informed Neural Network for beam deflection prediction.
    
    The network learns to approximate deflection w(x) while satisfying
    the Euler-Bernoulli PDE: EI * d^4w/dx^4 = q(x)
    """
    
    def __init__(self, layers: list = [1, 64, 64, 64, 1]):
        """
        Initialize PINN.
        
        Args:
            layers: List defining network architecture [input_dim, hidden1, ..., output_dim]
        """
        super(PINN, self).__init__()
        
        self.activation = nn.Tanh()
        self.layers_list = nn.ModuleList()
        
        # Build network
        for i in range(len(layers) - 1):
            self.layers_list.append(nn.Linear(layers[i], layers[i + 1]))
            
            # Xavier initialization
            nn.init.xavier_normal_(self.layers_list[-1].weight)
            nn.init.zeros_(self.layers_list[-1].bias)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through the network.
        
        Args:
            x: Input positions [batch_size, 1]
            
        Returns:
            Predicted deflection [batch_size, 1]
        """
        for i, layer in enumerate(self.layers_list[:-1]):
            x = self.activation(layer(x))
        
        # Linear output layer (no activation)
        x = self.layers_list[-1](x)
        return x
    
    def compute_derivatives(self, x: torch.Tensor) -> Tuple[torch.Tensor, ...]:
        """
        Compute derivatives of output w.r.t input using automatic differentiation.
        
        Args:
            x: Input positions [batch_size, 1]
            
        Returns:
            Tuple of (w, dw/dx, d2w/dx2, d3w/dx3, d4w/dx4)
        """
        x.requires_grad_(True)
        
        # First derivative
        w = self.forward(x)
        dw = torch.autograd.grad(
            w, x,
            grad_outputs=torch.ones_like(w),
            create_graph=True,
            retain_graph=True
        )[0]
        
        # Second derivative
        d2w = torch.autograd.grad(
            dw, x,
            grad_outputs=torch.ones_like(dw),
            create_graph=True,
            retain_graph=True
        )[0]
        
        # Third derivative
        d3w = torch.autograd.grad(
            d2w, x,
            grad_outputs=torch.ones_like(d2w),
            create_graph=True,
            retain_graph=True
        )[0]
        
        # Fourth derivative
        d4w = torch.autograd.grad(
            d3w, x,
            grad_outputs=torch.ones_like(d3w),
            create_graph=True,
            retain_graph=True
        )[0]
        
        return w, dw, d2w, d3w, d4w


class HullStructurePINN:
    """
    Complete PINN system for hull structural analysis.
    """
    
    def __init__(
        self,
        length: float = 100.0,  # Hull length in meters
        E: float = 2.1e11,      # Young's modulus (Pa) - steel
        I: float = 0.5,         # Moment of inertia (m^4)
        device: str = 'cpu'
    ):
        """
        Initialize hull structure PINN.
        
        Args:
            length: Beam (hull) length in meters
            E: Young's modulus
            I: Moment of inertia
            device: 'cpu' or 'cuda'
        """
        self.length = length
        self.E = E
        self.I = I
        self.EI = E * I
        self.device = device
        
        self.model = PINN(layers=[1, 64, 64, 64, 64, 1]).to(device)
        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=1e-3)
        
        self.loss_history = []
    
    def load_distribution(self, x: torch.Tensor) -> torch.Tensor:
        """
        Define distributed load q(x) along the hull.
        
        This represents hydrodynamic loading from waves.
        
        Args:
            x: Positions along hull [batch_size, 1]
            
        Returns:
            Load distribution [batch_size, 1]
        """
        # Simplified sinusoidal wave loading
        # In reality, this would come from hydrodynamic analysis
        q = -50000 * torch.sin(2 * np.pi * x / self.length)  # N/m
        return q
    
    def physics_loss(self, x: torch.Tensor) -> torch.Tensor:
        """
        Compute physics-informed loss based on Euler-Bernoulli equation.
        
        Loss = ||EI * d^4w/dx^4 - q(x)||^2
        
        Args:
            x: Collocation points [batch_size, 1]
            
        Returns:
            Physics loss scalar
        """
        _, _, _, _, d4w = self.model.compute_derivatives(x)
        q = self.load_distribution(x)
        
        # Physics residual: EI * d^4w/dx^4 - q(x) should be zero
        residual = self.EI * d4w - q
        loss = torch.mean(residual ** 2)
        
        return loss
    
    def boundary_loss(self) -> torch.Tensor:
        """
        Enforce boundary conditions.
        
        For simply supported beam:
        - w(0) = 0, w(L) = 0 (zero deflection at supports)
        - M(0) = 0, M(L) = 0 (zero moment at supports)
          where M = -EI * d^2w/dx^2
        
        Returns:
            Boundary condition loss
        """
        # Left boundary (x=0)
        x_0 = torch.zeros(1, 1, requires_grad=True).to(self.device)
        w_0, _, d2w_0, _, _ = self.model.compute_derivatives(x_0)
        
        # Right boundary (x=L)
        x_L = torch.ones(1, 1, requires_grad=True).to(self.device) * self.length
        w_L, _, d2w_L, _, _ = self.model.compute_derivatives(x_L)
        
        # Boundary loss
        loss = (w_0 ** 2 + w_L ** 2 +  # Zero deflection
                d2w_0 ** 2 + d2w_L ** 2)  # Zero moment
        
        return loss
    
    def data_loss(
        self,
        x_data: torch.Tensor,
        w_data: torch.Tensor
    ) -> torch.Tensor:
        """
        Compute loss on measured data points (sensor data).
        
        Args:
            x_data: Sensor positions [n_sensors, 1]
            w_data: Measured deflections [n_sensors, 1]
            
        Returns:
            Data fitting loss
        """
        w_pred = self.model(x_data)
        loss = torch.mean((w_pred - w_data) ** 2)
        return loss
    
    def train_step(
        self,
        x_collocation: torch.Tensor,
        x_data: Optional[torch.Tensor] = None,
        w_data: Optional[torch.Tensor] = None,
        lambda_physics: float = 1.0,
        lambda_boundary: float = 100.0,
        lambda_data: float = 10.0
    ) -> float:
        """
        Single training step.
        
        Args:
            x_collocation: Collocation points for physics loss
            x_data: Optional sensor data positions
            w_data: Optional sensor measurements
            lambda_physics: Weight for physics loss
            lambda_boundary: Weight for boundary loss
            lambda_data: Weight for data loss
            
        Returns:
            Total loss value
        """
        self.optimizer.zero_grad()
        
        # Compute losses
        loss_physics = self.physics_loss(x_collocation)
        loss_boundary = self.boundary_loss()
        
        total_loss = (lambda_physics * loss_physics +
                     lambda_boundary * loss_boundary)
        
        # Add data loss if available
        if x_data is not None and w_data is not None:
            loss_data = self.data_loss(x_data, w_data)
            total_loss += lambda_data * loss_data
        
        # Backpropagation
        total_loss.backward()
        self.optimizer.step()
        
        return total_loss.item()
    
    def train(
        self,
        n_epochs: int = 5000,
        n_collocation: int = 100,
        x_data: Optional[np.ndarray] = None,
        w_data: Optional[np.ndarray] = None
    ):
        """
        Train the PINN model.
        
        Args:
            n_epochs: Number of training epochs
            n_collocation: Number of collocation points
            x_data: Optional sensor data positions
            w_data: Optional sensor measurements
        """
        # Generate collocation points
        x_col = torch.linspace(0, self.length, n_collocation).reshape(-1, 1)
        x_col = x_col.to(self.device)
        
        # Convert data to tensors if provided
        x_data_tensor = None
        w_data_tensor = None
        if x_data is not None and w_data is not None:
            x_data_tensor = torch.tensor(x_data, dtype=torch.float32).to(self.device)
            w_data_tensor = torch.tensor(w_data, dtype=torch.float32).to(self.device)
        
        print("Training PINN for hull structural analysis...")
        for epoch in range(n_epochs):
            loss = self.train_step(
                x_col,
                x_data_tensor,
                w_data_tensor
            )
            
            self.loss_history.append(loss)
            
            if (epoch + 1) % 500 == 0:
                print(f"Epoch {epoch + 1}/{n_epochs}, Loss: {loss:.6f}")
    
    def predict(self, x: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Predict deflection and bending stress at given positions.
        
        Args:
            x: Positions along hull [n_points]
            
        Returns:
            Tuple of (deflection, stress)
        """
        self.model.eval()
        
        with torch.no_grad():
            x_tensor = torch.tensor(x, dtype=torch.float32).reshape(-1, 1).to(self.device)
            x_tensor.requires_grad_(True)
            
            w, _, d2w, _, _ = self.model.compute_derivatives(x_tensor)
            
            # Bending stress: sigma = -E * y * d^2w/dx^2
            # Assuming y (distance from neutral axis) = 0.5m for demonstration
            y = 0.5
            stress = -self.E * y * d2w
            
            w_np = w.cpu().numpy()
            stress_np = stress.cpu().numpy()
        
        self.model.train()
        return w_np, stress_np


if __name__ == "__main__":
    # Demo: Train PINN on hull structure
    pinn = HullStructurePINN(length=100.0)
    
    # Generate synthetic sensor data (simulating strain gauges)
    n_sensors = 10
    x_sensors = np.linspace(10, 90, n_sensors).reshape(-1, 1)
    # Synthetic measurements (would come from real sensors in practice)
    w_sensors = -0.05 * np.sin(2 * np.pi * x_sensors / 100.0)
    
    # Train
    pinn.train(
        n_epochs=3000,
        n_collocation=100,
        x_data=x_sensors,
        w_data=w_sensors
    )
    
    # Predict
    x_plot = np.linspace(0, 100, 200)
    w_pred, stress_pred = pinn.predict(x_plot)
    
    print("\n✓ PINN training complete")
    print(f"✓ Max deflection: {np.max(np.abs(w_pred)):.4f} m")
    print(f"✓ Max stress: {np.max(np.abs(stress_pred))/1e6:.2f} MPa")
