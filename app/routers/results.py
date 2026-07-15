"""Persisted result retrieval, comparison, trend, and report APIs."""
import csv
import io
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from database import get_db
from app.models import Metric, MLModel, TestRun, User
from app.security import current_user

router = APIRouter(prefix="/api/results", tags=["results"], dependencies=[Depends(current_user)])

def _summary(run: TestRun) -> dict:
    return {"id": run.id, "test_id": run.test_id, "test_name": run.test.name if run.test else None, "test_type": run.test.test_type if run.test else None, "model_id": run.model_id, "model_name": run.model.name if run.model else None, "status": run.status, "passed": run.passed, "failed_count": run.failed_count, "error_count": run.error_count, "execution_time": run.execution_time, "created_at": run.created_at}

@router.get("")
def list_results(db: Session = Depends(get_db), skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200), status: str | None = None, passed: bool | None = None):
    query = db.query(TestRun)
    if status: query = query.filter(TestRun.status == status)
    if passed is not None: query = query.filter(TestRun.passed == passed)
    return [_summary(run) for run in query.order_by(TestRun.created_at.desc()).offset(skip).limit(limit).all()]

@router.get("/summary/overall")
def overall(db: Session = Depends(get_db)):
    runs = db.query(TestRun).all(); complete = [r for r in runs if r.passed is not None]
    return {"total_runs": len(runs), "passed": sum(r.passed is True for r in runs), "failed": sum(r.passed is False for r in runs), "running": sum(r.status in ("pending", "running") for r in runs), "pass_rate": round(sum(r.passed is True for r in complete) / len(complete), 4) if complete else 0, "avg_execution_time": round(sum(r.execution_time or 0 for r in runs) / len(runs), 4) if runs else 0}

@router.get("/history/trends")
def trends(days: int = Query(14, ge=1, le=365), db: Session = Depends(get_db)):
    start = datetime.utcnow().date() - timedelta(days=days - 1)
    buckets = {(start + timedelta(days=i)).isoformat(): {"total": 0, "passed": 0, "failed": 0} for i in range(days)}
    for run in db.query(TestRun).filter(TestRun.created_at >= datetime.combine(start, datetime.min.time())).all():
        day = run.created_at.date().isoformat(); buckets[day]["total"] += 1; buckets[day]["passed" if run.passed else "failed"] += 1
    return {"period_days": days, "daily_stats": [{"date": day, **values} for day, values in buckets.items()]}

@router.get("/compare")
def compare(run_ids: list[int] = Query(...), db: Session = Depends(get_db)):
    runs = db.query(TestRun).filter(TestRun.id.in_(run_ids)).all()
    if len(runs) != len(set(run_ids)): raise HTTPException(404, detail="One or more runs were not found")
    names = sorted({m.metric_name for r in runs for m in r.metrics})
    return {"runs": [_summary(r) for r in runs], "metrics": [{"name": name, "values": [{"run_id": r.id, "value": next((m.metric_value for m in r.metrics if m.metric_name == name), None)} for r in runs]} for name in names]}

@router.get("/metrics/{metric_name}")
def metric_history(metric_name: str, days: int = Query(30, ge=1, le=365), db: Session = Depends(get_db)):
    since = datetime.utcnow() - timedelta(days=days)
    metrics = db.query(Metric).filter(Metric.metric_name == metric_name, Metric.created_at >= since).order_by(Metric.created_at).all()
    values = [m.metric_value for m in metrics]
    return {"metric_name": metric_name, "data_points": [{"run_id": m.test_run_id, "value": m.metric_value, "threshold": m.threshold, "passed": m.passed, "timestamp": m.created_at} for m in metrics], "statistics": {"min": min(values) if values else 0, "max": max(values) if values else 0, "avg": sum(values) / len(values) if values else 0}}

@router.get("/{result_id}/report")
def report(result_id: int, format: str = Query("html", pattern=r"^(html|csv|json)$"), db: Session = Depends(get_db)):
    run = db.get(TestRun, result_id)
    if not run: raise HTTPException(404, detail="Result not found")
    data = {**_summary(run), "metrics": [{"name": m.metric_name, "value": m.metric_value, "threshold": m.threshold, "passed": m.passed, "unit": m.unit} for m in run.metrics], "error": run.error_message}
    if format == "json": return data
    if format == "csv":
        output = io.StringIO(); writer = csv.DictWriter(output, fieldnames=["name", "value", "threshold", "passed", "unit"]); writer.writeheader(); writer.writerows(data["metrics"])
        return Response(output.getvalue(), media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="nandi-run-{run.id}.csv"'})
    rows = "".join(f"<tr><td>{m['name']}</td><td>{m['value']}</td><td>{m['threshold'] or '—'}</td><td>{'Pass' if m['passed'] else 'Fail'}</td></tr>" for m in data["metrics"])
    html = f"<!doctype html><html><head><meta charset='utf-8'><title>Nandi report #{run.id}</title><style>body{{font:15px system-ui;color:#17201c;max-width:900px;margin:48px auto;padding:0 24px}}h1{{font-size:32px}}.status{{color:{'#087f5b' if run.passed else '#c92a2a'}}}table{{width:100%;border-collapse:collapse;margin-top:30px}}th,td{{padding:12px;border-bottom:1px solid #ddd;text-align:left}}small{{color:#66736d}}</style></head><body><small>NANDI QUALITY REPORT</small><h1>{data['test_name']}</h1><p class='status'><strong>{'PASSED' if run.passed else 'FAILED'}</strong> · Run #{run.id}</p><p>Model: {data['model_name']} · Executed: {run.created_at}</p><table><thead><tr><th>Metric</th><th>Value</th><th>Threshold</th><th>Result</th></tr></thead><tbody>{rows}</tbody></table></body></html>"
    return Response(html, media_type="text/html")

@router.get("/{result_id}")
def result(result_id: int, db: Session = Depends(get_db)):
    run = db.get(TestRun, result_id)
    if not run: raise HTTPException(404, detail="Result not found")
    return {**_summary(run), "start_time": run.start_time, "end_time": run.end_time, "error": run.error_message, "results": run.results, "metrics": [{"id": m.id, "name": m.metric_name, "value": m.metric_value, "threshold": m.threshold, "passed": m.passed, "unit": m.unit, "details": m.details} for m in run.metrics]}

@router.delete("/{result_id}", status_code=204)
def delete_result(result_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    run = db.get(TestRun, result_id)
    if not run: raise HTTPException(404, detail="Result not found")
    db.delete(run); db.commit()
