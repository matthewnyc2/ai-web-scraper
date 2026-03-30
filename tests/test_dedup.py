"""Tests for S22 (deduplication)."""

from src.dedup import deduplicate_records, get_unique_records
from src.extractor import TabularRecord


def test_s22_no_duplicates():
    """S22: No duplicates when all records are unique."""
    records = [
        TabularRecord(record_id="1", source_url="a.com", fields={"name": "A"}),
        TabularRecord(record_id="2", source_url="b.com", fields={"name": "B"}),
    ]
    result = deduplicate_records(records)
    assert all(not r.is_duplicate for r in result)


def test_s22_marks_duplicates():
    """S22: Marks duplicate records, keeping first occurrence."""
    records = [
        TabularRecord(record_id="1", source_url="a.com", fields={"name": "A", "price": "10"}),
        TabularRecord(record_id="2", source_url="b.com", fields={"name": "A", "price": "10"}),
        TabularRecord(record_id="3", source_url="c.com", fields={"name": "B", "price": "20"}),
    ]
    result = deduplicate_records(records)
    assert result[0].is_duplicate is False
    assert result[1].is_duplicate is True
    assert result[2].is_duplicate is False


def test_s22_get_unique_records():
    """S22: get_unique_records returns only non-duplicates."""
    records = [
        TabularRecord(record_id="1", source_url="a.com", fields={"name": "A"}),
        TabularRecord(record_id="2", source_url="b.com", fields={"name": "A"}),
        TabularRecord(record_id="3", source_url="c.com", fields={"name": "B"}),
    ]
    deduplicate_records(records)
    unique = get_unique_records(records)
    assert len(unique) == 2
    assert unique[0].record_id == "1"
    assert unique[1].record_id == "3"


def test_s22_empty_list():
    result = deduplicate_records([])
    assert result == []
