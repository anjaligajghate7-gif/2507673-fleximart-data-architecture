import pandas as pd
import numpy as np
import sqlite3
import sqlalchemy
from sqlalchemy import create_engine, text
import logging
import os
import re
from datetime import datetime

# Set up logging to track the ETL process and record any issues
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("etl_process.log"), # Log to file
        logging.StreamHandler()                # Log to console
    ]
)

class ETLPipeline:
    """
    ETL Pipeline for FlexiMart data integration.
    Handles data extraction from CSV, transformation/cleaning, and loading into a relational DB.
    """
    def __init__(self, db_url="sqlite:///fleximart.db"):
        # Defaulting to SQLite for demonstration, but compatible with MySQL/PostgreSQL
        self.db_url = db_url
        self.engine = create_engine(db_url)
        self.report = {
            "customers": {"processed": 0, "duplicates": 0, "missing_handled": 0, "loaded": 0},
            "products": {"processed": 0, "duplicates": 0, "missing_handled": 0, "loaded": 0},
            "sales": {"processed": 0, "duplicates": 0, "missing_handled": 0, "loaded": 0}
        }

    def create_tables(self):
        """Create database schema based on requirements."""
        logging.info("Creating database schema...")
        with self.engine.connect() as conn:
            # Drop tables if they exist for a clean run (optional, depends on use case)
            conn.execute(text("DROP TABLE IF EXISTS order_items;"))
            conn.execute(text("DROP TABLE IF EXISTS orders;"))
            conn.execute(text("DROP TABLE IF EXISTS products;"))
            conn.execute(text("DROP TABLE IF EXISTS customers;"))
            
            # Use SQLite compatible syntax but maintain structure
            # Note: AUTOINCREMENT is specific to SQLite, AUTO_INCREMENT for MySQL
            auto_inc = "AUTOINCREMENT" if "sqlite" in self.db_url else "AUTO_INCREMENT"
            
            conn.execute(text(f"""
                CREATE TABLE customers (
                    customer_id INTEGER PRIMARY KEY {auto_inc},
                    first_name VARCHAR(50) NOT NULL,
                    last_name VARCHAR(50) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    phone VARCHAR(20),
                    city VARCHAR(50),
                    registration_date DATE
                );
            """))
            
            conn.execute(text(f"""
                CREATE TABLE products (
                    product_id INTEGER PRIMARY KEY {auto_inc},
                    product_name VARCHAR(100) NOT NULL,
                    category VARCHAR(50) NOT NULL,
                    price DECIMAL(10,2) NOT NULL,
                    stock_quantity INT DEFAULT 0
                );
            """))
            
            conn.execute(text(f"""
                CREATE TABLE orders (
                    order_id INTEGER PRIMARY KEY {auto_inc},
                    customer_id INT NOT NULL,
                    order_date DATE NOT NULL,
                    total_amount DECIMAL(10,2) NOT NULL,
                    status VARCHAR(20) DEFAULT 'Pending',
                    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
                );
            """))
            
            conn.execute(text(f"""
                CREATE TABLE order_items (
                    order_item_id INTEGER PRIMARY KEY {auto_inc},
                    order_id INT NOT NULL,
                    product_id INT NOT NULL,
                    quantity INT NOT NULL,
                    unit_price DECIMAL(10,2) NOT NULL,
                    subtotal DECIMAL(10,2) NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders(order_id),
                    FOREIGN KEY (product_id) REFERENCES products(product_id)
                );
            """))
            conn.commit()
        logging.info("Schema created successfully.")

    def standardize_phone(self, phone):
        if pd.isna(phone):
            return None
        # Remove all non-numeric characters
        digits = re.sub(r'\D', '', str(phone))
        # Handle cases where it might have a country code prefix like 91
        if len(digits) == 10:
            return f"+91-{digits}"
        elif len(digits) == 12 and digits.startswith("91"):
            return f"+91-{digits[2:]}"
        elif len(digits) > 10:
            return f"+91-{digits[-10:]}"
        return f"+91-{digits.zfill(10)}"

    def standardize_date(self, date_str):
        if pd.isna(date_str) or str(date_str).strip() == "":
            return None
        try:
            # Pandas to_datetime is quite flexible
            return pd.to_datetime(date_str).strftime('%Y-%m-%d')
        except:
            return None

    def transform_customers(self, df):
        logging.info("Transforming Customer data...")
        self.report["customers"]["processed"] = len(df)
        
        # 1. Remove exact duplicates (except orig_id)
        cols_to_check = [c for c in df.columns if c != 'orig_id']
        initial_len = len(df)
        df = df.drop_duplicates(subset=cols_to_check)
        self.report["customers"]["duplicates"] = initial_len - len(df)
        
        # 2. Handle missing values
        # Email is critical (UNIQUE NOT NULL)
        missing_emails = df['email'].isna().sum()
        df = df.dropna(subset=['email'])
        self.report["customers"]["missing_handled"] += missing_emails
        
        # 3. Standardize formats
        df['first_name'] = df['first_name'].str.strip().str.title()
        df['last_name'] = df['last_name'].str.strip().str.title()
        df['city'] = df['city'].str.strip().str.title()
        df['phone'] = df['phone'].apply(self.standardize_phone)
        
        # 4. Convert date formats
        df['registration_date'] = df['registration_date'].apply(self.standardize_date)
        
        return df


    def transform_products(self, df):
        logging.info("Transforming Product data...")
        self.report["products"]["processed"] = len(df)
        
        # 1. Remove duplicates (except orig_id)
        cols_to_check = [c for c in df.columns if c != 'orig_id']
        initial_len = len(df)
        df = df.drop_duplicates(subset=cols_to_check)
        self.report["products"]["duplicates"] = initial_len - len(df)
        
        # 2. Standardize category names
        df['category'] = df['category'].str.strip().str.capitalize()
        
        # 3. Handle missing values & Data Validation
        # Price is NOT NULL
        missing_prices = df['price'].isna().sum()
        df['price'] = pd.to_numeric(df['price'], errors='coerce').fillna(0.0)
        # Prevent negative prices
        df.loc[df['price'] < 0, 'price'] = 0.0
        self.report["products"]["missing_handled"] += missing_prices
        
        # Stock quantity default 0
        missing_stock = df['stock_quantity'].isna().sum()
        df['stock_quantity'] = pd.to_numeric(df['stock_quantity'], errors='coerce').fillna(0).astype(int)
        # Prevent negative stock
        df.loc[df['stock_quantity'] < 0, 'stock_quantity'] = 0
        self.report["products"]["missing_handled"] += missing_stock
        
        return df


    def transform_sales(self, df):
        logging.info("Transforming Sales data...")
        self.report["sales"]["processed"] = len(df)
        
        # 1. Remove duplicates
        initial_len = len(df)
        df = df.drop_duplicates()
        self.report["sales"]["duplicates"] = initial_len - len(df)
        
        # 2. Handle missing critical IDs
        missing_ids = df[['customer_id', 'product_id']].isna().any(axis=1).sum()
        df = df.dropna(subset=['customer_id', 'product_id'])
        self.report["sales"]["missing_handled"] += missing_ids
        
        # 3. Convert date formats and handle invalid dates (Order Date is NOT NULL)
        df['order_date'] = df['order_date'].apply(self.standardize_date)
        invalid_dates = df['order_date'].isna().sum()
        if invalid_dates > 0:
            logging.warning(f"Dropping {invalid_dates} sales records due to invalid order dates.")
            df = df.dropna(subset=['order_date'])
            self.report["sales"]["missing_handled"] += invalid_dates
        
        # 4. Numeric conversion and subtotal calculation
        df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(1).astype(int)
        # Data validation: ensure positive quantity
        df.loc[df['quantity'] <= 0, 'quantity'] = 1
        
        df['unit_price'] = pd.to_numeric(df['unit_price'], errors='coerce').fillna(0.0)
        df['subtotal'] = df['quantity'] * df['unit_price']
        
        return df



    def run(self):
        """Execute the full ETL process."""
        try:
            logging.info("--- Starting FlexiMart ETL Pipeline ---")
            
            # 1. Create Schema
            self.create_tables()
            
            # 2. Extract
            logging.info("Step 1: Extracting data from CSV files...")
            files = ['customers_raw.csv', 'products_raw.csv', 'sales_raw.csv']
            dataframes = {}
            
            for file in files:
                if not os.path.exists(file):
                    raise FileNotFoundError(f"Missing essential data file: {file}")
                
                try:
                    df = pd.read_csv(file)
                    if df.empty:
                        logging.warning(f"File {file} is empty.")
                    dataframes[file] = df
                    logging.info(f"Successfully read {file} with {len(df)} records.")
                except Exception as e:
                    logging.error(f"Error reading {file}: {str(e)}")
                    raise

            customers_df = dataframes['customers_raw.csv']
            products_df = dataframes['products_raw.csv']
            sales_df = dataframes['sales_raw.csv']
            
            # 3. Transform
            logging.info("Step 2: Transforming data...")
            
            # For customers and products, we'll keep track of their original row-based ID 
            # to maintain relationships with sales_raw.csv
            customers_df['orig_id'] = range(1, len(customers_df) + 1)
            products_df['orig_id'] = range(1, len(products_df) + 1)
            
            customers_df = self.transform_customers(customers_df)
            products_df = self.transform_products(products_df)
            sales_df = self.transform_sales(sales_df)
            
            # 4. Load
            logging.info("Step 3: Loading data into database...")
            
            # Load Customers
            # Note: We load with original IDs to maintain sales integrity
            customers_to_load = customers_df.rename(columns={'orig_id': 'customer_id'})
            customers_to_load.to_sql('customers', self.engine, if_exists='append', index=False)
            self.report["customers"]["loaded"] = len(customers_to_load)
            logging.info(f"Loaded {len(customers_to_load)} customers.")
            
            # Load Products
            products_to_load = products_df.rename(columns={'orig_id': 'product_id'})
            products_to_load.to_sql('products', self.engine, if_exists='append', index=False)
            self.report["products"]["loaded"] = len(products_to_load)
            logging.info(f"Loaded {len(products_to_load)} products.")
            
            # Load Sales (Orders and Order Items)
            # We must only load sales where BOTH customer and product successfully made it through transformation
            valid_cust_ids = set(customers_df['orig_id'])
            valid_prod_ids = set(products_df['orig_id'])
            
            sales_loaded_count = 0
            for index, row in sales_df.iterrows():
                try:
                    # Data integrity check: check if IDs exist in our cleaned master lists
                    if row['customer_id'] not in valid_cust_ids:
                        logging.warning(f"Skipping sale at row {index}: Customer ID {row['customer_id']} invalid or dropped.")
                        continue
                    if row['product_id'] not in valid_prod_ids:
                        logging.warning(f"Skipping sale at row {index}: Product ID {row['product_id']} invalid or dropped.")
                        continue
                        
                    with self.engine.begin() as conn: # Transactional insert
                        # Create Order
                        result = conn.execute(text("""
                            INSERT INTO orders (customer_id, order_date, total_amount, status)
                            VALUES (:cust_id, :date, :total, 'Completed')
                        """), {
                            "cust_id": row['customer_id'],
                            "date": row['order_date'],
                            "total": row['subtotal']
                        })
                        
                        # Get the order_id for the item
                        order_id = conn.execute(text("SELECT last_insert_rowid()")).scalar()
                        
                        # Create Order Item
                        conn.execute(text("""
                            INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal)
                            VALUES (:order_id, :prod_id, :qty, :price, :subtotal)
                        """), {
                            "order_id": order_id,
                            "prod_id": row['product_id'],
                            "qty": row['quantity'],
                            "price": row['unit_price'],
                            "subtotal": row['subtotal']
                        })
                    sales_loaded_count += 1
                except Exception as e:
                    logging.error(f"Failed to load sale at index {index}: {str(e)}")
                    # Continue with next sale instead of crashing the whole pipeline
            
            self.report["sales"]["loaded"] = sales_loaded_count
            logging.info("ETL Pipeline completed.")
            
            self.generate_report()
            
        except Exception as e:
            logging.critical(f"ETL Pipeline CRITICAL FAILURE: {str(e)}")
            raise


    def generate_report(self):
        logging.info("Generating data quality report...")
        report_content = f"""Data Quality Report - Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
============================================================

1. Customers Table:
   - Records Processed: {self.report['customers']['processed']}
   - Duplicates Removed: {self.report['customers']['duplicates']}
   - Missing Values Handled: {self.report['customers']['missing_handled']}
   - Records Loaded Successfully: {self.report['customers']['loaded']}

2. Products Table:
   - Records Processed: {self.report['products']['processed']}
   - Duplicates Removed: {self.report['products']['duplicates']}
   - Missing Values Handled: {self.report['products']['missing_handled']}
   - Records Loaded Successfully: {self.report['products']['loaded']}

3. Sales/Orders Transformation:
   - Records Processed: {self.report['sales']['processed']}
   - Duplicates Removed: {self.report['sales']['duplicates']}
   - Missing Values Handled: {self.report['sales']['missing_handled']}
   - Total Transactions Loaded: {self.report['sales']['loaded']}

Note: 'Missing Values Handled' includes rows dropped due to critical missing fields (like Email or IDs) 
and fields filled with default values (like Price or Stock).
"""
        with open("data_quality_report.txt", "w") as f:
            f.write(report_content)
        logging.info("Report saved to data_quality_report.txt")

if __name__ == "__main__":
    # --- DATABASE CONFIGURATION ---
    # For MySQL: "mysql+mysqlconnector://user:password@localhost/fleximart"
    # For PostgreSQL: "postgresql://user:password@localhost/fleximart"
    # For demonstration, we use SQLite:
    DATABASE_URL = "sqlite:///fleximart.db"

    logging.info("Starting FlexiMart ETL Pipeline...")
    pipeline = ETLPipeline(db_url=DATABASE_URL)
    pipeline.run()
    logging.info("Process finished. Check data_quality_report.txt for details.")
