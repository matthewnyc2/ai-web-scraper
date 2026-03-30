"""S23: Write JSON. S24: Write CSV. S25: Assemble ScrapeResult."""

from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass
from pathlib import Path

from src.extractor import TabularRecord
from src.search import TargetURL

RESULTS_DIR = Path(__file__).parent.parent / "results"


@dataclass
class ScrapeResult:
    source_query_id: str
    total_records: int
    deduplicated_count: int
    json_file_path: str
    csv_file_path: str
    target_urls_scraped: int
    target_urls_failed: int


def write_json(records: list[TabularRecord], query_id: str) -> str:
    """S23: Write deduplicated records to a JSON file. Returns the file path."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / f"{query_id}.json"
    data = [{"record_id": r.record_id, "source_url": r.source_url, "fields": r.fields} for r in records]
    path.write_text(json.dumps(data, indent=2))
    return str(path)


def write_csv(records: list[TabularRecord], query_id: str) -> str:
    """S24: Write deduplicated records to a CSV file. Returns the file path."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / f"{query_id}.csv"

    if not records:
        path.write_text("")
        return str(path)

    # Collect all field keys across records for consistent columns
    all_keys: list[str] = []
    seen_keys: set[str] = set()
    for r in records:
        for k in r.fields:
            if k not in seen_keys:
                all_keys.append(k)
                seen_keys.add(k)

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["record_id", "source_url"] + all_keys)
        writer.writeheader()
        for r in records:
            row = {"record_id": r.record_id, "source_url": r.source_url}
            row.update({k: r.fields.get(k, "") for k in all_keys})
            writer.writerow(row)

    return str(path)


def assemble_result(
    query_id: str,
    all_records: list[TabularRecord],
    unique_records: list[TabularRecord],
    json_path: str,
    csv_path: str,
    target_urls: list[TargetURL],
) -> ScrapeResult:
    """S25: Assemble the final ScrapeResult entity."""
    scraped = sum(1 for t in target_urls if t.scrape_status == "success")
    failed = sum(1 for t in target_urls if t.scrape_status == "failed")

    return ScrapeResult(
        source_query_id=query_id,
        total_records=len(all_records),
        deduplicated_count=len(unique_records),
        json_file_path=json_path,
        csv_file_path=csv_path,
        target_urls_scraped=scraped,
        target_urls_failed=failed,
    )
