from pathlib import Path

from src.models import Summary, Output, RawMetricInput, HostMapping
from src.utils import load_json, save_json

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

def process_metrics_file(metrics_data: RawMetricInput, mapping_data: HostMapping) -> Output:
    summary = Summary(
        total_raw=len(metrics_data.raw_metrics),
        processed_ok=0,
        errors=0,
        alerts_generated=0,
        hosts_seen=0,
    )

    return Output(
        processed_at=metrics_data.collection_timestamp,
        source=metrics_data.source,
        metrics=[],
        errors=[],
        alerts=[],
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