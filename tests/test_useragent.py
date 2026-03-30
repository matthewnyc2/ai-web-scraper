"""Tests for S17 (UA pool) and S18 (UA selection)."""

from src.useragent import BrowserIdentString, get_ua_pool, select_ua


def test_s17_pool_has_at_least_20_entries():
    pool = get_ua_pool()
    assert len(pool) >= 20


def test_s17_all_entries_have_valid_browser_name():
    pool = get_ua_pool()
    valid_names = {"Chrome", "Firefox", "Safari", "Edge"}
    for ua in pool:
        assert ua.browser_name in valid_names


def test_s17_all_entries_are_browser_ident_string():
    pool = get_ua_pool()
    for ua in pool:
        assert isinstance(ua, BrowserIdentString)
        assert len(ua.value) > 0
        assert ua.last_used_at is None


def test_s18_select_returns_browser_ident_string():
    ua = select_ua()
    assert isinstance(ua, BrowserIdentString)
    assert ua.last_used_at is not None


def test_s18_select_avoids_previous():
    first = select_ua()
    second = select_ua(last_used=first.value)
    assert second.value != first.value
