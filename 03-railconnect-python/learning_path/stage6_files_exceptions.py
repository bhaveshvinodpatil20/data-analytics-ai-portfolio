"""Read and write CSV and JSON with context managers and explicit error handling."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory


class EmptyRouteError(ValueError):
    pass


def export_route(folder, stops):
    csv_path, json_path = folder / "route.csv", folder / "route.json"
    try:
        if not stops:
            raise EmptyRouteError("Add at least one stop.")
        with csv_path.open("w", newline="", encoding="utf-8") as file:
            csv.writer(file).writerows((stop,) for stop in stops)
        with csv_path.open(newline="", encoding="utf-8") as file:
            rows = [row[0] for row in csv.reader(file)]
        json_path.write_text(json.dumps(rows), encoding="utf-8")
        saved_route = json.loads(json_path.read_text(encoding="utf-8"))
    except (OSError, EmptyRouteError) as error:
        print(error)
    else:
        print(saved_route)
    finally:
        print("Export attempt finished.")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        export_route(Path(folder), ["NDLS", "AGC"])
        export_route(Path(folder), [])
