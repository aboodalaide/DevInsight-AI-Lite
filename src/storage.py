"""JSON input/output helpers."""
import json
from pathlib import Path
from validator import IssueValidator


def load_issues(file_path):
    """Read and validate a JSON array of issue records."""
    path = Path(file_path)
    try:
        with path.open("r", encoding="utf-8") as file:
            records = json.load(file)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Input file was not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc

    if not isinstance(records, list):
        raise ValueError("The JSON root value must be a list of issue records.")

    seen_ids = set()
    for index, record in enumerate(records, start=1):
        try:
            IssueValidator.validate(record)
            if record["id"] in seen_ids:
                raise ValueError(f"Duplicate issue ID: {record['id']}")
            seen_ids.add(record["id"])
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Invalid record #{index}: {exc}") from exc
    return records


def save_issues(file_path, issues):
    """Save Issue objects to a JSON file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [issue.to_dict() for issue in issues]
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
        file.write("\n")
