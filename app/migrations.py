"""Small, deterministic SQLite migration runner.

SQLAlchemy creates new tables; this ledger records application-level migrations and
keeps seed data repeatable without requiring an external database service.
"""
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import engine
from app.models import User, MLModel, Test
from app.security import hash_password


MIGRATIONS = [
    (1, "initial_quality_platform_schema"),
    (2, "sessions_alert_events_schedules_integrations"),
]


def run_migrations() -> None:
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL, applied_at DATETIME DEFAULT CURRENT_TIMESTAMP)"))
        applied = {row[0] for row in connection.execute(text("SELECT version FROM schema_migrations"))}
        for version, name in MIGRATIONS:
            if version not in applied:
                connection.execute(text("INSERT INTO schema_migrations(version, name) VALUES (:version, :name)"), {"version": version, "name": name})


def seed_database(db: Session) -> None:
    existing_admin = db.query(User).filter(User.username == "admin").first()
    if not existing_admin:
        db.add(User(username="admin", email="admin@nandi.local", password_hash=hash_password("password123"), role="admin", is_active=True))
    elif not existing_admin.password_hash:
        existing_admin.password_hash = hash_password("password123")
    if not db.query(User).filter(User.username == "user").first():
        db.add(User(username="user", email="user@nandi.local", password_hash=hash_password("user123"), role="user", is_active=True))
    if not db.query(MLModel).first():
        db.add(MLModel(name="Churn Risk", description="Customer retention classifier", version="1.0.0", model_type="classification", framework="scikit-learn", baseline_metrics={"accuracy": 0.86, "f1_score": 0.84}))
    db.commit()
    if not db.query(Test).first():
        admin, model = db.query(User).filter(User.username == "admin").first(), db.query(MLModel).first()
        templates = [
            ("Input data quality", "data_quality", {"missing_values_threshold": 5, "duplicates_threshold": 2}),
            ("Feature drift", "statistical", {"shift_threshold": .15}),
            ("Classification quality", "performance", {"model_type": "classification", "accuracy_threshold": .8, "f1_score_threshold": .8}),
            ("Segment fairness", "fairness", {"disparity_threshold": 1.2}),
            ("Expected behavior", "behavior", {"pass_rate_threshold": .9}),
            ("Serving contract", "integration", {"expected_status": 200, "latency_threshold_ms": 500, "required_response_keys": ["prediction"]}),
        ]
        for name, kind, config in templates:
            db.add(Test(name=name, description=f"Default {kind.replace('_', ' ')} quality gate", test_type=kind, model_id=model.id, configuration=config, acceptance_criteria=config, created_by_id=admin.id))
        db.commit()
