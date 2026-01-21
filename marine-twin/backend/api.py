"""
FastAPI Backend for Marine-Twin PINN

Real-time structural health monitoring API.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict
import numpy as np
import torch
import os
from dotenv import load_dotenv

# Import PINN model
import sys
sys.path.append('../src')
from pinn_model import HullStructurePINN

load_dotenv()

app = FastAPI(
    title="Marine-Twin PINN API",
    description="Physics-Informed Neural Network for Real-Time Hull Structural Analysis",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://*.vercel.app", os.getenv("FRONTEND_URL", "")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global PINN instance
pinn_model: HullStructurePINN = None


class SensorData(BaseModel):
    """Sensor reading model."""
    position: float = Field(..., description="Position along hull (meters)", ge=0, le=100)
    deflection: float = Field(..., description="Measured deflection (meters)")


class PredictionRequest(BaseModel):
    """Request for structural prediction."""
    positions: List[float] = Field(..., description="Positions to predict (meters)")
    sensor_data: List[SensorData] = Field(default=[], description="Optional sensor calibration data")


class PredictionResponse(BaseModel):
    """Structural prediction response."""
    positions: List[float]
    deflections: List[float]
    stresses: List[float]
    max_stress_mpa: float
    safety_factor: float
    status: str


class TrainingRequest(BaseModel):
    """Request to train/update PINN."""
    sensor_data: List[SensorData]
    n_epochs: int = Field(1000, description="Training epochs")


@app.on_event("startup")
async def startup_event():
    """Initialize PINN model on startup."""
    global pinn_model
    
    try:
        pinn_model = HullStructurePINN(
            length=100.0,  # 100-meter hull
            E=2.1e11,      # Steel Young's modulus
            I=0.5,         # Moment of inertia
            device='cpu'
        )
        
        # Pre-train with default physics
        print("Pre-training PINN with physics constraints...")
        pinn_model.train(n_epochs=2000, n_collocation=100)
        print("✓ PINN initialized successfully")
        
    except Exception as e:
        print(f"Failed to initialize PINN: {e}")
        pinn_model = None


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Marine-Twin PINN API",
        "status": "operational" if pinn_model else "degraded",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check."""
    return {
        "status": "healthy" if pinn_model else "degraded",
        "model_loaded": pinn_model is not None,
        "version": "1.0.0"
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict_structure(request: PredictionRequest):
    """
    Predict hull deflection and stress at specified positions.
    
    Optionally include sensor data for real-time calibration.
    """
    if not pinn_model:
        raise HTTPException(status_code=503, detail="PINN model not initialized")
    
    try:
        # If sensor data provided, fine-tune the model
        if request.sensor_data:
            x_sensors = np.array([[s.position] for s in request.sensor_data])
            w_sensors = np.array([[s.deflection] for s in request.sensor_data])
            
            # Quick fine-tuning
            pinn_model.train(
                n_epochs=500,
                n_collocation=50,
                x_data=x_sensors,
                w_data=w_sensors
            )
        
        # Make predictions
        x_pred = np.array(request.positions)
        deflections, stresses = pinn_model.predict(x_pred)
        
        # Calculate safety metrics
        max_stress_pa = float(np.max(np.abs(stresses)))
        max_stress_mpa = max_stress_pa / 1e6
        
        # ABS allowable stress for steel: ~0.66 * yield_strength
        # Typical yield strength: 355 MPa for marine steel
        allowable_stress_mpa = 0.66 * 355
        safety_factor = allowable_stress_mpa / max_stress_mpa if max_stress_mpa > 0 else 999
        
        # Determine status
        if safety_factor < 1.0:
            status = "CRITICAL"
        elif safety_factor < 1.5:
            status = "WARNING"
        else:
            status = "OK"
        
        return PredictionResponse(
            positions=request.positions,
            deflections=deflections.flatten().tolist(),
            stresses=(stresses.flatten() / 1e6).tolist(),  # Convert to MPa
            max_stress_mpa=max_stress_mpa,
            safety_factor=float(safety_factor),
            status=status
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/train")
async def train_model(request: TrainingRequest):
    """
    Train/update PINN with new sensor data.
    
    This endpoint allows fine-tuning the model with real vessel measurements.
    """
    if not pinn_model:
        raise HTTPException(status_code=503, detail="PINN model not initialized")
    
    try:
        x_sensors = np.array([[s.position] for s in request.sensor_data])
        w_sensors = np.array([[s.deflection] for s in request.sensor_data])
        
        pinn_model.train(
            n_epochs=request.n_epochs,
            n_collocation=100,
            x_data=x_sensors,
            w_data=w_sensors
        )
        
        return {
            "status": "success",
            "message": f"PINN trained with {len(request.sensor_data)} sensor points",
            "epochs": request.n_epochs
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/example")
async def get_example_prediction() -> Dict:
    """
    Get an example prediction for demonstration purposes.
    """
    if not pinn_model:
        raise HTTPException(status_code=503, detail="PINN model not initialized")
    
    try:
        # Predict along full hull length
        x_pred = np.linspace(0, 100, 50)
        deflections, stresses = pinn_model.predict(x_pred)
        
        return {
            "positions": x_pred.tolist(),
            "deflections": deflections.flatten().tolist(),
            "stresses": (stresses.flatten() / 1e6).tolist(),
            "description": "Full hull structural analysis with sinusoidal wave loading"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8001)))
