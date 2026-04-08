import hashlib

from src.metric_parser import process_metrics_file
from src.models import RawMetricInput, HostMapping


def test_process_valid_cpu_metric():
    metrics_data = RawMetricInput.model_validate(
        {
            "collection_timestamp": "2025-04-02T10:15:00Z",
            "source": "test-source",
            "raw_metrics": [
                {
                    "host": "esx-prod-01.customer-a.local",
                    "metric_type": "cpu",
                    "values": {
                        "usage_percent": "78.5",
                        "cores": "16",
                        "mhz_per_core": "2400",
                    },
                    "tags": {"cluster": "prod-a"},
                }
            ],
        }
    )

    mapping_data = HostMapping.model_validate(
        {
            "host_mapping": {
                "esx-prod-01.customer-a.local": "ADN-HOST-0001",
            }
        }
    )

    result = process_metrics_file(metrics_data, mapping_data)

    assert result.processed_at == "2025-04-02T10:15:00Z"
    assert result.source == "test-source"

    assert len(result.metrics) == 1
    metric = result.metrics[0]

    assert metric.aduno_id == "ADN-HOST-0001"
    assert metric.hostname == "esx-prod-01.customer-a.local"
    assert metric.type.value == "cpu"
    assert metric.data["usage_percent"] == 78.5
    assert metric.data["cores"] == 16
    assert metric.data["mhz_per_core"] == 2400
    assert metric.tags == {"cluster": "prod-a"}

    assert result.errors == []
    assert result.alerts == []

    assert result.summary.total_raw == 1
    assert result.summary.processed_ok == 1
    assert result.summary.errors == 0
    assert result.summary.alerts_generated == 0
    assert result.summary.hosts_seen == 1


def test_non_numeric_value_is_reported_but_metric_is_still_processed():
    metrics_data = RawMetricInput.model_validate(
        {
            "collection_timestamp": "2025-04-02T10:15:00Z",
            "source": "test-source",
            "raw_metrics": [
                {
                    "host": "esx-prod-02.customer-a.local",
                    "metric_type": "cpu",
                    "values": {
                        "usage_percent": "ERROR_READ",
                        "cores": "32",
                        "mhz_per_core": "3200",
                    },
                    "tags": {"cluster": "prod-a"},
                }
            ],
        }
    )

    mapping_data = HostMapping.model_validate(
        {
            "host_mapping": {
                "esx-prod-02.customer-a.local": "ADN-HOST-0002",
            }
        }
    )

    result = process_metrics_file(metrics_data, mapping_data)

    assert len(result.metrics) == 1
    metric = result.metrics[0]

    assert metric.aduno_id == "ADN-HOST-0002"
    assert "usage_percent" not in metric.data
    assert metric.data["cores"] == 32
    assert metric.data["mhz_per_core"] == 3200

    assert len(result.errors) == 1
    error = result.errors[0]
    assert error.host == "esx-prod-02.customer-a.local"
    assert error.metric_type == "cpu"
    assert error.field == "usage_percent"
    assert error.raw_value == "ERROR_READ"
    assert error.reason == "Nicht-numerischer Wert"

    assert result.summary.total_raw == 1
    assert result.summary.processed_ok == 1
    assert result.summary.errors == 1
    assert result.summary.hosts_seen == 1


def test_generates_alerts_and_fallback_aduno_id_for_unknown_host():
    host = "unknown-host.local"

    metrics_data = RawMetricInput.model_validate(
        {
            "collection_timestamp": "2025-04-02T10:15:00Z",
            "source": "test-source",
            "raw_metrics": [
                {
                    "host": host,
                    "metric_type": "memory",
                    "values": {
                        "total_bytes": "100",
                        "used_bytes": "90",
                        "swap_used_bytes": "2147483648",
                    },
                    "tags": {},
                },
                {
                    "host": host,
                    "metric_type": "temperature",
                    "values": {
                        "cpu_temp_celsius": "82",
                    },
                    "tags": {},
                },
                {
                    "host": host,
                    "metric_type": "network",
                    "values": {
                        "interface": "vmnic0",
                        "errors_in": "0",
                        "errors_out": "3",
                    },
                    "tags": {},
                },
            ],
        }
    )

    mapping_data = HostMapping.model_validate({"host_mapping": {}})

    result = process_metrics_file(metrics_data, mapping_data)

    expected_hash = hashlib.sha256(host.encode("utf-8")).hexdigest()[:8]
    expected_aduno_id = f"ADN-HOST-UNKNOWN-{expected_hash}"

    assert len(result.metrics) == 3
    assert all(metric.aduno_id == expected_aduno_id for metric in result.metrics)

    alert_types = {alert.type for alert in result.alerts}
    assert "memory_usage_high" in alert_types
    assert "swap_usage_high" in alert_types
    assert "cpu_temp_critical" in alert_types
    assert "network_errors_detected" in alert_types

    assert result.summary.total_raw == 3
    assert result.summary.processed_ok == 3
    assert result.summary.errors == 0
    assert result.summary.alerts_generated == 4
    assert result.summary.hosts_seen == 1
