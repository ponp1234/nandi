from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime, timedelta
import asyncio
import threading
from sqlalchemy.orm import Session

from database import init_db, get_db, SessionLocal
from config import settings
from app.routers import tests, models, results, operations
from app.models import User, UserSession
from app.security import create_session, current_user, verify_password
from app.migrations import run_migrations, seed_database
from app.services import execute_due_schedules
try:
    from apscheduler.schedulers.background import BackgroundScheduler
except ImportError:  # Keep local SQLite deployments dependency-light.
    BackgroundScheduler = None

app = FastAPI(title=settings.app_name)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize database
init_db()
run_migrations()
with SessionLocal() as startup_db:
    seed_database(startup_db)

scheduler = BackgroundScheduler(daemon=True) if BackgroundScheduler else None
scheduler_stop = threading.Event()
scheduler_thread = None

def scheduled_tick():
    with SessionLocal() as db:
        execute_due_schedules(db)

def standard_scheduler_loop():
    while not scheduler_stop.wait(60):
        scheduled_tick()

@app.on_event("startup")
def start_scheduler():
    global scheduler_thread
    if scheduler and not scheduler.running:
        scheduler.add_job(scheduled_tick, "interval", minutes=1, id="nandi-scheduled-runs", replace_existing=True, max_instances=1)
        scheduler.start()
    elif not scheduler and (not scheduler_thread or not scheduler_thread.is_alive()):
        scheduler_stop.clear()
        scheduler_thread = threading.Thread(target=standard_scheduler_loop, name="nandi-scheduler", daemon=True)
        scheduler_thread.start()

@app.on_event("shutdown")
def stop_scheduler():
    if scheduler and scheduler.running:
        scheduler.shutdown(wait=False)
    scheduler_stop.set()

# Include API routers
app.include_router(tests.router)
app.include_router(models.router)
app.include_router(results.router)
app.include_router(operations.router)

# Models
class LoginRequest(BaseModel):
    username: str
    password: str

class MetricsRequest(BaseModel):
    drift_psi: float
    missing_percent: float
    f1_score: float
    disparity_ratio: float

class PipelineMetrics:
    def __init__(self, drift_psi, missing_percent, f1_score, disparity_ratio):
        self.drift_psi = drift_psi
        self.missing_percent = missing_percent
        self.f1_score = f1_score
        self.disparity_ratio = disparity_ratio
        self.timestamp = datetime.now()
    
    def validate(self):
        """Validate metrics against thresholds"""
        issues = []
        
        if self.drift_psi >= 0.25:
            issues.append(f"Data Drift (PSI: {self.drift_psi:.3f}) exceeds threshold of 0.25")
        
        if self.missing_percent >= 2.0:
            issues.append(f"Missing Values ({self.missing_percent:.1f}%) exceeds threshold of 2.0%")
        
        if self.f1_score < 0.80:
            issues.append(f"F1-Score ({self.f1_score:.3f}) below minimum threshold of 0.80")
        
        if self.disparity_ratio >= 1.20:
            issues.append(f"Segment Disparity ({self.disparity_ratio:.3f}) exceeds fairness threshold of 1.20")
        
        return {
            "passed": len(issues) == 0,
            "issues": issues,
            "breached_metrics": self._get_breached_metrics()
        }
    
    def _get_breached_metrics(self):
        """Return list of breached metrics"""
        breached = []
        
        if self.drift_psi >= 0.25:
            breached.append("drift_psi")
        if self.missing_percent >= 2.0:
            breached.append("missing_percent")
        if self.f1_score < 0.80:
            breached.append("f1_score")
        if self.disparity_ratio >= 1.20:
            breached.append("disparity_ratio")
        
        return breached

verify_session = current_user

# ===== DASHBOARD ROUTES =====

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve login page or dashboard based on session"""
    no_store = {"Cache-Control": "no-store, no-cache, must-revalidate", "Pragma": "no-cache"}
    token = request.cookies.get("session_token")
    if token:
        with SessionLocal() as db:
            session = db.query(UserSession).filter(UserSession.token == token).first()
            if session and session.expires_at > datetime.utcnow() and session.user.is_active:
                return FileResponse("templates/dashboard.html", headers=no_store)
    return FileResponse("templates/login.html", headers=no_store)

def authenticated_page(request: Request, template_name: str):
    """Serve a protected application page or return the sign-in page."""
    no_store = {"Cache-Control": "no-store, no-cache, must-revalidate", "Pragma": "no-cache"}
    token = request.cookies.get("session_token")
    if token:
        with SessionLocal() as db:
            session = db.query(UserSession).filter(UserSession.token == token).first()
            if session and session.expires_at > datetime.utcnow() and session.user.is_active:
                return FileResponse(f"templates/{template_name}", headers=no_store)
    return FileResponse("templates/login.html", headers=no_store)

@app.get("/quality-gates", response_class=HTMLResponse)
async def quality_gates_page(request: Request):
    return authenticated_page(request, "quality-gates.html")

@app.get("/runs", response_class=HTMLResponse)
async def runs_page(request: Request):
    return authenticated_page(request, "runs.html")

@app.get("/operations", response_class=HTMLResponse)
async def operations_page(request: Request):
    return authenticated_page(request, "operations.html")

@app.post("/api/login")
async def login(req: LoginRequest, db: Session = Depends(get_db)):
    """Handle user login"""
    user = db.query(User).filter(User.username == req.username, User.is_active.is_(True)).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_session(db, user, settings.access_token_expire_minutes // 60)
    response = JSONResponse({"success": True, "username": user.username, "role": user.role})
    response.set_cookie("session_token", token, max_age=settings.access_token_expire_minutes * 60, httponly=True, samesite="lax", secure=False)
    response.headers["Cache-Control"] = "no-store"
    return response

@app.post("/api/logout")
async def logout(request: Request, db: Session = Depends(get_db)):
    """Handle user logout"""
    token = request.cookies.get("session_token")
    session = db.query(UserSession).filter(UserSession.token == token).first() if token else None
    if session: db.delete(session); db.commit()
    response = JSONResponse({"success": True})
    response.delete_cookie("session_token")
    return response

@app.get("/api/user")
async def get_user(user = Depends(verify_session)):
    """Get current user info"""
    return {"id": user.id, "username": user.username, "email": user.email, "role": user.role}

@app.post("/api/validate-metrics")
async def validate_metrics(metrics: MetricsRequest, user = Depends(verify_session)):
    """Validate metrics and return status"""
    pipeline = PipelineMetrics(
        metrics.drift_psi,
        metrics.missing_percent,
        metrics.f1_score,
        metrics.disparity_ratio
    )
    
    validation = pipeline.validate()
    
    return {
        "passed": validation["passed"],
        "issues": validation["issues"],
        "breached_metrics": validation["breached_metrics"],
        "metrics": {
            "drift_psi": metrics.drift_psi,
            "missing_percent": metrics.missing_percent,
            "f1_score": metrics.f1_score,
            "disparity_ratio": metrics.disparity_ratio
        },
        "thresholds": {
            "drift_psi": 0.25,
            "missing_percent": 2.0,
            "f1_score": 0.80,
            "disparity_ratio": 1.20
        }
    }

@app.get("/api/pipeline-logs")
async def get_pipeline_logs(user = Depends(verify_session)):
    """Stream pipeline logs"""
    async def log_generator():
        logs = [
            f"[{datetime.now().strftime('%H:%M:%S')}] --- Starting Azure Pipeline: SafeGuard-ML-Deploy ---",
            f"[{datetime.now().strftime('%H:%M:%S')}] Agent: Hosted Ubuntu 22.04 LTS (Deep Learning v2)",
            f"[{datetime.now().strftime('%H:%M:%S')}] Task: deepchecks.suites.full_suite execution initialized...",
            f"[{datetime.now().strftime('%H:%M:%S')}] Loading model validation artifacts...",
            f"[{datetime.now().strftime('%H:%M:%S')}] Checking Data Drift (PSI)...",
            f"[{datetime.now().strftime('%H:%M:%S')}] Checking Missing Values...",
            f"[{datetime.now().strftime('%H:%M:%S')}] Evaluating F1-Score...",
            f"[{datetime.now().strftime('%H:%M:%S')}] Assessing Segment Disparity...",
        ]
        
        for log in logs:
            yield log + "\n"
            await asyncio.sleep(0.5)

@app.post("/api/trigger-pipeline")
async def trigger_pipeline(metrics: MetricsRequest, user = Depends(verify_session)):
    """Trigger pipeline run with current metrics"""
    pipeline = PipelineMetrics(
        metrics.drift_psi,
        metrics.missing_percent,
        metrics.f1_score,
        metrics.disparity_ratio
    )
    
    validation = pipeline.validate()
    
    # Generate logs based on validation result
    logs = []
    logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] --- Starting Azure Pipeline: SafeGuard-ML-Deploy ---")
    logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Agent: Hosted Ubuntu 22.04 LTS (Deep Learning v2)")
    logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Task: deepchecks.suites.full_suite execution initialized...")
    logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Loading model validation artifacts...")
    
    logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Checking Data Drift (PSI): {metrics.drift_psi:.3f}...")
    if metrics.drift_psi >= 0.25:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] [BREACHED] Data Drift exceeds threshold (0.25) - FAILED")
    else:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] [PASSED] Data Drift within acceptable range")
    
    logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Checking Missing Values: {metrics.missing_percent:.1f}%...")
    if metrics.missing_percent >= 2.0:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] [BREACHED] Missing Values exceed threshold (2.0%) - FAILED")
    else:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] [PASSED] Missing Values within acceptable range")
    
    logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Evaluating F1-Score: {metrics.f1_score:.3f}...")
    if metrics.f1_score < 0.80:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] [BREACHED] F1-Score below minimum threshold (0.80) - FAILED")
    else:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] [PASSED] F1-Score meets performance requirements")
    
    logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Assessing Segment Disparity: {metrics.disparity_ratio:.3f}...")
    if metrics.disparity_ratio >= 1.20:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] [BREACHED] Segment Disparity exceeds fairness threshold (1.20) - FAILED")
    else:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] [PASSED] Model fairness within acceptable bounds")
    
    if validation["passed"]:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] All validation checks PASSED")
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Process exited with code 0. Deployment proceeding...")
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Promoting artifact to Model Registry...")
    else:
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Validation FAILED")
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Process exited with code 1. Deployment aborted!")
    
    return {
        "passed": validation["passed"],
        "logs": logs,
        "issues": validation["issues"],
        "breached_metrics": validation["breached_metrics"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.server_host, port=settings.server_port)
