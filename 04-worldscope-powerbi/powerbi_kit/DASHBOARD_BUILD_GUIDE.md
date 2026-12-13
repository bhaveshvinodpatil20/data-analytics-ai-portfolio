# Build the five WorldScope pages

Complete [Power Query](POWER_QUERY_STEPS.md) and [the model](DATA_MODEL.md) first. These instructions use Desktop's Visualizations pane. With on-object interaction enabled, open Build a visual for the same field wells.

## Set up the canvas

1. Report view → View → Themes dropdown → Browse for themes → worldscope_theme.json → Open. Click the blank canvas → Format page → Canvas settings → 16:9. View → Gridlines and Snap to grid.
2. Double-click the first tab → Overview. Use + four times and rename the tabs Regional Analysis, Country Deep Dive, Demographics and AI Insights. Reserve the top strip for navigation and slicers.
3. On Overview choose Slicer → drag DimYear[year] to Field → Format visual → Slicer settings → Options → Dropdown → Selection → Single select On. Select 2025. Copy and paste onto Regional Analysis, Demographics and AI Insights. Keep pages independent when prompted.
4. Whenever a chart should show history, select the year slicer → Format ribbon → Edit interactions → click None (crossed circle) above that chart → Edit interactions again. Use DimYear[year] for every time axis. Add a small text box saying “Missing values carried forward up to two years. 2025 life expectancy and fertility use 2024 values.”
5. Use dimension fields from DimCountry for name, iso3, region and income_level. Bracketed names below are measures. To add a card click blank canvas → Card → drag the measure to Data. To change a title use Format visual → General → Title → Text or fx → Field value → choose a title measure.

## 1 · Overview

1. Place four cards side by side for [World Population], [Population YoY %], [World Life Expectancy] and [Population Share of World %]. Label YoY and share as selected economies. Set population Display units to Billions and decimal places to 3. Add a region dropdown and verify World Population stays fixed.
2. Insert Azure Maps → Location = iso3 → Tooltips = name, [Total Population], [Annual Growth %]. In Format visual turn Bubble layer off and Filled map layer on → Colors → fx → Gradient based on [Total Population], pale mint to navy. Set title fx to [Overview Title]. If disabled, check File → Options and settings → Options → Security and tenant availability. Where available use Filled map with Location = iso3 and Fill colors → fx instead. Confirm India resolves correctly.
3. Insert Line chart to the right → X-axis = year, Y-axis = [Total Population]. Disable year slicer interaction for this chart. Turn Markers on and set X-axis type Continuous.
4. Add Clustered bar chart → Y = name, X = [Total Population]. Drag [Top N Filter] to Filters on this visual → is 1 → Apply filter. More options → Sort descending by population. Add Top N[N] as a single-select dropdown and choose 10. Keep name in the bar axis for drill-through.

## 2 · Regional Analysis

1. Insert Stacked area chart → X = year, Y = [Total Population], Legend = region. Disable year interaction here. Add an income_level slicer and confirm the stacked totals change.
2. Insert Matrix → Rows = region then name → Values = [Total Population], [Population YoY %], [Urban %], [Avg Life Expectancy]. Use Expand all down one level to inspect economies.
3. In Values open the menu beside population → Conditional formatting → Data bars → choose teal → OK. Beside YoY choose Background color → Rules → Number. Set minimum to below 0 in pale coral and 0 through maximum in mint. Use 0.01 for a 1% threshold. Label means as unweighted.

## 3 · Country Deep Dive

1. Click the canvas → Filters/Build pane → Drill-through → drag name to Add drill-through fields here. Turn Keep all filters off so the origin year cannot truncate trends. Retain the automatic Back button or Insert → Buttons → Back.
2. Add single-select year and name dropdowns. Leave the name slicer cleared before saving to avoid conflicting with incoming countries. Add [Country Title] as a card, then cards for [Total Population], [Population 10 Years Ago], [CAGR 1990-latest], [Gap vs World] in years and [Growth Category].
3. Insert Line chart → X = year, Y = [Avg Life Expectancy] and [World Life Expectancy]. Disable year interaction. Insert Table → DimIndicator[indicator_name], DimIndicator[unit], [Indicator Value]. Leave the year slicer active for the table.
4. Go to Overview → right-click India's bar → Drill through → Country Deep Dive. Confirm India and its full history. Ctrl-click Back in Desktop. Keep the page visible for direct navigation.

## 4 · Demographics

1. Add a name slicer with multi-select enabled. Select India and Japan. Insert 100% stacked bar chart → Y-axis = name, X-axis = [Children %], [Working Age %], [Seniors %] in order. Enable data labels. Add [Dependency Ratio] and [Median-age proxy] to Tooltips. Label the proxy as a rough interpolation.
2. Insert Scatter chart → X = [GDP per Person], Y = [Avg Life Expectancy], Size = [Total Population], Values (Details in older builds) = name, Legend = region, Play axis = year. Add [Fertility Rate] to Tooltips. Set X-axis logarithmic for positive GDP values. Title the axes “Current USD per person” and “Years”.
3. Disable year and name slicer interactions on the scatter so all years and economies play. Press Play and check that bubbles move. Pause for export.

## 5 · AI Insights

Each numbered visual below is an **AI feature**. Use Import mode. Leave the country population broad enough for analysis. Treat associations as exploratory.

1. **AI feature · Key influencers.** Insert Key influencers → Analyze = FactPopulationWide[SP.DYN.LE00.IN] (Don't summarize) → Explain by = income_level, region, FactPopulationWide[SP.URB.TOTL.IN.ZS] and FactPopulationWide[SP.DYN.TFRT.IN]. In Format → Analysis choose Continuous where available. Select Increase and inspect the strongest split. For a summarized outcome add name under Expand by. Use 2024 for observed life expectancy.
2. **AI feature · Decomposition tree.** Insert Decomposition tree → Analyze = [Total Population] → Explain by = region, income_level, name. Click + on the root → High value for an automatic split → + again → name. Check the root against the same year's total.
3. **AI feature · Smart narrative.** Click blank canvas → Insert → Smart narrative. Review each statement against the visuals. Edit the text → + Value → insert [Total Population] with its year. If automatic summaries are unavailable use a text box with dynamic values.
4. **AI feature · Q&A.** Insert → Q&A or double-click the canvas where supported. Ask “total population by region as bar chart”. Check the recognized terms → Convert to standard visual for export. [Microsoft lists Q&A for retirement in December 2026](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-types-for-reports-and-q-and-a). If missing, use a clustered bar with region on Y and [Total Population] on X and label it “Population by region”.
5. **AI feature · Anomaly detection.** Insert Line chart → continuous year X-axis, [Population YoY %] as the only Y series. Remove legend, secondary values and forecasts. Disable year interaction. Open Analytics → Find anomalies → Add → adjust sensitivity. Click a flagged point to inspect possible explanations. An empty result is valid. If integer years are unsupported, add a DimYear calculated column `YearStart = DATE(DimYear[year], 1, 1)`, select Date type and use the continuous date field instead of its hierarchy.

Arrange the first two visuals across the top, line chart and question result below, and narrative in a side column. Use Focus mode for detailed inspection.

## Tooltips, navigation and reset

1. Add a sixth page Country tooltip → Format page → Canvas settings → Type = Tooltip → Page information → Allow use as tooltip On. Add name as tooltip field and cards for [Country Title], [Total Population], [Urban %] and [Gap vs World]. Right-click the tab → Hide page.
2. Select the Overview bar → Format visual → General → Tooltips → On → Type = Report page → Page = Country tooltip. Hover India and Japan to verify different values.
3. Insert → Buttons → Navigator → Page navigator. Under Pages exclude hidden and tooltip pages. Style Selected with teal fill and white text. Copy the strip to all five report pages. Ctrl-click each destination in Desktop.
4. View → Bookmarks and Selection. Set Overview defaults (2025, all regions, top 10) → Bookmarks → Add → rename Reset Overview → enable Data and Current page → Update. Insert → Buttons → Blank → Text = Reset → Action On → Type Bookmark → Reset Overview. Change a filter and Ctrl-click Reset to test. Repeat with separate bookmarks on the other pages.
5. Save and follow [the export checklist](PUBLISH_AND_EXPORT.md).
