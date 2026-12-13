# Model and measures

Open Model view → Manage relationships. Delete automatically detected links among these six tables. Choose New relationship for **each** row. Select the left table and column first, the right second, cardinality One to many (1:*), cross-filter Single, active checked → Save. For World explicitly choose 1:* even though the current file contains one row per year.

|One|Many|
|---|---|
|DimCountry.country_key|FactPopulation.country_key|
|DimCountry.country_key|FactPopulationWide.country_key|
|DimYear.year|FactPopulation.year|
|DimYear.year|FactPopulationWide.year|
|DimIndicator.indicator_code|FactPopulation.indicator_code|
|DimYear.year|World.year|

```mermaid
erDiagram
    DimCountry ||--o{ FactPopulation : identifies
    DimYear ||--o{ FactPopulation : dates
    DimIndicator ||--o{ FactPopulation : describes
    DimCountry ||--o{ FactPopulationWide : identifies
    DimYear ||--o{ FactPopulationWide : dates
    DimYear ||--o{ World : benchmarks
```

These two stars share country and year filters. The long fact stores one value per economy, year and indicator. Use Indicator Value for a single series with an indicator slicer. The wide fact stores all 12 values on one economy-year row for comparisons across metrics. Never join the two facts or sum them together. The separate World branch keeps the benchmark independent of country selection.

1. In Data view select DimCountry[iso3] → Column tools → Data category → Country/Region. Set DimYear[year], both coordinates and keys to Don't summarize. Hide fact keys and fact years from report view. Use dimension fields for axes and slicers.
2. Modeling → New table → enter `Top N = SELECTCOLUMNS(GENERATESERIES(1, 30, 1), "N", [Value])`. Leave it disconnected. Set N to Don't summarize.
3. Select FactPopulationWide → Modeling → New measure. Paste one complete block from measures.dax at a time in file order, starting at the measure name and including its comment. Press Enter after each. Use comma DAX separators.
4. Under Measure tools use Percentage with two decimals for names ending in % and CAGR. Use whole numbers with thousands separators for population counts and ranks, decimal numbers for years, fertility and dependency ratio. Rate columns already contain percentage points. Only the measures convert them to fractions.
5. Validate 2025 with India selected. Total Population should be 1,463,865,525 and World Population 8,215,424,893. Select 1990 and confirm YoY is blank. Clear the country and confirm the World card stays fixed.

Snapshot measures take the latest visible year. Country means give every economy equal weight. The dependency ratio compares mean age shares across selections. Use a single economy for demographic interpretation. The median proxy assumes evenly distributed ages within 0–14 or 15–64 and returns blank in the open-ended senior band. Annual Growth % uses the published rate, while YoY uses successive totals.
