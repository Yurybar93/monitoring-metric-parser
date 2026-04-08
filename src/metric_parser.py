from typing import Any

from src.allerts import generate_alerts_for_metric
from src.models import (
    Summary,
    Output,
    RawMetricInput,
    HostMapping,
    Error,
    RawMetric,
    Metric,
    MetricType,
)
from src.utils import (
    generate_unknown_aduno_id,
    is_numeric_string,
    parse_numeric,
    bytes_to_human_readable,
)


ALLOWED_METRIC_TYPES = {"cpu", "memory", "temperature", "disk", "network"}

TEXT_FIELDS_BY_TYPE: dict[str, set[str]] = {
    "disk": {"datastore_name"},
    "network": {"interface"},
}


def validate_metric_entry(raw_metric: RawMetric) -> list[Error]:
    """
    Prüft grundlegende Validierungsregeln für eine Metrik:
    - Hostname darf nicht leer sein
    - metric_type muss bekannt sein
    """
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


def resolve_aduno_id(hostname: str, mapping_data: HostMapping) -> str:
    """
    Gibt die aduno_id für einen Host zurück.
    Falls kein Mapping existiert, wird eine Fallback-ID generiert.
    """
    return mapping_data.host_mapping.get(hostname, generate_unknown_aduno_id(hostname))


def normalize_metric_values(
    raw_metric: RawMetric,
) -> tuple[dict[str, Any], list[Error]]:
    """
    Konvertiert numerische String-Werte in int/float.

    - Nicht-numerische Werte werden als Fehler protokolliert
    - Ungültige Felder werden aus dem Ergebnis entfernt
    - Byte-Werte erhalten zusätzlich ein menschenlesbares Format
    """
    normalized: dict[str, Any] = {}
    errors: list[Error] = []

    allowed_text_fields = TEXT_FIELDS_BY_TYPE.get(raw_metric.metric_type, set())

    for field_name, raw_value in raw_metric.values.items():
        if field_name in allowed_text_fields:
            normalized[field_name] = raw_value
            continue

        if isinstance(raw_value, str) and is_numeric_string(raw_value):
            parsed_value = parse_numeric(raw_value)
            normalized[field_name] = parsed_value

            if field_name.endswith("_bytes") or field_name.endswith("_bytes_sec"):
                normalized[f"{field_name}_human"] = bytes_to_human_readable(
                    parsed_value
                )

            continue

        errors.append(
            Error(
                host=raw_metric.host,
                metric_type=raw_metric.metric_type,
                field=field_name,
                raw_value=raw_value,
                reason="Nicht-numerischer Wert",
            )
        )

    return normalized, errors


def process_metrics_file(
    metrics_data: RawMetricInput, mapping_data: HostMapping
) -> Output:
    """
    Verarbeitet Rohmetriken:
    - validiert Einträge
    - normalisiert Werte
    - weist aduno_id zu
    - generiert Alerts

    Gibt ein strukturiertes Output-Objekt zurück.
    """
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

        normalized_data, normalization_errors = normalize_metric_values(raw_metric)
        errors.extend(normalization_errors)

        metric = Metric(
            aduno_id=resolve_aduno_id(raw_metric.host, mapping_data),
            hostname=raw_metric.host,
            type=MetricType(raw_metric.metric_type),
            data=normalized_data,
            alerts=[],
            tags=raw_metric.tags,
        )
        metric_alerts = generate_alerts_for_metric(metric)
        metric.alerts.extend(metric_alerts)
        alerts.extend(metric_alerts)

        metrics.append(metric)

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
