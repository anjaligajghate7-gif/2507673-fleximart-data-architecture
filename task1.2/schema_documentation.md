Database Schema Documentation – FlexiMart
1. Entity–Relationship Description

The FlexiMart database is designed to store customer, product, and sales transaction data in a structured relational format. The schema supports efficient data storage, integrity, and analytical querying.

ENTITY: customers

Purpose:
Stores registered customer information for FlexiMart.

Attributes:

Attribute	Description
customer_id	Unique identifier for each customer (Primary Key)
first_name	Customer’s first name
last_name	Customer’s last name
email	Unique email address of the customer
phone	Standardized phone number
city	City of residence
registration_date	Date when the customer registered

Relationships:

One customer can place many orders

Relationship type: 1 : M (customers → orders)

ENTITY: products

Purpose:
Stores product catalog information.

Attributes:

Attribute	Description
product_id	Unique product identifier (Primary Key)
product_name	Name of the product
category	Product category
price	Unit selling price
stock_quantity	Available inventory count

Relationships:

One product can appear in many order items

Relationship type: 1 : M (products → order_items)

ENTITY: orders

Purpose:
Stores high-level order transaction details.

Attributes:

Attribute	Description
order_id	Unique order identifier (Primary Key)
customer_id	References customer who placed the order (Foreign Key)
order_date	Date of the order
total_amount	Total value of the order
status	Order status (e.g., Completed)

Relationships:

Each order belongs to one customer

One order can contain many order items

ENTITY: order_items

Purpose:
Stores line-level details of products within each order.

Attributes:

Attribute	Description
order_item_id	Unique identifier (Primary Key)
order_id	References orders table (Foreign Key)
product_id	References products table (Foreign Key)
quantity	Quantity purchased
unit_price	Price per unit at time of sale
subtotal	quantity × unit_price

2. Normalization Explanation (Third Normal Form – 3NF)

The FlexiMart database schema is designed following Third Normal Form (3NF) principles to ensure data integrity and eliminate redundancy.

Functional Dependencies

customers:
customer_id → first_name, last_name, email, phone, city, registration_date

products:
product_id → product_name, category, price, stock_quantity

orders:
order_id → customer_id, order_date, total_amount, status

order_items:
order_item_id → order_id, product_id, quantity, unit_price, subtotal

All non-key attributes depend only on the primary key, not on other non-key attributes.

Why This Schema Is in 3NF

Elimination of Partial Dependencies:
Each table uses a single-column primary key, so all attributes fully depend on that key.

Elimination of Transitive Dependencies:
Customer details are stored only in the customers table, and product details only in products. Orders and order items reference them via foreign keys instead of duplicating data.

Avoidance of Anomalies:

Update Anomaly: Changing a customer’s email requires updating only one row.

Insert Anomaly: New products or customers can be added without requiring an order.

Delete Anomaly: Deleting an order does not remove customer or product data.

This normalization ensures scalability, consistency, and reliable analytics.

3. Sample Data Representation
customers (Sample Records)
|customer_id	| first_name  |	last_name |	email	               |  phone	        |  city	     | registration_date
|1	            |  John	      | Doe	      | john.doe@example.com   | +91-9876543210 | New York   |	2023-01-01
|2	            |   Jane	  | Smith	  | jane.smith@example.com | +91-9876543211 | Los Angeles|	2023-01-02
|3	            |   Alice	  | Brown	  | alice.brown@example.com| +91-9876543213

products
|product_id	| product_name       |	category  |	price |	stock_quantity
| 1	        | iPhone 13	         |Electronics |799.99 |	50
|2	        | Samsung Galaxy S21 |Electronics |699.99 | 40
|3	        |Laptop Pro	         |Electronics |	0.00  |	30

Orders – Sample Data (After ETL Cleaning)
|order_id	|customer_id	|order_date	|total_amount |	status
|   1       |	1	        |2023-01-05	|799.99	      |Completed
|   2	    |   2	        |2023-01-05	|699.99	      |Completed
|   3	    |   1	        |2023-01-06	|99.98	      |Completed

Order Items – Sample Data
|order_item_id |order_id  |	product_id	| quantity |unit_price	| subtotal
| 1	           | 1	      | 1	        | 1	       |   799.99	| 799.99
| 2	           | 2	      | 2	        | 1	       |   699.99	| 699.99
| 3	           | 3	      | 4	        | 2	       |    49.99	| 99.98

