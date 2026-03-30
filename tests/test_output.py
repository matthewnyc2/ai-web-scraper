"""Tests for S23 (JSON), S24 (CSV), S25 (assemble result)."""

import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from src.extractor import TabularRecord
from src.output import ScrapeResult, assemble_result, write_csv, write_json
from src.search import TargetURL


@pytest.fixture
def sample_records():
    return [
        TabularRecord(record_id="r1", source_url="https://a.com", fields={"name": "Alpha", "value": "100"}),
        TabularRecord(record_id="r2", source_url="https://b.com", fields={"name": "Beta", "value": "200"}),
    ]


@pytest.fixture
def temp_results_dir(tmp_path):
    with patch("src.output.RESULTS_DIR", tmp_path):
        yield tmp_path


def test_s23_write_json(sample_records, temp_results_dir):
    """S23: Write records to JSON file."""
    path = write_json(sample_records, "test-query-id")
    assert os.path.exists(path)
    data = json.loads(Path(path).read_text())
    assert len(data) == 2
    assert data[0]["fields"]["name"] == "Alpha"


def test_s24_write_csv(sample_records, temp_results_dir):
    """S24: Write records to CSV file."""
    path = write_csv(sample_records, "test-query-id")
    assert os.path.exists(path)
    content = Path(path).read_text()
    assert "name" in content
    assert "Alpha" in content
    assert "Beta" in content


def test_s24_write_csv_empty(temp_results_dir):
    """S24: Handle empty record list."""
    path = write_csv([], "empty-query")
    assert os.path.exists(path)


def test_s25_assemble_result(sample_records):
    """S25: Assemble ScrapeResult from components."""
    targets = [
        TargetURL(url="https://a.com", source_search_query="q1", scrape_status="success"),
        TargetURL(url="https://b.com", source_search_query="q1", scrape_status="success"),
        TargetURL(url="https://c.com", source_search_query="q1", scrape_status="failed"),
    ]
    result = assemble_result(
        query_id="test-id",
        all_records=sample_records + [TabularRecord(record_id="r3", source_url="x", fields={"name": "Alpha", "value": "100"}, is_duplicate=True)],
        unique_records=sample_records,
        json_path="/tmp/test.json",
        csv_path="/tmp/test.csv",
        target_urls=targets,
    )
    assert isinstance(result, ScrapeResult)
    assert result.source_query_id == "test-id"
    assert result.total_records == 3
    assert result.deduplicated_count == 2
    assert result.target_urls_scraped == 2
    assert result.target_urls_failed == 1
