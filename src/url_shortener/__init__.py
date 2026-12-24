"""Encurtador de URLs com codificacao base62, deduplicacao, TTL e analytics de clique."""

from .base62 import decode, encode
from .store import LinkExpiredError, LinkNotFoundError, ShortLink, UrlShortenerStore

__all__ = ["decode", "encode", "LinkExpiredError", "LinkNotFoundError", "ShortLink", "UrlShortenerStore"]
