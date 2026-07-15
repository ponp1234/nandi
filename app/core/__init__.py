"""Deterministic test engine and dependency-light metric calculators."""
from collections import Counter
from datetime import datetime
from math import sqrt
from typing import Any, Dict, List, Tuple


def _metric(name: str, value: float, threshold: float | None, passed: bool, unit: str | None = None, details: dict | None = None) -> dict:
    return {"name": name, "value": round(float(value), 6), "threshold": threshold, "passed": bool(passed), "unit": unit, "details": details or {}}


class MetricsCalculator:
    @staticmethod
    def calculate_classification_metrics(y_true: List, y_pred: List) -> Dict[str, float]:
        if not y_true or len(y_true) != len(y_pred):
            raise ValueError("y_true and y_pred must be non-empty and have equal length")
        labels = set(y_true) | set(y_pred)
        accuracy = sum(a == b for a, b in zip(y_true, y_pred)) / len(y_true)
        weighted_precision = weighted_recall = weighted_f1 = 0.0
        for label in labels:
            tp = sum(a == label and b == label for a, b in zip(y_true, y_pred))
            fp = sum(a != label and b == label for a, b in zip(y_true, y_pred))
            fn = sum(a == label and b != label for a, b in zip(y_true, y_pred))
            support = sum(a == label for a in y_true)
            precision = tp / (tp + fp) if tp + fp else 0
            recall = tp / (tp + fn) if tp + fn else 0
            f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
            weight = support / len(y_true)
            weighted_precision += precision * weight
            weighted_recall += recall * weight
            weighted_f1 += f1 * weight
        return {"accuracy": accuracy, "precision": weighted_precision, "recall": weighted_recall, "f1_score": weighted_f1}

    @staticmethod
    def calculate_regression_metrics(y_true: List[float], y_pred: List[float]) -> Dict[str, float]:
        if not y_true or len(y_true) != len(y_pred):
            raise ValueError("y_true and y_pred must be non-empty and have equal length")
        errors = [float(a) - float(b) for a, b in zip(y_true, y_pred)]
        mse = sum(e * e for e in errors) / len(errors)
        mean = sum(y_true) / len(y_true)
        total = sum((v - mean) ** 2 for v in y_true)
        return {"mse": mse, "rmse": sqrt(mse), "mae": sum(abs(e) for e in errors) / len(errors), "r2_score": 1 - sum(e * e for e in errors) / total if total else 0.0}

    @staticmethod
    def detect_drift(baseline_data: Dict[str, List[Any]], current_data: Dict[str, List[Any]]) -> Dict[str, Any]:
        output = {}
        for name, baseline in baseline_data.items():
            current = current_data.get(name, [])
            base = [float(v) for v in baseline if v is not None]
            now = [float(v) for v in current if v is not None]
            if not base or not now:
                continue
            shift = abs(sum(now) / len(now) - sum(base) / len(base)) / max(abs(sum(base) / len(base)), 1e-10)
            output[name] = {"drift_percentage": shift, "drift_detected": shift > 0.15}
        return output


class TestExecutor:
    SUPPORTED_TYPES = {"data_quality", "statistical", "performance", "fairness", "behavior", "integration"}

    def __init__(self, db=None):
        self.db = db

    def execute_test(self, test_config: Dict[str, Any], data: Dict[str, Any] | None = None, model: Any = None) -> Dict[str, Any]:
        config, payload = test_config or {}, data or {}
        test_type = config.get("type") or config.get("test_type")
        if test_type not in self.SUPPORTED_TYPES:
            raise ValueError(f"Unsupported test type: {test_type}. Expected one of {sorted(self.SUPPORTED_TYPES)}")
        handler = getattr(self, f"_run_{test_type}_test")
        metrics = handler(config, payload)
        return {"test_type": test_type, "passed": all(m["passed"] for m in metrics), "metrics": metrics, "timestamp": datetime.utcnow().isoformat() + "Z"}

    def _run_data_quality_test(self, config, data):
        columns = data.get("columns", data)
        values = [v for col in columns.values() if isinstance(col, list) for v in col]
        total = len(values)
        missing = sum(v is None for v in values)
        rows = list(zip(*[v for v in columns.values() if isinstance(v, list)])) if columns else []
        duplicates = len(rows) - len({tuple(map(repr, row)) for row in rows}) if rows else 0
        missing_threshold = config.get("missing_values_threshold", 5.0)
        duplicate_threshold = config.get("duplicates_threshold", 1.0)
        missing_pct = missing / total * 100 if total else 0
        duplicate_pct = duplicates / len(rows) * 100 if rows else 0
        metrics = [_metric("missing_values_pct", missing_pct, missing_threshold, missing_pct <= missing_threshold, "%")]
        if config.get("check_duplicates", True):
            metrics.append(_metric("duplicate_rows_pct", duplicate_pct, duplicate_threshold, duplicate_pct <= duplicate_threshold, "%"))
        expected = config.get("required_columns", [])
        if expected:
            absent = [c for c in expected if c not in columns]
            metrics.append(_metric("missing_required_columns", len(absent), 0, not absent, details={"columns": absent}))
        return metrics

    def _run_statistical_test(self, config, data):
        threshold = config.get("shift_threshold", 0.15)
        drift = MetricsCalculator.detect_drift(data.get("baseline", config.get("baseline", {})), data.get("current", {}))
        if not drift:
            return [_metric("distribution_shift", 0, threshold, True, details={"note": "No comparable numeric columns"})]
        return [_metric(f"drift_{name}", item["drift_percentage"], threshold, item["drift_percentage"] <= threshold, "%") for name, item in drift.items()]

    def _run_performance_test(self, config, data, model=None):
        model_type = config.get("model_type", "classification")
        values = MetricsCalculator.calculate_regression_metrics(data.get("y_true", []), data.get("y_pred", [])) if model_type == "regression" else MetricsCalculator.calculate_classification_metrics(data.get("y_true", []), data.get("y_pred", []))
        defaults = {"accuracy": .8, "precision": .8, "recall": .8, "f1_score": .8, "mse": .2, "rmse": .45, "mae": .3, "r2_score": .7}
        lower_is_better = {"mse", "rmse", "mae"}
        return [_metric(name, value, config.get(f"{name}_threshold", defaults[name]), value <= config.get(f"{name}_threshold", defaults[name]) if name in lower_is_better else value >= config.get(f"{name}_threshold", defaults[name])) for name, value in values.items()]

    def _run_fairness_test(self, config, data, model=None):
        groups, outcomes = data.get("protected_groups", []), data.get("y_pred", [])
        if not groups or len(groups) != len(outcomes):
            raise ValueError("fairness tests require equal-length protected_groups and y_pred")
        rates = {group: sum(bool(y) for g, y in zip(groups, outcomes) if g == group) / sum(g == group for g in groups) for group in set(groups)}
        minimum, maximum = min(rates.values()), max(rates.values())
        ratio = (maximum / minimum) if minimum > 0 else (1_000_000_000 if maximum > 0 else 1.0)
        threshold = config.get("disparity_threshold", 1.2)
        return [_metric("demographic_parity_ratio", ratio, threshold, ratio <= threshold, details={"selection_rates": rates})]

    def _run_behavior_test(self, config, data, model=None):
        cases = data.get("cases", [])
        if not cases:
            raise ValueError("behavior tests require a cases array")
        passed = sum(case.get("actual") == case.get("expected") for case in cases)
        rate = passed / len(cases)
        threshold = config.get("pass_rate_threshold", 1.0)
        return [_metric("behavior_pass_rate", rate, threshold, rate >= threshold, details={"passed_cases": passed, "total_cases": len(cases)})]

    def _run_integration_test(self, config, data, model=None):
        status = int(data.get("status_code", 0))
        latency = float(data.get("latency_ms", 0))
        expected_status = int(config.get("expected_status", 200))
        latency_threshold = float(config.get("latency_threshold_ms", 500))
        required = set(config.get("required_response_keys", []))
        missing = sorted(required - set(data.get("response", {}).keys()))
        return [_metric("http_status", status, expected_status, status == expected_status), _metric("latency_ms", latency, latency_threshold, latency <= latency_threshold, "ms"), _metric("missing_response_keys", len(missing), 0, not missing, details={"keys": missing})]


class DataValidator:
    @staticmethod
    def validate_schema(data: Dict[str, List[Any]], schema: Dict[str, str]) -> Tuple[bool, List[str]]:
        errors = []
        types = {"numeric": (int, float), "string": (str,), "boolean": (bool,)}
        for column, expected in schema.items():
            if column not in data:
                errors.append(f"Missing column: {column}")
            elif expected in types and any(value is not None and not isinstance(value, types[expected]) for value in data[column]):
                errors.append(f"Column {column} should be {expected}")
        return not errors, errors

    @staticmethod
    def get_data_statistics(data: Dict[str, List[Any]]) -> Dict[str, Any]:
        return {"columns": list(data), "row_count": max((len(v) for v in data.values()), default=0), "missing_count": {k: sum(x is None for x in v) for k, v in data.items()}, "missing_percentage": {k: (sum(x is None for x in v) / len(v) * 100 if v else 0) for k, v in data.items()}}
