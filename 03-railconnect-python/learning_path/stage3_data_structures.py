"""Tuples hold station records, lists preserve stop order, and sets deduplicate cities."""


def main():
    records = [("NDLS", "New Delhi"), ("AGC", "Agra"), ("GWL", "Gwalior")]
    stations = {code: city for code, city in records}
    cities = {city for _, city in records}
    route = [stations[code] for code in ("NDLS", "AGC", "GWL")]
    print("Lookup:", stations["AGC"])
    print("Route:", " -> ".join(route))
    print("Unique cities:", len(cities))


if __name__ == "__main__":
    main()
