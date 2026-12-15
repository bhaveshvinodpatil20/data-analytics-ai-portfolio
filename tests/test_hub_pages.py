"""Smoke test: every Streamlit hub page runs without raising an exception."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

HUB = Path(__file__).resolve().parents[1] / "hub"
PAGES = ["Home.py", *sorted(str(p.relative_to(HUB)) for p in (HUB / "pages").glob("*.py"))]


@pytest.mark.parametrize("page", PAGES)
def test_page_runs(page, monkeypatch):
    monkeypatch.chdir(HUB)
    monkeypatch.syspath_prepend(str(HUB))
    app = AppTest.from_file(str(HUB / page), default_timeout=180).run()
    assert not app.exception, [error.message for error in app.exception]
