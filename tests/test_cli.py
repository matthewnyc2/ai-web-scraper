"""Tests for S07 (CLI) and S26 (terminal output)."""

from io import StringIO
from unittest.mock import patch

from src.cli import print_result
from src.extractor import TabularRecord
from src.output import ScrapeResult


def test_s26_print_result():
    """S26: print_result formats and prints summary without error."""
    result = ScrapeResult(
        source_query_id="test-id",
        total_records=5,
        deduplicated_count=3,
        json_file_path="/tmp/test.json",
        csv_file_path="/tmp/test.csv",
        target_urls_scraped=2,
        target_urls_failed=1,
    )
    records = [
        TabularRecord(record_id="r1", source_url="a.com", fields={"name": "A", "price": "10"}),
        TabularRecord(record_id="r2", source_url="b.com", fields={"name": "B", "price": "20"}),
    ]
    # Should not raise
    print_result(result, records)


def test_s26_print_result_empty():
    """S26: print_result handles empty records list."""
    result = ScrapeResult(
        source_query_id="test-id",
        total_records=0,
        deduplicated_count=0,
        json_file_path="/tmp/test.json",
        csv_file_path="/tmp/test.csv",
        target_urls_scraped=0,
        target_urls_failed=0,
    )
    print_result(result, [])
