"""Tests for S12, S13, S14, S15, S16 (proxy management)."""

import os
import tempfile
from datetime import datetime

import pytest

from src.proxy import ProxyServer, read_custom_list, select_proxy


def test_s13_read_custom_list():
    """S13: Read proxies from a custom list file."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write("http://1.2.3.4:8080\n")
        f.write("5.6.7.8:3128\n")
        f.write("# comment line\n")
        f.write("http://9.10.11.12:80\n")
        f.name
    try:
        proxies = read_custom_list(f.name)
        assert len(proxies) == 3
        assert proxies[0].address == "http://1.2.3.4:8080"
        assert proxies[1].address == "http://5.6.7.8:3128"
        assert proxies[2].address == "http://9.10.11.12:80"
        for p in proxies:
            assert p.source == "user_provided"
            assert p.is_alive is None
    finally:
        os.unlink(f.name)


def test_s13_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        read_custom_list("/nonexistent/path.txt")


def test_s16_round_robin_selection():
    """S16: Round-robin proxy selection."""
    proxies = [
        ProxyServer(address="http://1.1.1.1:80", source="test", is_alive=True),
        ProxyServer(address="http://2.2.2.2:80", source="test", is_alive=True),
        ProxyServer(address="http://3.3.3.3:80", source="test", is_alive=True),
    ]
    selected = select_proxy(proxies, strategy="round_robin")
    assert selected is not None
    assert selected.last_used_at is not None


def test_s16_random_selection():
    """S16: Random proxy selection."""
    proxies = [
        ProxyServer(address="http://1.1.1.1:80", source="test", is_alive=True),
        ProxyServer(address="http://2.2.2.2:80", source="test", is_alive=True),
    ]
    selected = select_proxy(proxies, strategy="random")
    assert selected is not None


def test_s16_avoids_last_used():
    """S16: Selection avoids last-used proxy when possible."""
    proxies = [
        ProxyServer(address="http://1.1.1.1:80", source="test", is_alive=True),
        ProxyServer(address="http://2.2.2.2:80", source="test", is_alive=True),
    ]
    first = select_proxy(proxies, strategy="random", last_used="http://1.1.1.1:80")
    assert first is not None
    assert first.address == "http://2.2.2.2:80"


def test_s16_empty_pool_returns_none():
    result = select_proxy([], strategy="round_robin")
    assert result is None
