import pytest
from app.core import TestExecutor

executor = TestExecutor()

@pytest.mark.parametrize("kind,config,data,metric", [
    ("data_quality", {"missing_values_threshold": 40}, {"columns": {"x": [1, None, 2]}}, "missing_values_pct"),
    ("statistical", {"shift_threshold": .2}, {"baseline": {"x": [10, 10]}, "current": {"x": [11, 11]}}, "drift_x"),
    ("performance", {"model_type": "classification"}, {"y_true": [1, 0, 1], "y_pred": [1, 0, 1]}, "accuracy"),
    ("fairness", {"disparity_threshold": 1.2}, {"protected_groups": ["a", "a", "b", "b"], "y_pred": [1, 0, 1, 0]}, "demographic_parity_ratio"),
    ("behavior", {"pass_rate_threshold": 1}, {"cases": [{"expected": 1, "actual": 1}]}, "behavior_pass_rate"),
    ("integration", {"expected_status": 200}, {"status_code": 200, "latency_ms": 20, "response": {}}, "http_status"),
])
def test_all_supported_types(kind, config, data, metric):
    result = executor.execute_test({"type": kind, **config}, data)
    assert result["passed"] is True
    assert metric in [item["name"] for item in result["metrics"]]

def test_performance_rejects_mismatched_vectors():
    with pytest.raises(ValueError, match="equal length"):
        executor.execute_test({"type": "performance"}, {"y_true": [1], "y_pred": []})
