from fastapi.testclient import TestClient

from url_shortener.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_shorten_and_redirect():
    response = client.post("/shorten", json={"long_url": "https://exemplo.com/pagina"})
    code = response.json()["code"]
    redirect = client.get(f"/{code}", follow_redirects=False)
    assert redirect.status_code == 302
    assert redirect.headers["location"] == "https://exemplo.com/pagina"


def test_stats_after_redirects():
    response = client.post("/shorten", json={"long_url": "https://exemplo.com/outra"})
    code = response.json()["code"]
    client.get(f"/{code}", follow_redirects=False)
    client.get(f"/{code}", follow_redirects=False)
    stats = client.get(f"/{code}/stats").json()
    assert stats["clicks"] == 2


def test_redirect_missing_code_returns_404():
    response = client.get("/nao-existe-xyz", follow_redirects=False)
    assert response.status_code == 404
