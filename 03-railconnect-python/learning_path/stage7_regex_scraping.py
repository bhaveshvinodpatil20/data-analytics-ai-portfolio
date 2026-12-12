"""Regex validates a PNR and removes footnotes before HTML rows become records."""
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from railconnect.scraper import SNAPSHOT, clean_text, parse_stations


if __name__ == "__main__":
    print("Valid PNR:", bool(re.fullmatch(r"[0-9]{10}", "1234567890")))
    print("Clean station name:", clean_text("New   Delhi [1]"))
    print("Stations from the saved Wikipedia table:", parse_stations(SNAPSHOT.read_bytes())[:5])
