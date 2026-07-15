"""
SQLAlchemy ORM models for Nandi application
"""
from database import Base
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    password_hash = Column(String(255))
    role = Column(String(20), default="user")  # admin, user, viewer
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    tests = relationship("Test", back_populates="created_by")
    test_runs = relationship("TestRun", back_populates="created_by")
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")

class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(Integer, primary_key=True)
    token = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    user = relationship("User", back_populates="sessions")

class MLModel(Base):
    __tablename__ = "ml_models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True)
    description = Column(Text, nullable=True)
    version = Column(String(20), default="1.0.0")
    model_type = Column(String(50))  # classification, regression, nlp, etc.
    framework = Column(String(50))  # sklearn, tensorflow, pytorch, etc.
    file_path = Column(String(255), nullable=True)
    baseline_metrics = Column(JSON, nullable=True)  # Store baseline metrics
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    datasets = relationship("Dataset", back_populates="model")
    tests = relationship("Test", back_populates="model")
    test_runs = relationship("TestRun", back_populates="model")

class Dataset(Base):
    __tablename__ = "datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ml_models.id"))
    name = Column(String(100), index=True)
    description = Column(Text, nullable=True)
    dataset_type = Column(String(20))  # training, validation, test, production
    file_path = Column(String(255))
    file_size = Column(Integer)  # in bytes
    row_count = Column(Integer)
    column_count = Column(Integer)
    columns_info = Column(JSON)  # Column names and types
    statistics = Column(JSON, nullable=True)  # Basic statistics
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    model = relationship("MLModel", back_populates="datasets")
    tests = relationship("Test", back_populates="dataset")

class TestType(str, enum.Enum):
    DATA_QUALITY = "data_quality"
    STATISTICAL = "statistical"
    PERFORMANCE = "performance"
    FAIRNESS = "fairness"
    BEHAVIOR = "behavior"
    INTEGRATION = "integration"

class Test(Base):
    __tablename__ = "tests"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    description = Column(Text, nullable=True)
    test_type = Column(String(50))  # Type of test
    model_id = Column(Integer, ForeignKey("ml_models.id"))
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=True)
    configuration = Column(JSON)  # Test configuration
    acceptance_criteria = Column(JSON)  # Thresholds and acceptance rules
    created_by_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    model = relationship("MLModel", back_populates="tests")
    dataset = relationship("Dataset", back_populates="tests")
    created_by = relationship("User", back_populates="tests")
    test_runs = relationship("TestRun", back_populates="test")

class TestRunStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TestRun(Base):
    __tablename__ = "test_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("tests.id"))
    model_id = Column(Integer, ForeignKey("ml_models.id"))
    status = Column(String(20), default="pending")  # pending, running, completed, failed
    passed = Column(Boolean, nullable=True)
    failed_count = Column(Integer, default=0)
    error_count = Column(Integer, default=0)
    warning_count = Column(Integer, default=0)
    results = Column(JSON, nullable=True)  # All test results
    error_message = Column(Text, nullable=True)
    execution_time = Column(Float, nullable=True)  # in seconds
    start_time = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    test = relationship("Test", back_populates="test_runs")
    model = relationship("MLModel", back_populates="test_runs")
    created_by = relationship("User", back_populates="test_runs")
    metrics = relationship("Metric", back_populates="test_run", cascade="all, delete-orphan")

class Metric(Base):
    __tablename__ = "metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    test_run_id = Column(Integer, ForeignKey("test_runs.id"))
    metric_name = Column(String(100), index=True)
    metric_value = Column(Float)
    threshold = Column(Float, nullable=True)
    passed = Column(Boolean)
    unit = Column(String(50), nullable=True)
    details = Column(JSON, nullable=True)  # Additional metric details
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    test_run = relationship("TestRun", back_populates="metrics")

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True)
    description = Column(Text, nullable=True)
    metric_name = Column(String(100))
    condition = Column(String(10))  # <, >, <=, >=, ==, !=
    threshold = Column(Float)
    severity = Column(String(20))  # low, medium, high, critical
    enabled = Column(Boolean, default=True)
    notification_channels = Column(JSON)  # email, slack, webhook, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    events = relationship("AlertEvent", back_populates="alert", cascade="all, delete-orphan")

class AlertEvent(Base):
    __tablename__ = "alert_events"

    id = Column(Integer, primary_key=True)
    alert_id = Column(Integer, ForeignKey("alerts.id", ondelete="CASCADE"), nullable=False)
    test_run_id = Column(Integer, ForeignKey("test_runs.id", ondelete="CASCADE"), nullable=False)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    message = Column(Text, nullable=False)
    acknowledged = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    alert = relationship("Alert", back_populates="events")

class ScheduledRun(Base):
    __tablename__ = "scheduled_runs"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    test_id = Column(Integer, ForeignKey("tests.id", ondelete="CASCADE"), nullable=False)
    interval_minutes = Column(Integer, nullable=False)
    enabled = Column(Boolean, default=True, nullable=False)
    next_run_at = Column(DateTime, nullable=False)
    last_run_at = Column(DateTime, nullable=True)
    input_data = Column(JSON, default=dict)
    created_at = Column(DateTime, server_default=func.now())

class Integration(Base):
    __tablename__ = "integrations"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    provider = Column(String(30), nullable=False)
    webhook_url = Column(String(500), nullable=True)
    secret = Column(String(255), nullable=True)
    enabled = Column(Boolean, default=True, nullable=False)
    configuration = Column(JSON, default=dict)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100))
    resource_type = Column(String(50))  # test, model, dataset, etc.
    resource_id = Column(Integer)
    details = Column(JSON, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
