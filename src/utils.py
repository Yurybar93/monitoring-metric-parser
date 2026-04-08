from pathlib import Path
import json
from typing import Any
import hashlib


def load_json(path: Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: dict[str, Any]):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def generate_unknown_aduno_id(hostname: str) -> str:
    host_hash = hashlib.sha256(hostname.encode("utf-8")).hexdigest()[:8]
    return f"ADN-HOST-UNKNOWN-{host_hash}"


def parse_numeric(value: str) -> int | float:
    if "." in value:
        return float(value)
    return int(value)


def is_numeric_string(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parse_numeric(value)
        return True
    except (ValueError, TypeError):
        return False


def bytes_to_human_readable(num_bytes: int | float) -> str:
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    value = float(num_bytes)

    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}"
        value /= 1024
