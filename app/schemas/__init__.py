"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel as PydanticBaseModel, ConfigDict, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import enum

class BaseModel(PydanticBaseModel):
    """Project schema base allowing domain fields such as model_id/model_type."""
    model_config = ConfigDict(protected_namespaces=())

# User Schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    role: str = "user"

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

class UserUpdate(BaseModel):
    email: Optional[str] = Field(None, pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    role: Optional[str] = None

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# ML Model Schemas
class MLModelBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    version: str = "1.0.0"
    model_type: str
    framework: str

class MLModelCreate(MLModelBase):
    pass

class MLModelUpdate(BaseModel):
    description: Optional[str] = None
    version: Optional[str] = None
    baseline_metrics: Optional[Dict[str, Any]] = None

class MLModelResponse(MLModelBase):
    id: int
    file_path: Optional[str]
    baseline_metrics: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Dataset Schemas
class DatasetBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    dataset_type: str  # training, validation, test, production
    
class DatasetCreate(DatasetBase):
    model_id: int
    file_path: str
    file_size: int
    row_count: int
    column_count: int
    columns_info: Dict[str, Any]

class DatasetResponse(DatasetBase):
    id: int
    model_id: int
    file_path: str
    file_size: int
    row_count: int
    column_count: int
    columns_info: Dict[str, Any]
    statistics: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Test Schemas
class TestBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    test_type: str

class TestCreate(TestBase):
    model_id: int
    dataset_id: Optional[int] = None
    configuration: Dict[str, Any]
    acceptance_criteria: Dict[str, Any]

class TestUpdate(BaseModel):
    description: Optional[str] = None
    configuration: Optional[Dict[str, Any]] = None
    acceptance_criteria: Optional[Dict[str, Any]] = None

class TestResponse(TestBase):
    id: int
    model_id: int
    dataset_id: Optional[int]
    configuration: Dict[str, Any]
    acceptance_criteria: Dict[str, Any]
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Test Run Schemas
class MetricResponse(BaseModel):
    id: int
    metric_name: str
    metric_value: float
    threshold: Optional[float]
    passed: bool
    unit: Optional[str]
    details: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True

class TestRunBase(BaseModel):
    test_id: int
    model_id: int

class TestRunCreate(TestRunBase):
    pass

class TestRunResponse(TestRunBase):
    id: int
    status: str
    passed: Optional[bool]
    failed_count: int
    error_count: int
    warning_count: int
    results: Optional[Dict[str, Any]]
    error_message: Optional[str]
    execution_time: Optional[float]
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    metrics: List[MetricResponse]
    created_at: datetime
    
    class Config:
        from_attributes = True

class TestRunDetailResponse(TestRunResponse):
    test: TestResponse
    model: MLModelResponse

# Alert Schemas
class AlertBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    metric_name: str
    condition: str  # <, >, <=, >=, ==, !=
    threshold: float
    severity: str  # low, medium, high, critical
    notification_channels: List[str]

class AlertCreate(AlertBase):
    pass

class AlertUpdate(BaseModel):
    description: Optional[str] = None
    threshold: Optional[float] = None
    severity: Optional[str] = None
    notification_channels: Optional[List[str]] = None
    enabled: Optional[bool] = None

class AlertResponse(AlertBase):
    id: int
    enabled: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Batch Test Execution
class BatchTestExecutionRequest(BaseModel):
    test_ids: List[int]
    model_id: int

class BatchTestExecutionResponse(BaseModel):
    execution_id: str
    test_count: int
    status: str
    created_at: datetime

class TestExecutionRequest(BaseModel):
    data: Dict[str, Any] = Field(default_factory=dict)
