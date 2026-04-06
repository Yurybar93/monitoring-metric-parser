from pathlib import Path

from src.utils import load_json, save_json

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

def process_metrics_file(metrics_data: dict, mapping_data: dict) -> dict:
    return {
        "processed_at": metrics_data.get("collection_timestamp"),
        "source": metrics_data.get("source"),
        "metrics": [],
        "errors": [],
        "alerts": [],
        "summary": {
            "total_raw": len(metrics_data.get("raw_metrics", [])),
            "processed_ok": 0,
            "errors": 0,
            "alerts_generated": 0,
            "hosts_seen": 0,
        },
    }


def main() -> None:
    metrics_data = load_json(DATA_DIR / "metrics_raw.json")
    mapping_data = load_json(DATA_DIR / "host_mapping.json")

    result = process_metrics_file(metrics_data, mapping_data)
    save_json(BASE_DIR / "output.json", result)


if __name__ == "__main__":
    main()