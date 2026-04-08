from typing import List

from src.models import Metric, Alert


def generate_alerts_for_metric(metric: Metric) -> List[Alert]:
    alerts: List[Alert] = []

    data = metric.data
    aduno_id = metric.aduno_id

    # CPU Usage > 90%
    if metric.type.value == "cpu":
        usage = data.get("usage_percent")
        if isinstance(usage, (int, float)) and usage > 90:
            alerts.append(
                Alert(
                    aduno_id=aduno_id,
                    type="cpu_usage_high",
                    severity="warning",
                    message=f"CPU-Auslastung bei {usage:.1f}%",
                    threshold=90.0,
                )
            )

    # Memory Usage > 85%
    if metric.type.value == "memory":
        total = data.get("total_bytes")
        used = data.get("used_bytes")

        if all(isinstance(x, (int, float)) for x in (total, used)) and total > 0:
            usage_percent = (used / total) * 100

            if usage_percent > 85:
                alerts.append(
                    Alert(
                        aduno_id=aduno_id,
                        type="memory_usage_high",
                        severity="warning",
                        message=f"RAM-Auslastung bei {usage_percent:.1f}%",
                        threshold=85.0,
                    )
                )

        # Swap Usage > 1 GB
        swap = data.get("swap_used_bytes")
        if isinstance(swap, (int, float)) and swap > 1_000_000_000:
            alerts.append(
                Alert(
                    aduno_id=aduno_id,
                    type="swap_usage_high",
                    severity="warning",
                    message=f"Swap-Verbrauch bei {swap / (1024**3):.1f} GB",
                    threshold=1.0,
                )
            )

    # Temperature > 80°C
    if metric.type.value == "temperature":
        cpu_temp = data.get("cpu_temp_celsius")
        if isinstance(cpu_temp, (int, float)) and cpu_temp > 80:
            alerts.append(
                Alert(
                    aduno_id=aduno_id,
                    type="cpu_temp_critical",
                    severity="critical",
                    message=f"CPU-Temperatur bei {cpu_temp}°C",
                    threshold=80,
                )
            )

    # Disk Free < 10%
    if metric.type.value == "disk":
        capacity = data.get("capacity_bytes")
        free = data.get("free_bytes")
        datastore = data.get("datastore_name", "unknown")

        if all(isinstance(x, (int, float)) for x in (capacity, free)) and capacity > 0:
            free_percent = (free / capacity) * 100

            if free_percent < 10:
                alerts.append(
                    Alert(
                        aduno_id=aduno_id,
                        type="disk_usage_high",
                        severity="critical",
                        message=f"Datastore {datastore} nur noch {free_percent:.1f}% frei",
                        threshold=10.0,
                    )
                )

    # Network Errors > 0
    if metric.type.value == "network":
        errors_in = data.get("errors_in", 0)
        errors_out = data.get("errors_out", 0)

        total_errors = 0
        if isinstance(errors_in, (int, float)):
            total_errors += errors_in
        if isinstance(errors_out, (int, float)):
            total_errors += errors_out

        if total_errors > 0:
            alerts.append(
                Alert(
                    aduno_id=aduno_id,
                    type="network_errors_detected",
                    severity="info",
                    message=f"Netzwerk-Fehler erkannt ({int(total_errors)})",
                    threshold=0,
                )
            )

    return alerts
