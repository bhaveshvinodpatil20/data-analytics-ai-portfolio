# Load WorldScope in Power Query

1. Open Power BI Desktop → Blank report → Home → Get data → Text/CSV. Browse to data/powerbi/DimCountry.csv. Select UTF-8, comma, and Do not detect data types. Click Transform Data.
2. In Power Query, rename the query DimCountry. If the first row contains field names, choose Home → Use First Row as Headers once. Select country_key → Data type → Whole number. Select lat and long → right-click → Change Type → Using Locale → Decimal Number → English (United States). Keep codes as text. This prevents decimal separators changing with Windows settings.
3. Choose Home → Manage Parameters → New Parameter. Name it DataFolder, type Text, suggested values Any value. Paste the absolute path ending in data\powerbi without a final slash or quotation marks into Current Value. Click OK.
4. Select DimCountry → Home → Advanced Editor. Replace **all** existing steps with its block below → Done. For each remaining block, Home → New Source → Blank Query → rename exactly as headed → Advanced Editor → replace all → Done. The blocks include promotion and typing, so no extra header step is needed. Wide queries type all remaining indicators as decimal numbers.
5. View → Column quality. Switch profiling at the bottom to Entire dataset. To investigate an error, duplicate the query, select the affected column → Home → Keep Rows → Keep Errors. Correct the source or locale first. On the duplicate, remove that diagnostic step → select all columns → Home → Remove Rows → Remove Errors. Compare counts before accepting any loss. Delete the duplicate. Nulls are valid and should remain. Production blocks intentionally expose conversion errors.

## DimCountry

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "\DimCountry.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = {{"country_key", Int64.Type}, {"iso3", type text}, {"name", type text}, {"region", type text}, {"income_level", type text}, {"capital", type text}, {"lat", type number}, {"long", type number}},
    Typed = Table.TransformColumnTypes(Headers, Types, "en-US")
in
    Typed
```

## DimYear

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "\DimYear.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = {{"year", Int64.Type}, {"decade", Int64.Type}, {"is_latest", type logical}},
    Typed = Table.TransformColumnTypes(Headers, Types, "en-US")
in
    Typed
```

## DimIndicator

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "\DimIndicator.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = {{"indicator_code", type text}, {"indicator_name", type text}, {"unit", type text}, {"category", type text}},
    Typed = Table.TransformColumnTypes(Headers, Types, "en-US")
in
    Typed
```

## FactPopulation

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "\FactPopulation.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = {{"country_key", Int64.Type}, {"year", Int64.Type}, {"indicator_code", type text}, {"value", type number}},
    Typed = Table.TransformColumnTypes(Headers, Types, "en-US")
in
    Typed
```

## FactPopulationWide

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "\FactPopulationWide.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = {{"country_key", Int64.Type}, {"year", Int64.Type}},
    Metrics = List.Difference(Table.ColumnNames(Headers), {"country_key", "year"}),
    AllTypes = Types & List.Transform(Metrics, each {_, type number}),
    Typed = Table.TransformColumnTypes(Headers, AllTypes, "en-US")
in
    Typed
```

## World

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "\World.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = {{"year", Int64.Type}},
    Metrics = List.Difference(Table.ColumnNames(Headers), {"year"}),
    AllTypes = Types & List.Transform(Metrics, each {_, type number}),
    Typed = Table.TransformColumnTypes(Headers, AllTypes, "en-US")
in
    Typed
```

## Practice before loading

- Right-click FactPopulationWide → Reference → rename ReshapeDemo. Ctrl-select country_key and year → Transform → Unpivot Columns → Unpivot Other Columns. Rename Attribute to indicator_code and Value to value. Unpivot omits null observations, so keep the supplied long file for coverage checks.
- Select indicator_code → Transform → Pivot Column → Values column = value → Advanced options → Don't aggregate → OK. A duplicate country-year-code would cause a conflict.
- Select FactPopulationWide → Home → Merge Queries as New → choose DimCountry below → click country_key in both previews → Left outer → OK. Expand DimCountry using the double arrows → select name and region only → clear the prefix box. Check for 7,812 rows and no missing names.
- Delete both demonstration queries. Keep the six file queries. Home → Close & Apply. Save as WorldScope.pbix. After moving folders use Home → Transform data → Edit parameters, then Refresh.
