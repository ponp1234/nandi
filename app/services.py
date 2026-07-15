"""Application services shared by API, schedules, and CI integrations."""
import operator
import time
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.core import TestExecutor
from app.models import Alert, AlertEvent, Metric, ScheduledRun, Test, TestRun


OPERATORS = {"<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge, "==": operator.eq, "!=": operator.ne}


def execute_and_store(db: Session, test: Test, data: dict, user_id: int | None = None) -> TestRun:
    started = time.perf_counter()
    run = TestRun(test_id=test.id, model_id=test.model_id, status="running", created_by_id=user_id or test.created_by_id, start_time=datetime.utcnow())
    db.add(run)
    db.commit()
    db.refresh(run)
    try:
        config = {**(test.configuration or {}), "type": test.test_type}
        result = TestExecutor(db).execute_test(config, data)
        metrics = result.get("metrics", [])
        run.passed = bool(result.get("passed"))
        run.status = "completed"
        run.failed_count = sum(not item["passed"] for item in metrics)
        run.warning_count = 0
        run.results = result
        for item in metrics:
            metric = Metric(test_run_id=run.id, metric_name=item["name"], metric_value=item["value"], threshold=item.get("threshold"), passed=item["passed"], unit=item.get("unit"), details=item.get("details"))
            db.add(metric)
            _evaluate_alerts(db, run, metric)
    except Exception as exc:
        run.status = "failed"
        run.passed = False
        run.error_count = 1
        run.error_message = str(exc)
        run.results = {"passed": False, "error": str(exc), "metrics": []}
    run.end_time = datetime.utcnow()
    run.execution_time = round(time.perf_counter() - started, 6)
    db.commit()
    db.refresh(run)
    return run


def _evaluate_alerts(db: Session, run: TestRun, metric: Metric) -> None:
    for alert in db.query(Alert).filter(Alert.enabled.is_(True), Alert.metric_name == metric.metric_name).all():
        compare = OPERATORS.get(alert.condition)
        if compare and compare(metric.metric_value, alert.threshold):
            db.add(AlertEvent(alert_id=alert.id, test_run_id=run.id, metric_name=metric.metric_name, metric_value=metric.metric_value, message=f"{alert.name}: {metric.metric_name} {alert.condition} {alert.threshold}"))


def execute_due_schedules(db: Session, user_id: int | None = None) -> list[dict]:
    now, output = datetime.utcnow(), []
    due = db.query(ScheduledRun).filter(ScheduledRun.enabled.is_(True), ScheduledRun.next_run_at <= now).all()
    for schedule in due:
        test = db.get(Test, schedule.test_id)
        if not test:
            schedule.enabled = False
            continue
        run = execute_and_store(db, test, schedule.input_data or {}, user_id)
        schedule.last_run_at = now
        schedule.next_run_at = now + timedelta(minutes=schedule.interval_minutes)
        output.append({"schedule_id": schedule.id, "run_id": run.id, "passed": run.passed})
    db.commit()
    return output
