import requests

from railconnect import scraper


def test_text_cleanup():
    assert scraper.clean_text("New\u00a0  Delhi [1] [note 2]") == "New Delhi"


def test_network_failure_uses_snapshot(tmp_path, monkeypatch):
    def unavailable(url):
        raise requests.ConnectionError("offline")

    output = tmp_path / "stations.csv"
    monkeypatch.setattr(scraper, "fetch", unavailable)
    monkeypatch.setattr(scraper, "OUTPUT", output)
    assert ("NDLS", "New Delhi") in scraper.scrape()
    assert output.read_text(encoding="utf-8").startswith("code,name")
