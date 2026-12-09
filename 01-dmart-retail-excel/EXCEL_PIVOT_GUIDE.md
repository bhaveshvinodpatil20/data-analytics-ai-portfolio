# Finish the DMart workbook in Excel

Use desktop Excel for Windows. Excel 2021 or Microsoft 365 also supports the XLOOKUP example on the Lookups sheet.

## Save a working copy

1. Open **dmart_workbook_base.xlsx**. If Protected View appears, choose **Enable Editing**.
2. Go to **File → Save As → Browse**. In **File name**, enter **DMart_Retail_Dashboard.xlsx**. Keep **Excel Workbook (*.xlsx)** selected and click **Save**.
3. Click the **+** beside the worksheet tabs. Double-click the new tab and name it **Pivots**.

## Add the regional PivotTable

1. Open **Clean_Data** and click **A2**, inside the **DMartSales** table.
2. Choose **Insert → PivotTable → From Table/Range**. Confirm **DMartSales** appears in **Table/Range**.
3. Select **Existing Worksheet**. Enter **Pivots!$A$4** in **Location** and click **OK**. Leave **Add this data to the Data Model** unchecked.
4. In **PivotTable Fields**, drag **region** to **Rows**, and **Revenue** and **Profit** to **Values**.
5. For each value field, open its dropdown in **Values → Value Field Settings**. Select **Sum**. Click **Number Format → Currency**, choose the **₹** symbol and two decimal places, then click **OK** twice.
6. Click inside the PivotTable. Under **PivotTable Analyze**, enter **RegionalSales** in the **PivotTable Name** box and press **Enter**.

## Add the category PivotTable with the same source cache

1. Click inside **RegionalSales**. Choose **PivotTable Analyze → Select → Entire PivotTable**, then press **Ctrl+C**.
2. Select **Pivots!H4** and press **Ctrl+V**. Copying the first PivotTable gives both tables a shared source cache so one set of controls can filter them.
3. Click the copy. In **PivotTable Analyze → PivotTable Name**, enter **CategorySales** and press **Enter**.
4. Drag **region** out of **Rows**, then drag **category** into **Rows**. Keep **Sum of Revenue** and **Sum of Profit** in **Values**.

## Add one PivotChart

1. Click inside **CategorySales**. Choose **PivotTable Analyze → PivotChart**.
2. Select **Column → Clustered Column**, then click **OK**.
3. Click the chart title and enter **Revenue and profit by category**. Drag the chart below the category table, with its top-left corner near **H19**.

## Add two slicers and one timeline

1. Click inside **RegionalSales**. Choose **PivotTable Analyze → Insert Slicer**. Tick **region** and **category**, then click **OK**. Position the slicers below the regional table near **A14** and **D14**.
2. Click inside **RegionalSales** again. Choose **PivotTable Analyze → Insert Timeline**, tick **order_date**, and click **OK**. Move the timeline near **A31**. Use its time-level dropdown to choose **Months**.
3. For each slicer and the timeline, right-click its frame and choose **Report Connections**. Tick both **RegionalSales** and **CategorySales** and click **OK**. If the right-click menu is unavailable, select the control and use **Report Connections** on the **Slicer** or **Timeline** ribbon tab.
4. Select **West** in the region slicer and **Staples** in the category slicer. With the timeline cleared, both PivotTables should show **₹394,346.25** revenue and **₹74,272.25** profit. The PivotChart follows the category PivotTable.
5. Select **March 2025** on the timeline and confirm that both tables and the chart respond. Click the **Clear Filter** icon on all three controls.
6. Press **Ctrl+S**. The unfiltered grand totals should show **₹3,679,256.80** revenue and **₹680,075.28** profit.
