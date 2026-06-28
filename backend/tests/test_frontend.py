from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient

EXPORT_DIR = Path(__file__).parent.parent.parent / "frontend" / "out"

pytestmark = pytest.mark.skipif(
    not (EXPORT_DIR / "index.html").exists(),
    reason="frontend export not built (run `npm run build` in frontend/)",
)


@pytest.fixture
def client():
    app = FastAPI()
    app.mount("/", StaticFiles(directory=EXPORT_DIR, html=True), name="static")
    return TestClient(app)


def test_root_serves_exported_app(client):
    # The board is gated behind auth and rendered client-side, so the static
    # HTML is the app shell (loading state) referencing the Next.js bundle.
    # The post-login board is covered by the Playwright e2e suite.
    response = client.get("/")
    assert response.status_code == 200
    assert "Loading..." in response.text
    assert "/_next/" in response.text


def test_static_assets_resolve(client):
    page = client.get("/").text
    asset_path = page.split('href="')[1].split('"')[0]
    assert asset_path.startswith("/_next/")
    assert client.get(asset_path).status_code == 200
