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