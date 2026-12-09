from openpyxl import Workbook
from openpyxl.chart import BarChart, DoughnutChart, LineChart, Reference
from openpyxl.chart.axis import ChartLines
from openpyxl.chart.data_source import AxDataSource, StrData, StrRef, StrVal
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule, DataBarRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.workbook.properties import CalcProperties
import pandas as pd

from project import CATALOG, CUSTOMER_TYPES, DATA, REGIONS, ROOT


NAVY = "183247"
TEAL = "146C63"
PALE = "EDF5F4"
RED = "9C1626"
MONEY = '"₹"#,##0.00;[Red]("₹"#,##0.00);"₹"0.00'
PRICE = '"₹"#,##0;[Red]("₹"#,##0);"₹"0'
PERCENT = "0.0%;[Red](0.0%);0.0%"
LOSS_FILL = PatternFill("solid", fgColor="FCE2E5")


def heading(sheet, row, col, label, size=10, color=NAVY):
    cell = sheet.cell(row, col, label)
    cell.fill = PatternFill("solid", fgColor=color)
    cell.font = Font(name="Calibri", size=size, color="FFFFFF", bold=True)
    cell.alignment = Alignment(vertical="center")


def banner(sheet, row, first, last, label):
    sheet.merge_cells(start_row=row, start_column=first, end_row=row, end_column=last)
    heading(sheet, row, first, label, size=14)
    sheet.row_dimensions[row].height = 25


def headers(sheet, row, first, labels):
    for column, label in enumerate(labels, first):
        heading(sheet, row, column, label)
    sheet.row_dimensions[row].height = 20


def format_column(sheet, column, first, last, number_format):
    for row in range(first, last + 1):
        sheet.cell(row, column).number_format = number_format


def loss_rule(sheet, cell_range):
    sheet.conditional_formatting.add(
        cell_range, CellIsRule(operator="lessThan", formula=["0"], fill=LOSS_FILL, font=Font(color=RED))
    )


def write_guide(sheet):
    sheet.column_dimensions["A"].width = 27
    sheet.column_dimensions["B"].width = 104
    banner(sheet, 1, 1, 2, "DMart Retail Sales Analytics Dashboard")
    guide = [
        ("Purpose", "Review sales, gross profit, and discount patterns across a synthetic Indian supermarket network."),
        ("Reporting period", "January 2024 through December 2025. Amounts are in Indian rupees."),
        ("Raw_Data", "Original CSV values, including blanks, duplicated rows, and inconsistent dates and prices."),
        ("Clean_Data", "One row per order and product. The DMartSales table is the source for manual PivotTables."),
        ("Lookups", "Product and region-manager reference tables with three exact-match formula examples."),
        ("Analysis", "Formula summaries for region, category, month, products, and customer type."),
        ("Dashboard", "The top cards and four charts cover the full period. The dropdowns control the selected view."),
        ("Revenue / Cost", "Revenue applies the discount to quantity × unit price. Cost is quantity × unit cost."),
        ("Profit / Margin", "Profit is revenue less cost. Margin divides profit by revenue. Overall margin uses totals."),
        ("Month / Quarter", "Month is the first day of the month. Quarter uses the calendar year."),
        ("Weekday", "TEXT formats each order date as the full weekday name."),
        ("Profit_Flag", "Loss below zero, Break-even at zero, and Thin profit for positive margin below 10%."),
        ("Price_Band", "Budget below ₹100, Mid-range from ₹100 to below ₹250, and Premium from ₹250."),
        ("Orders / AOV", "Count unique order IDs. AOV is revenue divided by unique orders."),
        ("Order_First", "Flags the first occurrence of each order ID for a distinct order count."),
        ("XLOOKUP", "Requires Excel 2021 or Microsoft 365. VLOOKUP and INDEX/MATCH examples are alongside it."),
    ]
    headers(sheet, 3, 1, ["Guide", "Definition"])
    for row, (label, value) in enumerate(guide, 4):
        sheet.cell(row, 1, label).font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        body = sheet.cell(row, 2, value)
        body.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.row_dimensions[row].height = 24
    sheet.freeze_panes = "A4"


def write_data(sheet, frame, clean=False):
    formula_headers = [
        "Revenue", "Cost", "Profit", "Margin%", "Month", "Quarter", "Weekday",
        "Profit_Flag", "Price_Band", "Order_First",
    ]
    headers(sheet, 1, 1, list(frame.columns) + (formula_headers if clean else []))
    for row in frame.itertuples(index=False, name=None):
        sheet.append([value if value != "" else None for value in row])
    for column, width in enumerate([15, 16, 13, 18, 13, 14, 17, 18, 25, 11, 16, 15, 15, 17], 1):
        sheet.column_dimensions[get_column_letter(column)].width = width
    sheet.freeze_panes = "C2"
    if not clean:
        sheet.auto_filter.ref = sheet.dimensions
        return

    last = sheet.max_row
    for row in range(2, last + 1):
        formulas = (
            f"=J{row}*K{row}*(1-L{row})",
            f"=J{row}*M{row}",
            f"=O{row}-P{row}",
            f'=IFERROR(Q{row}/O{row},"n.a.")',
            f"=DATE(YEAR(B{row}),MONTH(B{row}),1)",
            f'=YEAR(B{row})&" Q"&ROUNDUP(MONTH(B{row})/3,0)',
            f'=TEXT(B{row},"dddd")',
            f'=IF(OR(Q{row}<0,R{row}<0),"Loss",IF(Q{row}=0,"Break-even",IF(AND(Q{row}>0,R{row}<10%),"Thin profit","Profit")))',
            f'=IF(K{row}<100,"Budget",IF(K{row}<250,"Mid-range","Premium"))',
            f"=--(MATCH(A{row},$A$2:$A${last},0)=ROW()-ROW($A$1))",
        )
        for col, formula in enumerate(formulas, 15):
            sheet.cell(row, col, formula)
    for column, number_format in {
        2: "dd-mmm-yyyy", 11: MONEY, 12: PERCENT, 13: MONEY, 15: MONEY,
        16: MONEY, 17: MONEY, 18: PERCENT, 19: "mmm yyyy",
    }.items():
        format_column(sheet, column, 2, last, number_format)
    for column in "OPQRSTUVWX":
        sheet.column_dimensions[column].width = 17
    table = Table(displayName="DMartSales", ref=f"A1:X{last}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    sheet.add_table(table)
    loss_rule(sheet, f"Q2:Q{last}")


def write_lookups(sheet):
    banner(sheet, 1, 1, 9, "Product and region reference")
    headers(sheet, 3, 1, ["Product", "Category", "List price"])
    headers(sheet, 3, 5, ["Region", "Region manager"])
    headers(sheet, 3, 8, ["Lookup example", "Result"])
    items = [(name, category, price) for category, products in CATALOG.items() for name, price in products]
    for row, item in enumerate(items, 4):
        for column, value in enumerate(item, 1):
            sheet.cell(row, column, value)
        sheet.cell(row, 3).number_format = MONEY
    managers = ["Asha Sharma", "Meera Rao", "Ananya Sen", "Neha Desai", "Rohan Verma"]
    for row, (region, manager) in enumerate(zip(REGIONS, managers), 4):
        sheet.cell(row, 5, region)
        sheet.cell(row, 6, manager)
    last = len(items) + 3
    examples = [
        ("Product input", items[0][0]),
        ("Region input", "West"),
        ("VLOOKUP category", f'=IFERROR(VLOOKUP(I4,$A$4:$C${last},2,FALSE),"Unknown product")'),
        ("INDEX/MATCH price", f'=IFERROR(INDEX($C$4:$C${last},MATCH(I4,$A$4:$A${last},0)),"Unknown product")'),
        ("XLOOKUP manager", '=_xlfn.XLOOKUP(I5,$E$4:$E$8,$F$4:$F$8,"Unknown region",0)'),
        ("XLOOKUP version", "Excel 2021 or Microsoft 365"),
    ]
    for row, (label, value) in enumerate(examples, 4):
        sheet.cell(row, 8, label)
        sheet.cell(row, 9, value)
    sheet["I7"].number_format = MONEY
    for address in ("I4", "I5"):
        sheet[address].fill = PatternFill("solid", fgColor=PALE)
    for col, width in {"A": 25, "B": 19, "C": 16, "E": 14, "F": 22, "H": 23, "I": 33}.items():
        sheet.column_dimensions[col].width = width
    sheet.freeze_panes = "A4"


def write_analysis(sheet, months):
    banner(sheet, 1, 1, 21, "Sales summaries")
    for first, label, labels, values, field in [
        (1, "Region", ["Region", "Revenue", "Profit", "Lines", "Avg line sale"], REGIONS, "region"),
        (7, "Category", ["Category", "Revenue", "Profit", "Lines", "Avg line sale"], CATALOG, "category"),
        (13, "Month", ["Month", "Revenue", "Profit", "Lines"], months, "Month"),
        (18, "Customer type", ["Customer type", "Revenue", "Orders", "Revenue mix"], CUSTOMER_TYPES, "customer_type"),
    ]:
        headers(sheet, 3, first, labels)
        key = get_column_letter(first)
        revenue = get_column_letter(first + 1)
        for row, value in enumerate(values, 4):
            cell = sheet.cell(row, first, value)
            if label == "Month":
                cell.number_format = "mmm yyyy"
            criteria = f"DMartSales[{field}],{key}{row}"
            sheet.cell(row, first + 1, f"=SUMIFS(DMartSales[Revenue],{criteria})").number_format = MONEY
            if label == "Customer type":
                sheet.cell(row, first + 2, f"=COUNTIFS({criteria},DMartSales[Order_First],1)")
                sheet.cell(row, first + 3, f'=IFERROR({revenue}{row}/SUM(DMartSales[Revenue]),"n.a.")').number_format = PERCENT
                continue
            sheet.cell(row, first + 2, f"=SUMIFS(DMartSales[Profit],{criteria})").number_format = MONEY
            sheet.cell(row, first + 3, f"=COUNTIFS({criteria})")
            if label in {"Region", "Category"}:
                sheet.cell(row, first + 4, f'=IF({get_column_letter(first + 3)}{row}=0,"",AVERAGEIFS(DMartSales[Revenue],{criteria}))').number_format = MONEY

    headers(sheet, 15, 1, ["Product", "Revenue", "Sort score"])
    headers(sheet, 15, 7, ["Top product", "Revenue", "Sort score"])
    products = sorted(name for items in CATALOG.values() for name, _ in items)
    last = 15 + len(products)
    for row, product in enumerate(products, 16):
        sheet.cell(row, 1, product)
        sheet.cell(row, 2, f"=SUMIFS(DMartSales[Revenue],DMartSales[product_name],A{row})").number_format = MONEY
        # Earlier names win ties, so LARGE and MATCH always identify a unique product.
        sheet.cell(row, 3, f'=COUNTIF($B$16:$B${last},"<"&B{row})+COUNTIF(B{row}:$B${last},B{row})')
    for row in range(16, 26):
        sheet.cell(row, 9, f"=LARGE($C$16:$C${last},ROWS($I$16:I{row}))")
        sheet.cell(row, 7, f"=INDEX($A$16:$A${last},MATCH(I{row},$C$16:$C${last},0))")
        sheet.cell(row, 8, f"=INDEX($B$16:$B${last},MATCH(I{row},$C$16:$C${last},0))").number_format = MONEY

    for column in range(1, 22):
        sheet.column_dimensions[get_column_letter(column)].width = 17
    for key in ("A", "G", "R"):
        sheet.column_dimensions[key].width = 25
    for key in ("F", "L", "Q"):
        sheet.column_dimensions[key].width = 3
    sheet.conditional_formatting.add("H16:H25", DataBarRule(start_type="min", end_type="max", color=TEAL))
    for area in ("C4:C8", "I4:I11", f"O4:O{len(months)+3}"):
        loss_rule(sheet, area)
    sheet.freeze_panes = "B4"


def add_chart(dashboard, analysis, chart, title, anchor, key, value, first, last, labels=None):
    chart.title = title
    chart.width = 21
    chart.height = 9.1
    chart.add_data(Reference(analysis, min_col=value, min_row=first, max_row=last))
    categories = Reference(analysis, min_col=key, min_row=first, max_row=last)
    # Excel needs initial labels when the category range contains formulas.
    cache = None
    if labels is not None:
        cache = StrData(ptCount=len(labels), pt=[StrVal(idx=i, v=label) for i, label in enumerate(labels)])
    chart.series[0].cat = AxDataSource(strRef=StrRef(f=str(categories), strCache=cache))
    if isinstance(chart, DoughnutChart):
        chart.holeSize = 54
        chart.legend.position = "r"
        chart.dataLabels = DataLabelList(
            showPercent=True, showLegendKey=False, showVal=False, showCatName=False, showSerName=False,
        )
        chart.series[0].graphicalProperties.line.noFill = True
    else:
        chart.legend = None
        chart.x_axis.delete = False
        chart.y_axis.delete = False
        chart.x_axis.tickLblPos = "low"
        chart.y_axis.tickLblPos = "low"
        grid = GraphicalProperties()
        grid.line.solidFill = "DCE6EB"
        chart.y_axis.majorGridlines = ChartLines(spPr=grid)
        if isinstance(chart, LineChart):
            chart.series[0].graphicalProperties.line.solidFill = TEAL
            chart.series[0].smooth = False
            chart.x_axis.tickLblSkip = 3
        else:
            chart.series[0].graphicalProperties.solidFill = TEAL
            chart.series[0].graphicalProperties.line.noFill = True
            chart.y_axis.scaling.min = 0
        chart.y_axis.numFmt = '"₹"0,"k"'
    dashboard.add_chart(chart, anchor)


def write_dashboard(sheet, analysis, months):
    banner(sheet, 1, 1, 16, "DMart Retail Sales Analytics Dashboard")
    sheet["A2"] = "January 2024 to December 2025 | Synthetic order lines"
    sheet["A3"] = "The KPIs and charts cover all sales. Use the dropdowns to compare a region and category."
    cards = [
        ("Total Revenue", "=SUM(DMartSales[Revenue])", PRICE),
        ("Profit", "=SUM(DMartSales[Profit])", PRICE),
        ("Margin", '=IFERROR(D5/A5,"n.a.")', PERCENT),
        ("Orders", "=SUM(DMartSales[Order_First])", "#,##0"),
        ("AOV", '=IFERROR(A5/J5,"n.a.")', MONEY),
    ]
    for column, (label, formula, number_format) in zip((1, 4, 7, 10, 13), cards):
        sheet.merge_cells(start_row=4, start_column=column, end_row=4, end_column=column+2)
        sheet.merge_cells(start_row=5, start_column=column, end_row=5, end_column=column+2)
        heading(sheet, 4, column, label, color=TEAL)
        cell = sheet.cell(5, column, formula)
        cell.fill = PatternFill("solid", fgColor=PALE)
        cell.font = Font(name="Calibri", size=18, bold=True, color=NAVY)
        cell.number_format = number_format
    sheet.row_dimensions[5].height = 30
    banner(sheet, 7, 1, 16, "Selected view")
    sheet["A8"] = "Region"
    sheet["E8"] = "Category"
    for address, merge, choices in [("B8", "B8:D8", REGIONS), ("F8", "F8:H8", CATALOG)]:
        sheet.merge_cells(merge)
        sheet[address] = "All"
        sheet[address].fill = PatternFill("solid", fgColor="D2ECE7")
        validation = DataValidation(
            type="list", formula1='"' + ",".join(["All", *choices]) + '"',
            showErrorMessage=True, errorTitle="Choose a listed value", error="Use the dropdown list.",
        )
        sheet.add_data_validation(validation)
        validation.add(sheet[address])
    for first, title in [(1, "Revenue"), (4, "Profit"), (7, "Margin"), (10, "Order lines")]:
        sheet.merge_cells(start_row=9, start_column=first, end_row=9, end_column=first+2)
        sheet.merge_cells(start_row=10, start_column=first, end_row=10, end_column=first+2)
        heading(sheet, 9, first, title, color=TEAL)
    criteria = 'DMartSales[region],IF($B$8="All","*",$B$8),DMartSales[category],IF($F$8="All","*",$F$8)'
    sheet["A10"] = f"=SUMIFS(DMartSales[Revenue],{criteria})"
    sheet["D10"] = f"=SUMIFS(DMartSales[Profit],{criteria})"
    sheet["G10"] = '=IFERROR(D10/A10,"n.a.")'
    sheet["J10"] = f"=COUNTIFS({criteria})"
    sheet["A10"].number_format = sheet["D10"].number_format = MONEY
    sheet["G10"].number_format = PERCENT
    sheet["J10"].number_format = "#,##0"
    for address in ("D5", "D10"):
        loss_rule(sheet, address)
    sheet.conditional_formatting.add("A10", DataBarRule(start_type="num", start_value=0, end_type="formula", end_value="$A$5", color="9FDCD0"))
    sheet.conditional_formatting.add("G10", ColorScaleRule(start_type="num", start_value=-0.10,
        start_color="F5B5BB", mid_type="num", mid_value=0, mid_color="FFFFFF",
        end_type="num", end_value=0.3, end_color="80C6AF"))

    headers(analysis, 3, 23, ["Chart month"])
    for row in range(4, 4 + len(months)):
        analysis.cell(row, 23, f'=TEXT(M{row},"mmm yy")')
    analysis.column_dimensions["W"].width = 15
    add_chart(sheet, analysis, LineChart(), "Monthly revenue", "A13", 23, 14, 4, len(months)+3,
              labels=[month.strftime("%b %y") for month in months])
    add_chart(sheet, analysis, BarChart(barDir="bar"), "Revenue by region", "I13", 1, 2, 4, 8)
    add_chart(sheet, analysis, DoughnutChart(), "Revenue share by category", "A33", 7, 8, 4, 11)
    headers(analysis, 15, 10, ["Chart rank"])
    for rank in range(1, 11):
        analysis.cell(15 + rank, 10, f"#{rank}")
    add_chart(sheet, analysis, BarChart(barDir="col"), "Top 10 products by revenue", "I33", 10, 8, 16, 25)
    banner(sheet, 53, 9, 16, "Product ranking")
    for rank in range(1, 11):
        row = 54 + (rank - 1) % 5
        column = 9 if rank <= 5 else 13
        sheet.cell(row, column, f"=Analysis!J{15 + rank}")
        sheet.merge_cells(start_row=row, start_column=column+1, end_row=row, end_column=column+3)
        sheet.cell(row, column+1, f"=Analysis!G{15 + rank}")
    for column in range(1, 17):
        sheet.column_dimensions[get_column_letter(column)].width = 14
    sheet.freeze_panes = "A7"


def main():
    raw = pd.read_csv(DATA / "dmart_sales_raw.csv", dtype=str, keep_default_na=False)
    clean = pd.read_csv(DATA / "dmart_sales_clean.csv", parse_dates=["order_date"])
    months = pd.date_range(clean["order_date"].min().replace(day=1), clean["order_date"].max(), freq="MS")
    book = Workbook()
    book.calculation = CalcProperties(calcMode="autoNoTable", fullCalcOnLoad=True,
        iterate=True, iterateCount=100, iterateDelta=0.001)
    guide = book.active
    guide.title = "README_Sheet"
    write_guide(guide)
    write_data(book.create_sheet("Raw_Data"), raw)
    write_data(book.create_sheet("Clean_Data"), clean, clean=True)
    write_lookups(book.create_sheet("Lookups"))
    analysis = book.create_sheet("Analysis")
    write_analysis(analysis, months)
    dashboard = book.create_sheet("Dashboard")
    write_dashboard(dashboard, analysis, months)
    book.active = dashboard
    for sheet in book:
        sheet.sheet_view.showGridLines = False
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
        sheet.page_setup.fitToWidth = 1
        sheet.page_setup.fitToHeight = 0
    dashboard.print_area = "A1:P58"
    dashboard.page_setup.orientation = "landscape"
    dashboard.page_setup.fitToHeight = 1
    destination = ROOT / "dmart_workbook_base.xlsx"
    book.save(destination)
    print(f"Saved {destination.name} with {len(clean):,} clean lines.")


if __name__ == "__main__":
    main()
