"""Extract station codes and names from a public Wikipedia table."""
import argparse
import csv
import re
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from .models import DATA_DIR

BASE_URL = "https://en.wikipedia.org"
PAGE_URL = BASE_URL + "/wiki/List_of_railway_stations_in_India"
USER_AGENT = ("RailConnectPortfolio/1.0 "
              "(https://github.com/bhaveshvinodpatil20/data-analytics-ai-portfolio)")
SNAPSHOT = DATA_DIR / "raw" / "wikipedia_stations.html"
OUTPUT = DATA_DIR / "scraped_stations.csv"


def clean_text(text):
    return re.sub(r"\s+", " ", re.sub(r"\[[^\[\]]+\]", "", text)).strip()


def parse_stations(html):
    soup = BeautifulSoup(html, "html.parser")
    stations = {}
    for table in soup.select("table.wikitable"):
        indexes = None
        for row in table.find_all("tr"):
            cells = [clean_text(cell.get_text(" ", strip=True))
                     for cell in row.find_all(["th", "td"], recursive=False)]
            headers = [cell.lower() for cell in cells]
            if "station name" in headers and "station code" in headers:
                indexes = headers.index("station name"), headers.index("station code")
                continue
            if indexes is None or len(cells) <= max(indexes):
                continue
            name, code = (cells[index] for index in indexes)
            if name and re.fullmatch(r"[A-Z0-9]{2,6}", code):
                stations.setdefault(code, name)
    if not stations:
        raise ValueError("No station rows matched the Wikipedia table.")
    return sorted(stations.items())


def fetch(url):
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=(5, 15),
                            allow_redirects=False)
    response.raise_for_status()
    if response.status_code != 200:
        raise requests.RequestException(f"Unexpected HTTP status {response.status_code}")
    return response


def scrape(*, offline=False):
    source = "saved snapshot"
    if not offline:
        try:
            robots = RobotFileParser()
            robots.parse(fetch(BASE_URL + "/robots.txt").text.splitlines())
            if not robots.can_fetch(USER_AGENT, PAGE_URL):
                raise PermissionError("Wikipedia robots.txt disallows this page.")
            html = fetch(PAGE_URL).content
            stations = parse_stations(html)
        except (requests.RequestException, ValueError, PermissionError) as error:
            print(f"Using saved snapshot ({error}).")
            offline = True
        else:
            SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
            SNAPSHOT.write_bytes(html)
            source = "Wikipedia"
    if offline:
        stations = parse_stations(SNAPSHOT.read_bytes())
    with OUTPUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("code", "name"))
        writer.writerows(stations)
    print(f"{len(stations)} stations from {source}.")
    return stations


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="use the saved HTML snapshot")
    scrape(offline=parser.parse_args().offline)
