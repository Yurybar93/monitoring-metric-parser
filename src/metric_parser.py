from pathlib import Path

from src.models import Summary, Output, RawMetricInput, HostMapping, Error
from src.utils import load_json, save_json

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ALLOWED_METRIC_TYPES = {"cpu", "memory", "temperature", "disk", "network"}

def validate_metric_entry(raw_metric) -> list[Error]:
    errors: list[Error] = []

    if not raw_metric.host.strip():
        errors.append(
            Error(
                host=raw_metric.host,
                metric_type=raw_metric.metric_type,
                reason="Leerer Hostname",
            )
        )

    if raw_metric.metric_type not in ALLOWED_METRIC_TYPES:
        errors.append(
            Error(
                host=raw_metric.host,
                metric_type=raw_metric.metric_type,
                reason="Unbekannter metric_type",
            )
        )

    return errors

def process_metrics_file(metrics_data: RawMetricInput, mapping_data: HostMapping) -> Output:
    errors: list[Error] = []
    metrics = []
    alerts = []
    hosts_seen: set[str] = set()

    for raw_metric in metrics_data.raw_metrics:
        entry_errors = validate_metric_entry(raw_metric)

        if entry_errors:
            errors.extend(entry_errors)
            continue

        hosts_seen.add(raw_metric.host)
    summary = Summary(
        total_raw=len(metrics_data.raw_metrics),
        processed_ok=len(metrics),
        errors=len(errors),
        alerts_generated=len(alerts),
        hosts_seen=len(hosts_seen),
    )

    return Output(
        processed_at=metrics_data.collection_timestamp,
        source=metrics_data.source,
        metrics=metrics,
        errors=errors,
        alerts=alerts,
        summary=summary,
    )


def main() -> None:
    raw_metrics_dict = load_json(DATA_DIR / "metrics_raw.json")
    host_mapping_dict = load_json(DATA_DIR / "host_mapping.json")

    metrics_data = RawMetricInput.model_validate(raw_metrics_dict)
    mapping_data = HostMapping.model_validate(host_mapping_dict)

    result = process_metrics_file(metrics_data, mapping_data)

    save_json(BASE_DIR / "output.json", result.model_dump(mode="json"))

if __name__ == "__main__":
    main()