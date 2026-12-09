# DMart reference data in Airtable

The project [Airtable export](../01-dmart-retail-excel/data/airtable_import.csv) has 24 products and 13 stores. Each row has a record type, unique ID, and name. Product rows carry category and list price. Store rows carry city and region.

In Excel, each order line repeats product and store details, so the rows are easy to scan and summarize. In a relational setup, update a product or store in its own table and link each sales line to those records by ID. This keeps repeated values consistent.

1. Open the export and split the rows by **record_type**. Keep **record_id**, **name**, **category**, and **unit_price** for Products. Keep **record_id**, **name**, **city**, and **region** for Stores.
2. In an Airtable base, add a Products table and a Stores table. Import each set of rows into its own table and use **record_id** as the primary field. Set **unit_price** to a currency field.
3. If you add a Sales Lines table later, use linked-record fields for Product and Store. Match the sales CSV's product names to the product IDs in the export and use **store_id** directly for stores. Multiple sales lines can link to the same product or store.

```mermaid
erDiagram
    PRODUCTS ||--o{ SALES_LINES : identifies
    STORES ||--o{ SALES_LINES : records
    PRODUCTS {
        string product_id PK
        string name
        string category
    }
    STORES {
        string store_id PK
        string city
        string region
    }
    SALES_LINES {
        string order_id
        string product_id FK
        string store_id FK
        int quantity
    }
```
