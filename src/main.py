from pathlib import Path

from src.metric_parser import process_metrics_file
from src.models import RawMetricInput, HostMapping
from src.utils import load_json, save_json

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def main() -> None:
    raw_metrics_dict = load_json(DATA_DIR / "metrics_raw.json")
    host_mapping_dict = load_json(DATA_DIR / "host_mapping.json")

    metrics_data = RawMetricInput.model_validate(raw_metrics_dict)
    mapping_data = HostMapping.model_validate(host_mapping_dict)

    result = process_metrics_file(metrics_data, mapping_data)

    save_json(BASE_DIR / "output.json", result.model_dump(mode="json"))


if __name__ == "__main__":
    main()
