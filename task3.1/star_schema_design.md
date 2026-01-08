Section 1: Schema Overview:-

This data warehouse examines past FlexiMart sales trends using a star structure. Fast and flexible analytical queries can be made possible by the design's separation of quantifiable sales data (facts) from descriptive business data (dimensions).

FACT TABLE: fact_sales

Grain: One row for each product and line item in the order.

Business Process: Sales transactions which take place when customers purchase products.

Measures (Numerical Data):

Quantity_sold: The number of units sold for each order line

unit_price: The cost per unit at the moment of sale

discount_amount: The order line's discount

total_amount: The final sale value is computed as:

(sold amount × unit price) • discount_amount

Foreign Keys:

date_key → dim_date

product_key → dim_product

customer_key → dim_customer

The fact table has been optimized for reporting and aggregation because it only includes foreign keys and numerical measures.

DIMENSION TABLE: dim_date

The goal is to support time-based analysis, including daily, monthly, quarterly, and annual trends, by providing a consolidated time dimension.

Type: Conformed Dimension, which is used in all fact tables.

Attributes:

date_key (PK): YYYYMMDD format surrogate key (e.g., 20240115)

full_date: The date on the calendar

day_of_week: Tuesday, Monday, etc.

Month: Numerical (1–12) months

month_name: February, January, etc.

period: Q1, Q2, Q3, and Q4

Calendar year: 2023, 2024, and so on

is_weekend: A Boolean flag that denotes the weekend

Versatile time-based slicing without recalculating date logic is made possible by this dimension.

DIMENSION TABLE: dim_product:-

The dim_product table has the purpose of storing descriptive data about the products that FlexiMart sells. This makes it possible to analyze sales performance across various brands, subcategories, and product categories.

Type: Descriptive dimension (assumed Type 1; slowly changing dimension).

Attributes:

product_key (PK): A data warehouse-generated surrogate key

product_id: The source system's business identification for the product

product_name: The product's name

category: High-end product category (such as fashion or electronics)

subcategory: Comprehensive product categorization (e.g., clothing, smartphones)

trademark: Name of the manufacturer or brand

standard_price: The product's listed price

warranty_months: The length of the product's warranty

Sales analysis at the product, category, and brand levels is made possible by this dimension.

DIMENSION TABLE: dim_customer
The dim_customer database is used to contain descriptive information about customers in order to facilitate the analysis of their demographics and purchasing habits.

Type: Dimensional description.

Attributes:

customer_key (PK): A data warehouse-generated surrogate key

customer_id: The source system's business customer identifier

first_name: The first name of the client

last_name: The last name of the client

email: The client's email address

phone: The customer's number

city: The home city of the client

registration_date: The customer's registration date

This dimension facilitates customer-centric analysis, including consumer segmentation, geographic patterns, and repeat purchases.

Section 2: Design Decisions 

The transaction line-item level, or one entry per product per order, determines the granularity of the fact database. Because it makes it possible to track precise quantities sold, pricing at the time of sale, and discounts applied to specific products, this level of information is crucial for reliable sales analysis. By combining specific data, it also makes flexible analysis possible at higher levels, including daily, monthly, or category-wise sales.

To guarantee data warehouse performance and stability, surrogate keys are utilized in place of natural keys. Surrogate keys are system-generated, concise, and consistent, while natural keys from source systems may vary, change, or be reused between systems. This makes managing Slowly Changing Dimensions easier and increases join efficiency.

By separating quantifiable facts from descriptive dimensions, this star schema design facilitates drill-down operations (e.g., annual sales → monthly → daily → product level) and roll-up activities (e.g., product → category → total sales), allowing for quick and simple analytical inquiries.

Section 3: Sample Data Flow 

When a customer puts a purchase order, a sales transaction starts in the operational (OLTP) system.
For instance, on January 15, 2024, John Doe places Order #101 for two laptop computers at a cost of ₹50,000 each.

The transaction is taken out of the source tables (orders, customers, and products) during the ETL process. The YYYYMMDD format is used to convert the order date into a surrogate date_key (20240115). To obtain their surrogate keys (product_key = 5, customer_key = 12), the product and customer are contrasted to current dimension records.

After that, a single row representing just one order line item is loaded into the fact table with the converted data. Quantity × unit price is used to figure out the total amount.

This procedure guarantees the successful storage of comprehensive transactional data while preserving relationships to descriptive dimensions for analytical reporting.