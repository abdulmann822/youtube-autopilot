"""Validate the editorial queue without generating or uploading videos."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "data" / "content_queue.json"
REQUIRED = {"id", "topic", "format", "language", "status"}
ALLOWED_FORMATS = {"short", "long"}
ALLOWED_LANGUAGES = {"English", "Urdu", "English + Urdu"}
ALLOWED_STATUSES = {"draft", "approved", "processing", "ready", "published", "failed"}


def validate(data):
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Queue must be an object with version: 1")
    items = data.get("items")
    if not isinstance(items, list):
        raise ValueError("Queue 'items' must be a list")
    seen = set()
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"Item {index + 1} must be an object")
        missing = REQUIRED - item.keys()
        if missing:
            raise ValueError(f"Item {index + 1} missing: {', '.join(sorted(missing))}")
        if not all(isinstance(item[k], str) and item[k].strip() for k in REQUIRED):
            raise ValueError(f"Item {index + 1} required fields must be non-empty strings")
        if item["id"] in seen:
            raise ValueError(f"Duplicate content id: {item['id']}")
        seen.add(item["id"])
        if item["format"] not in ALLOWED_FORMATS:
            raise ValueError(f"Item {item['id']}: format must be short or long")
        if item["language"] not in ALLOWED_LANGUAGES:
            raise ValueError(f"Item {item['id']}: unsupported language")
        if item["status"] not in ALLOWED_STATUSES:
            raise ValueError(f"Item {item['id']}: unsupported status")
    return items


def main():
    data = json.loads(QUEUE.read_text(encoding="utf-8"))
    items = validate(data)
    counts = {"short": 0, "long": 0}
    for item in items:
        counts[item["format"]] += 1
    print("Phase 1 queue validation: PASS")
    print(f"Queue items: {len(items)} | Shorts: {counts['short']} | Long videos: {counts['long']}")
    print("Dry run only: no video was rendered and nothing was uploaded.")


if __name__ == "__main__":
    main()
