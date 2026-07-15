"""Test definitions, execution, monitoring, and batch APIs."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from app.models import Dataset, MLModel, Test, TestRun, User
from app.schemas import TestCreate, TestExecutionRequest, TestResponse, TestRunResponse, TestUpdate
from app.security import current_user
from app.services import execute_and_store

router = APIRouter(prefix="/api/tests", tags=["tests"], dependencies=[Depends(current_user)])
VALID_TYPES = {"data_quality", "statistical", "performance", "fairness", "behavior", "integration"}


@router.get("", response_model=List[TestResponse])
def list_tests(db: Session = Depends(get_db), skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200), test_type: str | None = None):
    query = db.query(Test)
    if test_type:
        query = query.filter(Test.test_type == test_type)
    return query.order_by(Test.created_at.desc()).offset(skip).limit(limit).all()


@router.post("", response_model=TestResponse, status_code=201)
def create_test(payload: TestCreate, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if payload.test_type not in VALID_TYPES:
        raise HTTPException(422, detail=f"test_type must be one of {sorted(VALID_TYPES)}")
    if not db.get(MLModel, payload.model_id):
        raise HTTPException(404, detail="Model not found")
    if payload.dataset_id and not db.get(Dataset, payload.dataset_id):
        raise HTTPException(404, detail="Dataset not found")
    item = Test(**payload.model_dump(), created_by_id=user.id)
    db.add(item); db.commit(); db.refresh(item)
    return item


@router.post("/batch/execute")
def batch_execute(payload: dict, db: Session = Depends(get_db), user: User = Depends(current_user)):
    test_ids, data = payload.get("test_ids", []), payload.get("data", {})
    tests = db.query(Test).filter(Test.id.in_(test_ids)).all() if test_ids else []
    runs = [execute_and_store(db, test, data.get(str(test.id), data.get("default", {})), user.id) for test in tests]
    return {"total": len(runs), "passed": sum(run.passed is True for run in runs), "failed": sum(run.passed is not True for run in runs), "results": [{"test_id": r.test_id, "run_id": r.id, "status": r.status, "passed": r.passed} for r in runs]}


@router.get("/runs/active")
def active_runs(db: Session = Depends(get_db)):
    return [{"id": r.id, "test_id": r.test_id, "status": r.status, "start_time": r.start_time} for r in db.query(TestRun).filter(TestRun.status.in_(["pending", "running"])).all()]


@router.get("/{test_id}", response_model=TestResponse)
def get_test(test_id: int, db: Session = Depends(get_db)):
    item = db.get(Test, test_id)
    if not item: raise HTTPException(404, detail="Test not found")
    return item


@router.patch("/{test_id}", response_model=TestResponse)
@router.put("/{test_id}", response_model=TestResponse)
def update_test(test_id: int, payload: TestUpdate, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = db.get(Test, test_id)
    if not item: raise HTTPException(404, detail="Test not found")
    for key, value in payload.model_dump(exclude_unset=True).items(): setattr(item, key, value)
    db.commit(); db.refresh(item)
    return item


@router.delete("/{test_id}", status_code=204)
def delete_test(test_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = db.get(Test, test_id)
    if not item: raise HTTPException(404, detail="Test not found")
    if item.test_runs: raise HTTPException(409, detail="Delete stored test results before deleting this test")
    db.delete(item); db.commit()


@router.post("/{test_id}/execute")
def execute_test(test_id: int, payload: TestExecutionRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    test = db.get(Test, test_id)
    if not test: raise HTTPException(404, detail="Test not found")
    run = execute_and_store(db, test, payload.data, user.id)
    return {"run_id": run.id, "test_id": run.test_id, "status": run.status, "passed": run.passed, "execution_time": run.execution_time, "error": run.error_message, "results": run.results}


@router.get("/{test_id}/runs", response_model=List[TestRunResponse])
def test_runs(test_id: int, db: Session = Depends(get_db), limit: int = Query(25, ge=1, le=200)):
    if not db.get(Test, test_id): raise HTTPException(404, detail="Test not found")
    return db.query(TestRun).filter(TestRun.test_id == test_id).order_by(TestRun.created_at.desc()).limit(limit).all()


@router.get("/{test_id}/runs/{run_id}")
def run_status(test_id: int, run_id: int, db: Session = Depends(get_db)):
    run = db.query(TestRun).filter(TestRun.id == run_id, TestRun.test_id == test_id).first()
    if not run: raise HTTPException(404, detail="Run not found")
    return {"id": run.id, "status": run.status, "passed": run.passed, "start_time": run.start_time, "end_time": run.end_time, "execution_time": run.execution_time, "error": run.error_message, "results": run.results}
