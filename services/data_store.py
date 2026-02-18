"""
AI Business Agent — Flat-File JSON Data Store
Simple, file-based storage. Each data type is a separate JSON file.
"""

import json
from pathlib import Path


def read_json(filepath):
    """Read a JSON file. Returns {} if not found."""
    path = Path(filepath)
    if path.exists():
        return json.loads(path.read_text())
    return {}


def write_json(filepath, data):
    """Write data to a JSON file, creating parent dirs if needed."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False))
