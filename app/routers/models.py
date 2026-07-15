"""
API routes for model management
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from app.models import MLModel, Dataset
from app.schemas import MLModelCreate, MLModelResponse, MLModelUpdate
from app.security import current_user

router = APIRouter(prefix="/api/models", tags=["models"], dependencies=[Depends(current_user)])

# GET all models
@router.get("", response_model=List[MLModelResponse])
def get_models(db: Session = Depends(get_db), skip: int = Query(0), limit: int = Query(10)):
    """Get all ML models"""
    models = db.query(MLModel).offset(skip).limit(limit).all()
    return models

# GET single model
@router.get("/{model_id}", response_model=MLModelResponse)
def get_model(model_id: int, db: Session = Depends(get_db)):
    """Get model details"""
    model = db.query(MLModel).filter(MLModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return model

# CREATE model
@router.post("", response_model=MLModelResponse)
def create_model(model: MLModelCreate, db: Session = Depends(get_db)):
    """Register a new ML model"""
    # Check if model name already exists
    existing = db.query(MLModel).filter(MLModel.name == model.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Model name already exists")
    
    db_model = MLModel(
        name=model.name,
        description=model.description,
        version=model.version,
        model_type=model.model_type,
        framework=model.framework
    )
    db.add(db_model)
    db.commit()
    db.refresh(db_model)
    return db_model

# UPDATE model
@router.put("/{model_id}", response_model=MLModelResponse)
def update_model(model_id: int, model_update: MLModelUpdate, db: Session = Depends(get_db)):
    """Update model details"""
    model = db.query(MLModel).filter(MLModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    if model_update.description is not None:
        model.description = model_update.description
    if model_update.version is not None:
        model.version = model_update.version
    if model_update.baseline_metrics is not None:
        model.baseline_metrics = model_update.baseline_metrics
    
    db.commit()
    db.refresh(model)
    return model

# DELETE model
@router.delete("/{model_id}", status_code=204)
def delete_model(model_id: int, db: Session = Depends(get_db)):
    """Delete model"""
    model = db.query(MLModel).filter(MLModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    db.delete(model)
    db.commit()
    return None

# GET model baseline metrics
@router.get("/{model_id}/baseline")
def get_model_baseline(model_id: int, db: Session = Depends(get_db)):
    """Get model baseline metrics"""
    model = db.query(MLModel).filter(MLModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    return {
        "model_id": model_id,
        "baseline_metrics": model.baseline_metrics or {}
    }

# SET model baseline metrics
@router.post("/{model_id}/baseline")
def set_model_baseline(model_id: int, baseline_metrics: dict, db: Session = Depends(get_db)):
    """Set model baseline metrics"""
    model = db.query(MLModel).filter(MLModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    model.baseline_metrics = baseline_metrics
    db.commit()
    db.refresh(model)
    
    return {
        "model_id": model_id,
        "baseline_metrics": model.baseline_metrics
    }

# GET model datasets
@router.get("/{model_id}/datasets")
def get_model_datasets(model_id: int, db: Session = Depends(get_db)):
    """Get datasets for a model"""
    model = db.query(MLModel).filter(MLModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    datasets = db.query(Dataset).filter(Dataset.model_id == model_id).all()
    return datasets

# GET model tests
@router.get("/{model_id}/tests")
def get_model_tests(model_id: int, db: Session = Depends(get_db)):
    """Get tests for a model"""
    from app.models import Test
    
    model = db.query(MLModel).filter(MLModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    tests = db.query(Test).filter(Test.model_id == model_id).all()
    return tests

# GET model test runs
@router.get("/{model_id}/runs")
def get_model_runs(model_id: int, db: Session = Depends(get_db), skip: int = Query(0), limit: int = Query(10)):
    """Get test runs for a model"""
    from app.models import TestRun
    
    model = db.query(MLModel).filter(MLModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    runs = db.query(TestRun).filter(TestRun.model_id == model_id).offset(skip).limit(limit).all()
    return runs
