"""S22: Deduplicate TabularRecords."""

from __future__ import annotations

import json

from src.extractor import TabularRecord


def deduplicate_records(records: list[TabularRecord]) -> list[TabularRecord]:
    """S22: Mark duplicate records by comparing field values. First occurrence kept, rest marked as duplicate."""
    seen: set[str] = set()

    for record in records:
        # Create a deterministic key from sorted field values
        key = json.dumps(record.fields, sort_keys=True)
        if key in seen:
            record.is_duplicate = True
        else:
            seen.add(key)
            record.is_duplicate = False

    return records


def get_unique_records(records: list[TabularRecord]) -> list[TabularRecord]:
    """Return only non-duplicate records."""
    return [r for r in records if not r.is_duplicate]
