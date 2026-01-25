"""
REST API for League of Legends Match Prediction
Built with FastAPI for high-performance predictions

Run with: uvicorn api:app --reload
API docs: http://localhost:8000/docs
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Dict, Optional, List
import joblib
import logging
from datetime import datetime
import pandas as pd
import numpy as np

from utils import predict_match_winner, load_model, create_early_game_features, create_objective_differences
from config import *

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting API...")
    load_models()
    logger.info("API ready!")
    yield


# Initialize FastAPI app
app = FastAPI(
    title="LoL Match Prediction API",
    description="Predict League of Legends match winners using machine learning",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for request/response
class EarlyGameRequest(BaseModel):
    """Early game prediction request"""
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "firstBlood": 1,
            "firstTower": 1,
            "firstDragon": 0,
            "firstRiftHerald": 1
        }
    })

    firstBlood: int = Field(..., ge=0, le=1, description="Team 1 got first blood (0 or 1)")
    firstTower: int = Field(..., ge=0, le=1, description="Team 1 got first tower (0 or 1)")
    firstDragon: int = Field(..., ge=0, le=1, description="Team 1 got first dragon (0 or 1)")
    firstRiftHerald: int = Field(..., ge=0, le=1, description="Team 1 got first rift herald (0 or 1)")


class MidGameRequest(BaseModel):
    """Mid-game prediction request"""
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "tower_diff": 3,
            "dragon_diff": 1,
            "baron_diff": 1,
            "riftHerald_diff": 0
        }
    })

    tower_diff: int = Field(..., description="Tower difference (Team1 - Team2)")
    dragon_diff: int = Field(..., description="Dragon difference (Team1 - Team2)")
    baron_diff: int = Field(..., description="Baron difference (Team1 - Team2)")
    riftHerald_diff: int = Field(..., description="Rift Herald difference (Team1 - Team2)")
    
    @field_validator('tower_diff', 'dragon_diff', 'baron_diff', 'riftHerald_diff')
    def validate_range(cls, v, info):
        if abs(v) > 20:  # Sanity check
            raise ValueError(f"{info.field_name} seems unrealistic: {v}")
        return v


class PredictionResponse(BaseModel):
    """Prediction response"""
    winner: str = Field(..., description="Predicted winner (Team 1 or Team 2)")
    prediction: int = Field(..., description="Prediction as integer (0 or 1)")
    confidence: float = Field(..., description="Confidence percentage")
    probabilities: Dict[str, float] = Field(..., description="Probabilities for each team")
    model_type: str = Field(..., description="Model type used (early or mid)")
    timestamp: str = Field(..., description="Prediction timestamp")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str
    models_loaded: Dict[str, bool]


class BatchPredictionRequest(BaseModel):
    """Batch prediction request"""
    predictions: List[MidGameRequest] = Field(..., max_length=100)


# Global model cache
model_cache = {}


def load_models():
    """Load models into cache"""
    global model_cache
    
    models_to_load = {
        # Use ensemble models as primaries
        'early': os.path.join(MODELS_DIR, "ensemble_early_game.pkl"),
        'mid_ensemble': os.path.join(MODELS_DIR, "ensemble_mid_game.pkl"),
        # Fallbacks if ensembles are missing
        'mid_logreg': MID_GAME_LOGREG_PATH,
        'mid_rf': MID_GAME_RF_PATH
    }
    
    for name, path in models_to_load.items():
        try:
            model_cache[name] = load_model(path)
            logger.info(f"Loaded {name} model")
        except FileNotFoundError:
            logger.warning(f"Model not found: {name} at {path}")
            model_cache[name] = None


# API endpoints
@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "League of Legends Match Prediction API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    models_status = {
        name: (model is not None) 
        for name, model in model_cache.items()
    }
    
    return HealthResponse(
        status="healthy" if any(models_status.values()) else "degraded",
        timestamp=datetime.now().isoformat(),
        models_loaded=models_status
    )


@app.post("/predict/early", response_model=PredictionResponse)
async def predict_early_game(request: EarlyGameRequest):
    """
    Predict match winner based on early game objectives
    
    - **firstBlood**: Team 1 got first blood (0 or 1)
    - **firstTower**: Team 1 got first tower (0 or 1)
    - **firstDragon**: Team 1 got first dragon (0 or 1)
    - **firstRiftHerald**: Team 1 got first rift herald (0 or 1)
    """
    try:
        logger.info(f"Early game prediction request: {request.model_dump()}")
        
        result = predict_match_winner(
            early_objectives=request.model_dump(),
            model_type='early'
        )
        
        result['model_type'] = 'early'
        result['timestamp'] = datetime.now().isoformat()
        
        return PredictionResponse(**result)
        
    except FileNotFoundError as e:
        logger.error(f"Model not found: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Early game model not available. Please train the model first."
        )
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.post("/predict/mid", response_model=PredictionResponse)
async def predict_mid_game(request: MidGameRequest):
    """
    Predict match winner based on mid-game objective differences
    
    - **tower_diff**: Tower advantage (Team1 - Team2)
    - **dragon_diff**: Dragon advantage (Team1 - Team2)
    - **baron_diff**: Baron advantage (Team1 - Team2)
    - **riftHerald_diff**: Rift Herald advantage (Team1 - Team2)
    """
    try:
        logger.info(f"Mid-game prediction request: {request.model_dump()}")
        
        result = predict_match_winner(
            objective_diffs=request.model_dump(),
            model_type='mid'
        )
        
        result['model_type'] = 'mid'
        result['timestamp'] = datetime.now().isoformat()
        
        return PredictionResponse(**result)
        
    except FileNotFoundError as e:
        logger.error(f"Model not found: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Mid-game model not available. Please train the model first."
        )
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.post("/predict/batch", response_model=List[PredictionResponse])
async def predict_batch(request: BatchPredictionRequest):
    """
    Batch prediction for multiple matches (max 100)
    """
    if len(request.predictions) > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 100 predictions per batch"
        )
    
    results = []
    
    for pred_request in request.predictions:
        try:
            result = predict_match_winner(
                objective_diffs=pred_request.model_dump(),
                model_type='mid'
            )
            result['model_type'] = 'mid'
            result['timestamp'] = datetime.now().isoformat()
            results.append(PredictionResponse(**result))
        except Exception as e:
            logger.error(f"Batch prediction error: {e}")
            # Continue with other predictions
            continue
    
    return results


@app.get("/models/info", response_model=Dict[str, Dict])
async def models_info():
    """Get information about loaded models"""
    info = {}
    
    for name, model in model_cache.items():
        if model is not None:
            if isinstance(model, dict) and 'metadata' in model:
                info[name] = model['metadata']
            else:
                info[name] = {
                    'loaded': True,
                    'type': type(model).__name__
                }
        else:
            info[name] = {'loaded': False}
    
    return info


# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Internal server error"
    )


if __name__ == "__main__":
    import uvicorn
    
    print("="*70)
    print("🚀 Starting LoL Match Prediction API")
    print("="*70)
    print("\n📍 API will be available at:")
    print("   http://localhost:8000")
    print("\n📚 Interactive documentation:")
    print("   http://localhost:8000/docs")
    print("\n🔧 To install required packages:")
    print("   pip install fastapi uvicorn")
    print("\n" + "="*70)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
