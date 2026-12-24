from datetime import datetime, timedelta

import pytest

from url_shortener.store import LinkExpiredError, LinkNotFoundError, UrlShortenerStore


def test_shorten_and_resolve():
    store = UrlShortenerStore(":memory:")
    link = store.shorten("https://exemplo.com/pagina-muito-longa")
    assert store.resolve(link.code) == "https://exemplo.com/pagina-muito-longa"


def test_shortening_same_url_twice_returns_same_code():
    store = UrlShortenerStore(":memory:")
    link1 = store.shorten("https://exemplo.com/x")
    link2 = store.shorten("https://exemplo.com/x")
    assert link1.code == link2.code


def test_resolve_missing_code_raises():
    store = UrlShortenerStore(":memory:")
    with pytest.raises(LinkNotFoundError):
        store.resolve("nao-existe")


def test_resolve_records_click():
    store = UrlShortenerStore(":memory:")
    link = store.shorten("https://exemplo.com/x")
    store.resolve(link.code)
    store.resolve(link.code)
    assert store.click_count(link.code) == 2


def test_resolve_without_recording_click_does_not_increment():
    store = UrlShortenerStore(":memory:")
    link = store.shorten("https://exemplo.com/x")
    store.resolve(link.code, record_click=False)
    assert store.click_count(link.code) == 0


def test_link_expires_after_ttl():
    times = iter([
        datetime(2024, 1, 1, 0, 0, 0),   # shorten
        datetime(2024, 1, 1, 0, 0, 30),  # resolve apos expirar
    ])
    store = UrlShortenerStore(":memory:", clock=lambda: next(times))
    link = store.shorten("https://exemplo.com/x", ttl_seconds=10)
    with pytest.raises(LinkExpiredError):
        store.resolve(link.code)


def test_link_without_ttl_never_expires():
    store = UrlShortenerStore(":memory:")
    link = store.shorten("https://exemplo.com/x")
    assert link.expires_at is None
