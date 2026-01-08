# FlexiMart - Data Engineering & Database Project
**Student Name:** Anjali Gajghate
**Student ID:** 2507673
**Email:** anjaligajghate7@gmail.com
**Date:** 08 Jan 2026

## Project Overview

FlexiMart is an all-inclusive retail database project created to address different management of information requirements for a contemporary e-commerce platform. I built an end-to-end solution that consists of a star-schema data warehouse for comprehensive business analytics, a customizable NoSQL product catalog using MongoDB, and a relational ETL pipeline for structured sales data.

## Repository Structure

├── part1-database-etl/ (task1.1, task1.2, task1.3)
│   ├── etl_pipeline.py
│   ├── schema_documentation.md
│   ├── business_queries.sql
│   └── data_quality_report.txt
├── part2-nosql/ (task2.1, task2.2)
│   ├── nosql_analysis.md
│   ├── mongodb_operations.js
│   └── products_catalog.json
├── part3-datawarehouse/ (task3.1, task3.2, task3.3)
│   ├── star_schema_design.md
│   ├── warehouse_schema.sql
│   ├── warehouse_data.sql
│   └── analytics_queries.sql
└── README.md

## Technologies Used

- **Python 3.x**: pandas, sqlite3 for ETL processing
- **SQL**: SQLite/MySQL compatible syntax for transactional and analytical schemas
- **MongoDB**: Version 6.0+ for NoSQL document storage
- **Node.js**: For MongoDB automation and operations

## Setup Instructions

### Database Setup (Relational)

```bash
# Run the ETL Pipeline to process raw data and create the SQLite database
python task1.1/etl_pipeline.py

# View the generated database queries
# (Queries are located in task1.3/business_queries.sql)
```

### MongoDB Setup

```bash
# Navigate to the NoSQL directory
cd task2.2

# Install dependencies (includes mongodb-memory-server fallback)
npm install

# Run the MongoDB operations script
# Note: The script will automatically load products_catalog.json
node mongodb_operations.js
```

### Data Warehouse Setup

```bash
# Navigate to the warehouse directory
# Review the Star Schema design in task3.1/star_schema_design.md
# Run schema and data scripts (Compatible with SQL clients)
# task3.2/warehouse_schema.sql
# task3.2/warehouse_data.sql
```

## Key Learnings

-**End-to-End ETL**: I discovered how to use automated validation and cleaning scripts to convert messy, real-world CSV data into a tidy, structured database format.
Using NoSQL for flexible, nested product catalogs and SQL for inflexible transactional data, I was able to have hands-on expertise in selecting the appropriate database for the task.
I learned how to optimize databases for read-heavy business intelligence rather than just write-heavy transactions by designing a star schema.
My comprehension of resilient DevOps methods has been enhanced by the introduction of fallback strategies for database connectivity.

## Challenges Faced

1. Data Quality Problems: There were a lot of duplicates and conflicting date formats in the raw datasets. Using regular expression matching and a powerful Python cleansing layer, I was able to solve this.
2. **MongoDB Connectivity**: Problems with connections frequently arise if scripts are run in multiple contexts. In order to ensure that the project is still portable and runnable elsewhere, I integrated `mongodb-memory-server` as a fallback.
