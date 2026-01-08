# FlexiMart MongoDB Operations (Task 2.2)

This project demonstrates basic MongoDB operations using Node.js for the FlexiMart product catalog.

## Project Structure

- `mongodb_operations.js`: Main JavaScript file containing the logic for connecting to MongoDB and performing operations.
- `products_catalog.json`: Source data containing product information in JSON format.
- `package.json`: Node.js configuration file with dependencies.

## Prerequisites

- **Node.js**: Installed on your system.
- **MongoDB**: A running MongoDB instance (default port 27017).
  - *Note: The script includes a fallback to `mongodb-memory-server` if a local instance is not found.*

## Installation

1. Navigate to the task directory:
   ```powershell
   cd c:\AnEx\FlexiMart_Assignment\FlexiMart_Assignment\task2.2
   ```
2. Install dependencies:
   ```powershell
   npm install
   ```

## How to Run

Execute the script using Node.js:
```powershell
node mongodb_operations.js
```

## Operations Performed

The script performs the following sequence of operations:

1.  **Load Data**: Reads `products_catalog.json`, clears the existing collection, and inserts the new data.
2.  **Basic Query**: Finds "Electronics" products with a price less than 50,000.
3.  **Aggregation**: Calculates the average product price for each category.
4.  **Update**: Increases the stock count by 10 for all products in the "Electronics" category.
5.  **Delete**: Removes any products that have a stock of 0.

## Output

The script provides console logs for each step, confirming connections and showing the results of queries and updates.
