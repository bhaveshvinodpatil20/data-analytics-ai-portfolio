"""Refresh each World Bank series only after all its pages arrive."""
import json
from datetime import date
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

DATA = Path(__file__).resolve().parents[1] / "data"
RAW = DATA / "raw"
CODES = """SP.POP.TOTL SP.POP.GROW SP.DYN.LE00.IN SP.DYN.TFRT.IN
SP.URB.TOTL.IN.ZS SP.POP.0014.TO.ZS SP.POP.1564.TO.ZS SP.POP.65UP.TO.ZS
EN.POP.DNST NY.GDP.PCAP.CD SP.DYN.CBRT.IN SP.DYN.CDRT.IN""".split()


def read_snapshot(key):
    pages = json.loads((RAW / f"{key}.json").read_text(encoding="utf8"))
    return [row for meta, rows in pages for row in rows]


def download(session, key):
    endpoint = "country"
    params = {"format": "json"}
    if key != "countries":
        endpoint += f"/all/indicator/{key}"
        params["date"] = f"1990:{date.today().year}"
    params["per_page"] = 20000
    pages = []
    while True:
        if pages:
            params["page"] = len(pages) + 1
        response = session.get(f"https://api.worldbank.org/v2/{endpoint}",
                               params=params, timeout=(8, 10))
        response.raise_for_status()
        meta, rows = response.json()
        if int(meta["page"]) != len(pages) + 1 or not rows:
            raise ValueError("Incomplete page")
        pages.append([meta, rows])
        if len(pages) == int(meta["pages"]):
            break
    if sum(len(rows) for _, rows in pages) != int(meta["total"]):
        raise ValueError("Incomplete response")
    return pages


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    retry = Retry(total=2, backoff_factor=0.6, status_forcelist=[429, 500, 502, 503, 504])
    missing = []
    with requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=retry))
        for key in ["countries", *CODES]:
            path = RAW / f"{key}.json"
            try:
                pages = download(session, key)
            except (requests.RequestException, ValueError, TypeError, KeyError) as error:
                if path.exists():
                    print(key, "using snapshot", len(read_snapshot(key)), error)
                else:
                    missing.append(key)
                    print(key, error)
                continue
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(pages, separators=(",", ":")), encoding="utf8")
            temp.replace(path)
            print(key, pages[0][0]["total"])
    if missing:
        raise RuntimeError(f"No local snapshot for {missing}")


if __name__ == "__main__":
    main()
