# SwarnaScope: Tableau Public build guide

Build the three dashboards in Tableau Public Desktop from the files in `data/clean/`. Every number in the README comes from the same files, so the finished dashboards should match it.

## 1. Connect the data

1. Open Tableau Public → **Connect → Text file** → choose `data/clean/sales_clean.csv`.
2. Add a second data source (**Data → New Data Source**) for `inventory.csv`. Keep inventory separate, because it is a 31 Dec 2025 snapshot rather than sales lines.
3. On the data source page, set field types:
   - `invoice_date`, `month` → Date
   - `latitude` → Geographic role Latitude, `longitude` → Longitude
   - `store_id`, `invoice_id`, `customer_id` → Dimension (string)

## 2. Calculated fields (copy and paste)

In `sales_clean`:

| Name | Formula |
|---|---|
| Net Sales | `SUM([Taxable Value])` |
| Gross Profit | `SUM([Gross Profit])` |
| Margin % | `SUM([Gross Profit]) / SUM([Taxable Value])` |
| Invoices | `COUNTD([Invoice Id])` |
| Avg Ticket | `SUM([Taxable Value]) / COUNTD([Invoice Id])` |
| Gold Sold (kg) | `SUM(IF [Metal Group] <> "Silver" THEN [Weight G] END) / 1000` |
| Avg 22K Piece (g) | `AVG(IF [Metal] = "Gold 22K" THEN [Weight G] END)` |
| Sales per Day | `SUM([Taxable Value]) / COUNTD([Invoice Date])` |
| Day Type | `IF NOT ISNULL([Festival]) THEN "Festival day" ELSEIF MONTH([Invoice Date]) IN (7, 8) THEN "Monsoon" ELSE "Regular" END` |
| First Purchase | `{ FIXED [Customer Id] : MIN([Invoice Date]) }` |
| Gold Rate 22K | `AVG(IF [Metal] = "Gold 22K" THEN [Rate Per G] END)` |
| KPI Summary | one text line joining Net Sales (Cr), Gross Profit (Cr), Margin %, Invoices and Avg Ticket with `STR(ROUND(...))` |

Parameter **Choose Measure** (string list: Net Sales, Gross Profit, Gold Sold (kg)) and field:

```
CASE [Choose Measure]
WHEN "Net Sales" THEN [Net Sales]
WHEN "Gross Profit" THEN [Gross Profit]
WHEN "Gold Sold (kg)" THEN [Gold Sold (kg)]
END
```

In `inventory`:

| Name | Formula |
|---|---|
| Ageing Bucket | `IF [Days In Stock] <= 90 THEN "1. 0-90 days" ELSEIF [Days In Stock] <= 180 THEN "2. 91-180 days" ELSEIF [Days In Stock] <= 365 THEN "3. 181-365 days" ELSE "4. Over 1 year" END` |
| Stock Value | `SUM([Value At Snapshot])` |
| Aged Stock % | `SUM(IF [Days In Stock] > 365 THEN [Value At Snapshot] END) / SUM([Value At Snapshot])` |

Format money fields as Currency (Custom), prefix ₹, display units Crore is not built in, so use **Number (Custom) → Millions** or divide by 1e7 in a field such as `[Net Sales] / 10000000` named Net Sales (Cr).

## 3. Worksheets

| Sheet | Columns | Rows | Marks |
|---|---|---|---|
| KPI tiles (5 sheets) | — | — | Text: Net Sales, Gross Profit, Margin %, Invoices, Avg Ticket |
| Monthly Sales | MONTH(Invoice Date) continuous | Selected Measure | Line, Color: YEAR(Invoice Date) |
| Store Map | Longitude | Latitude | Circle, Size: Net Sales, Label: Store Name |
| Category Mix | Net Sales | Category (sorted) | Bar, Color: Margin % (diverging) |
| Occasion Share | — | — | Pie or bar: Occasion by Net Sales |
| Gold Rate vs Invoices | MONTH(Invoice Date) | Invoices, Gold Rate 22K (dual axis, synchronise off) | Bar + Line |
| Piece Weight Trend | QUARTER(Invoice Date) | Avg 22K Piece (g) | Line with labels |
| Festival Days | Festival, YEAR | Sales per Day | Highlight table vs a reference line for all days |
| Payment Mode | Net Sales | Payment Mode | Bar |
| Stock Ageing | Stock Value | Category | Stacked bar, Color: Ageing Bucket |
| Store × Ageing | Ageing Bucket | Store Name | Highlight table: Stock Value |

## 4. Dashboards (1366 × 768)

1. **Sales Overview**: KPI row on top, Monthly Sales and Store Map in the middle, Category Mix and Occasion Share at the bottom. Filters: Year, Store Name, Metal Group, applied to all sheets using this data source. Use Store Map as a filter action.
2. **Gold Price & Demand**: Gold Rate vs Invoices across the top, Piece Weight Trend and Festival Days below, Payment Mode on the right.
3. **Inventory Health**: an Aged Stock % tile, Stock Ageing and Store × Ageing.

Colours: gold `#B8860B`, maroon `#7B1E3A`, ivory background `#FBF8F1`, grey text `#4A4A4A`.

## 5. Publish

**File → Save to Tableau Public As…** → sign in → name it `SwarnaScope Jewellery Analytics`. Copy the link into the README and the resume, and save screenshots of each dashboard into `images/`.
