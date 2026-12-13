"""Build a complete annual grid so the fill limit counts calendar years."""
import pandas as pd

from fetch_data import CODES, DATA, read_snapshot

OUT = DATA / "powerbi"
DETAILS = [
    ("people", "Population"), ("% annual", "Population"),
    ("years", "Health"), ("births per woman", "Health"),
    ("% population", "Settlement"), ("% population", "Age"),
    ("% population", "Age"), ("% population", "Age"),
    ("people per sq km of land", "Settlement"), ("current USD", "Economy"),
    ("per 1000 people", "Health"), ("per 1000 people", "Health"),
]


def main():
    OUT.mkdir(exist_ok=True)
    countries = []
    for row in read_snapshot("countries"):
        if row["region"]["id"] == "NA" or row["region"]["value"].strip() == "Aggregates":
            continue
        countries.append([row["id"], row["name"], row["region"]["value"].strip(),
                          row["incomeLevel"]["value"].strip(), row["capitalCity"],
                          row["latitude"], row["longitude"]])
    dim = pd.DataFrame(countries, columns=["iso3", "name", "region", "income_level",
                                           "capital", "lat", "long"]).sort_values("iso3")
    dim.insert(0, "country_key", range(1, len(dim) + 1))
    for col in ["lat", "long"]:
        dim[col] = pd.to_numeric(dim[col], errors="coerce")
    keys = dim.set_index("iso3").country_key.to_dict()
    assert "WLD" not in keys and len(keys) == len(dim)
    keys["WLD"] = 0
    indicators, series = [], {}
    for code, (unit, category) in zip(CODES, DETAILS, strict=True):
        rows = read_snapshot(code)
        indicators.append([code, rows[0]["indicator"]["value"], unit, category])
        frame = pd.DataFrame(rows)
        frame["country_key"] = frame.countryiso3code.map(keys)
        frame["year"] = frame.date.astype(int)
        frame = frame.dropna(subset=["country_key"]).copy()
        frame["country_key"] = frame.country_key.astype(int)
        series[code] = frame.set_index(["country_key", "year"]).value.astype(float)
    raw = pd.DataFrame(series).dropna(how="all")
    latest = raw.index.get_level_values("year").max()
    years = pd.DataFrame({"year": range(1990, latest + 1)})
    years["decade"] = years.year // 10 * 10
    years["is_latest"] = years.year.eq(latest)
    grid = pd.MultiIndex.from_product([range(len(keys)), years.year],
                                      names=["country_key", "year"])
    raw = raw.reindex(grid)
    wide = raw.groupby(level=0).ffill(limit=2)
    reports = []
    for scope, mask in [("World", grid.codes[0] == 0), ("Countries", grid.codes[0] != 0)]:
        before, after = raw[mask], wide[mask]
        reports.append(pd.DataFrame({
            "scope": scope, "indicator_code": CODES, "expected": len(before),
            "observed": before.count().values, "missing_before": before.isna().sum().values,
            "filled": (after.count() - before.count()).values,
            "missing_after": after.isna().sum().values,
            "last_observed_year": [before[c].dropna().index.get_level_values("year").max()
                                   for c in CODES],
        }))
    report = pd.concat(reports)
    report.to_csv(DATA / "data_quality_report.csv", index=False)
    facts = wide.drop(index=0, level=0).reset_index()
    tables = {
        "DimCountry": dim, "DimYear": years,
        "DimIndicator": pd.DataFrame(indicators, columns=[
            "indicator_code", "indicator_name", "unit", "category"]),
        "FactPopulationWide": facts,
        "FactPopulation": facts.melt(["country_key", "year"], var_name="indicator_code"),
        "World": wide.loc[0].reset_index(),
    }
    for name, table in tables.items():
        table.to_csv(OUT / f"{name}.csv", index=False)
        print(name, len(table))


if __name__ == "__main__":
    main()
