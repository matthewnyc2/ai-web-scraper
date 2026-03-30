"""Tests for S08 (web form), S20 (web server), S27 (web output)."""

import pytest
from fastapi.testclient import TestClient

from src.web import app


@pytest.fixture
def client():
    return TestClient(app)


def test_s20_index_page(client):
    """S20: Web server serves HTML page at root."""
    resp = client.get("/")
    assert resp.status_code == 200
    assert "AI Web Scraper" in resp.text
    assert "queryInput" in resp.text


def test_s08_scrape_empty_query(client):
    """S08: Reject empty query."""
    resp = client.post("/scrape", json={"query": ""})
    assert resp.status_code == 400
    data = resp.json()
    assert "error" in data


def test_s08_scrape_missing_query(client):
    """S08: Reject missing query field."""
    resp = client.post("/scrape", json={})
    assert resp.status_code == 400
