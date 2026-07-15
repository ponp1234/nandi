"""Phase 3 operational APIs: alerts, schedules, integrations, users, analytics."""
from datetime import datetime, timedelta
from typing import Any
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from app.models import Alert, AlertEvent, Integration, Metric, ScheduledRun, Test, TestRun, User
from app.security import current_user, hash_password, require_admin
from app.services import execute_and_store, execute_due_schedules

router = APIRouter(prefix="/api", tags=["operations"])

class AlertPayload(BaseModel):
    name: str
    metric_name: str
    condition: str = Field(pattern=r"^(<|>|<=|>=|==|!=)$")
    threshold: float
    severity: str = Field(default="medium", pattern=r"^(low|medium|high|critical)$")
    description: str | None = None
    notification_channels: list[str] = Field(default_factory=list)
    enabled: bool = True

class SchedulePayload(BaseModel):
    name: str
    test_id: int
    interval_minutes: int = Field(ge=1, le=525600)
    input_data: dict[str, Any] = Field(default_factory=dict)
    enabled: bool = True

class IntegrationPayload(BaseModel):
    name: str
    provider: str = Field(pattern=r"^(github|gitlab|azure_devops|jenkins|generic)$")
    webhook_url: str | None = None
    secret: str | None = None
    configuration: dict[str, Any] = Field(default_factory=dict)
    enabled: bool = True

class UserPayload(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str
    password: str = Field(min_length=8)
    role: str = Field(default="user", pattern=r"^(admin|user|viewer)$")


@router.get("/alerts")
def alerts(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(Alert).order_by(Alert.created_at.desc()).all()

@router.post("/alerts", status_code=201)
def create_alert(payload: AlertPayload, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if db.query(Alert).filter(Alert.name == payload.name).first(): raise HTTPException(409, detail="Alert name already exists")
    item = Alert(**payload.model_dump()); db.add(item); db.commit(); db.refresh(item); return item

@router.patch("/alerts/{alert_id}")
def update_alert(alert_id: int, payload: AlertPayload, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = db.get(Alert, alert_id)
    if not item: raise HTTPException(404, detail="Alert not found")
    for key, value in payload.model_dump().items(): setattr(item, key, value)
    db.commit(); db.refresh(item); return item

@router.delete("/alerts/{alert_id}", status_code=204)
def delete_alert(alert_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = db.get(Alert, alert_id)
    if not item: raise HTTPException(404, detail="Alert not found")
    db.delete(item); db.commit()

@router.get("/alert-events")
def alert_events(unacknowledged: bool = False, db: Session = Depends(get_db), user: User = Depends(current_user)):
    query = db.query(AlertEvent)
    if unacknowledged: query = query.filter(AlertEvent.acknowledged.is_(False))
    return query.order_by(AlertEvent.created_at.desc()).limit(100).all()

@router.post("/alert-events/{event_id}/acknowledge")
def acknowledge(event_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    event = db.get(AlertEvent, event_id)
    if not event: raise HTTPException(404, detail="Alert event not found")
    event.acknowledged = True; db.commit(); return {"acknowledged": True}


@router.get("/schedules")
def schedules(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(ScheduledRun).order_by(ScheduledRun.next_run_at).all()

@router.post("/schedules", status_code=201)
def create_schedule(payload: SchedulePayload, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if not db.get(Test, payload.test_id): raise HTTPException(404, detail="Test not found")
    item = ScheduledRun(**payload.model_dump(), next_run_at=datetime.utcnow() + timedelta(minutes=payload.interval_minutes))
    db.add(item); db.commit(); db.refresh(item); return item

@router.delete("/schedules/{schedule_id}", status_code=204)
def delete_schedule(schedule_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = db.get(ScheduledRun, schedule_id)
    if not item: raise HTTPException(404, detail="Schedule not found")
    db.delete(item); db.commit()

@router.post("/schedules/run-due")
def run_due_schedules(db: Session = Depends(get_db), user: User = Depends(current_user)):
    output = execute_due_schedules(db, user.id)
    return {"executed": len(output), "runs": output}


@router.get("/integrations")
def integrations(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return [{"id": x.id, "name": x.name, "provider": x.provider, "webhook_url": x.webhook_url, "enabled": x.enabled, "configuration": x.configuration} for x in db.query(Integration).all()]

@router.post("/integrations", status_code=201)
def create_integration(payload: IntegrationPayload, db: Session = Depends(get_db), user: User = Depends(require_admin)):
    if db.query(Integration).filter(Integration.name == payload.name).first(): raise HTTPException(409, detail="Integration name already exists")
    item = Integration(**payload.model_dump()); db.add(item); db.commit(); db.refresh(item); return {"id": item.id, "name": item.name, "provider": item.provider, "enabled": item.enabled}

@router.post("/ci/{integration_id}/run/{test_id}")
def ci_run(integration_id: int, test_id: int, payload: dict, x_nandi_secret: str | None = Header(None), db: Session = Depends(get_db)):
    integration, test = db.get(Integration, integration_id), db.get(Test, test_id)
    if not integration or not integration.enabled: raise HTTPException(404, detail="Active integration not found")
    if integration.secret and integration.secret != x_nandi_secret: raise HTTPException(401, detail="Invalid integration secret")
    if not test: raise HTTPException(404, detail="Test not found")
    run = execute_and_store(db, test, payload.get("data", payload))
    return {"run_id": run.id, "status": run.status, "passed": run.passed, "quality_gate": "pass" if run.passed else "fail"}


@router.get("/users")
def users(db: Session = Depends(get_db), user: User = Depends(require_admin)):
    return [{"id": x.id, "username": x.username, "email": x.email, "role": x.role, "is_active": x.is_active, "created_at": x.created_at} for x in db.query(User).all()]

@router.post("/users", status_code=201)
def create_user(payload: UserPayload, db: Session = Depends(get_db), user: User = Depends(require_admin)):
    if db.query(User).filter((User.username == payload.username) | (User.email == payload.email)).first(): raise HTTPException(409, detail="Username or email already exists")
    item = User(username=payload.username, email=payload.email, password_hash=hash_password(payload.password), role=payload.role, is_active=True)
    db.add(item); db.commit(); db.refresh(item); return {"id": item.id, "username": item.username, "email": item.email, "role": item.role}

@router.patch("/users/{user_id}/status")
def user_status(user_id: int, active: bool, db: Session = Depends(get_db), user: User = Depends(require_admin)):
    item = db.get(User, user_id)
    if not item: raise HTTPException(404, detail="User not found")
    if item.id == user.id and not active: raise HTTPException(409, detail="You cannot deactivate your own account")
    item.is_active = active; db.commit(); return {"id": item.id, "is_active": item.is_active}


@router.get("/analytics")
def analytics(days: int = Query(30, ge=1, le=365), db: Session = Depends(get_db), user: User = Depends(current_user)):
    since = datetime.utcnow() - timedelta(days=days)
    runs = db.query(TestRun).filter(TestRun.created_at >= since).all()
    metrics = db.query(Metric).join(TestRun).filter(TestRun.created_at >= since).all()
    by_type = {}
    for run in runs:
        kind = run.test.test_type
        stats = by_type.setdefault(kind, {"runs": 0, "passed": 0})
        stats["runs"] += 1; stats["passed"] += run.passed is True
    for stats in by_type.values(): stats["pass_rate"] = round(stats["passed"] / stats["runs"], 4)
    metric_groups = {}
    for metric in metrics: metric_groups.setdefault(metric.metric_name, []).append(metric.metric_value)
    return {"period_days": days, "runs": len(runs), "pass_rate": round(sum(r.passed is True for r in runs) / len(runs), 4) if runs else 0, "by_test_type": by_type, "metric_averages": {k: round(sum(v) / len(v), 6) for k, v in metric_groups.items()}, "p95_execution_time": _percentile([r.execution_time for r in runs if r.execution_time is not None], .95)}

def _percentile(values, percentile):
    if not values: return 0
    values = sorted(values); return values[min(round((len(values) - 1) * percentile), len(values) - 1)]
