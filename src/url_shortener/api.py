"""API REST (FastAPI) do encurtador de URLs."""
from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from .store import LinkExpiredError, LinkNotFoundError, UrlShortenerStore

app = FastAPI(title="URL Shortener Service", version="1.0.0")
_store = UrlShortenerStore(os.environ.get("SHORTENER_DB", ":memory:"))


class ShortenRequest(BaseModel):
    long_url: str
    ttl_seconds: float | None = None


@app.post("/shorten")
def shorten(payload: ShortenRequest) -> dict:
    link = _store.shorten(payload.long_url, payload.ttl_seconds)
    return {"code": link.code, "long_url": link.long_url}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/{code}/stats")
def stats(code: str) -> dict:
    return {"code": code, "clicks": _store.click_count(code)}


@app.get("/{code}")
def redirect(code: str) -> RedirectResponse:
    try:
        long_url = _store.resolve(code)
    except LinkNotFoundError:
        raise HTTPException(status_code=404, detail="link nao encontrado")
    except LinkExpiredError:
        raise HTTPException(status_code=410, detail="link expirado")
    return RedirectResponse(url=long_url, status_code=302)
