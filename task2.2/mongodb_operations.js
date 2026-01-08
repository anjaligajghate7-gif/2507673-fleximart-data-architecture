/*************************************************
 * Task 2.2: MongoDB Implementation (Node.js)
 * Database: fleximart_db
 * Collection: products
 *************************************************/


const { MongoClient } = require("mongodb");
const fs = require("fs");
const path = require("path");
const { MongoMemoryServer } = require('mongodb-memory-server');

// MongoDB configuration
const dbName = "fleximart_db";
const collectionName = "products";
let client;
let mongod;

async function runOperations() {
  try {
    // Attempt local connection first
    const localUrl = "mongodb://localhost:27017";
    console.log("🔌 Attempting to connect to local MongoDB...");

    try {
      client = new MongoClient(localUrl, { serverSelectionTimeoutMS: 2000 });
      await client.connect();
      console.log("✅ Connected to local MongoDB");
    } catch (e) {
      console.log("⚠️ Local MongoDB not found. Starting in-memory database...");
      mongod = await MongoMemoryServer.create();
      const uri = mongod.getUri();
      client = new MongoClient(uri);
      await client.connect();
      console.log("✅ Connected to in-memory MongoDB");
    }

    const db = client.db(dbName);
    const products = db.collection(collectionName);

    /* ============================================
       Operation 1: Load Data
       Read from products_catalog.json and insert
       ============================================ */
    console.log("📂 Reading data from products_catalog.json...");
    const dataPath = path.join(__dirname, "products_catalog.json");
    if (!fs.existsSync(dataPath)) {
      throw new Error(`File not found: ${dataPath}`);
    }
    const rawData = fs.readFileSync(dataPath, "utf8");
    const jsonData = JSON.parse(rawData);

    // Clear existing data before loading
    await products.deleteMany({});
    console.log("🧹 Collection cleared");

    const insertResult = await products.insertMany(jsonData);
    console.log(`✅ ${insertResult.insertedCount} products loaded into MongoDB`);

    const totalCount = await products.countDocuments();
    console.log(`📦 Total products in collection: ${totalCount}`);

    /* ============================================
       Operation 2: Basic Query (2 marks)
       Electronics products with price < 50000
       ============================================ */
    const electronics = await products
      .find(
        { category: "Electronics", price: { $lt: 50000 } },
        { projection: { _id: 0, name: 1, price: 1, stock: 1 } }
      )
      .toArray();

    console.log("🔍 Electronics under 50000:");
    console.log(electronics);

    /* ============================================
       Operation 3: Aggregation (2 marks)
       Average price per category
       ============================================ */
    const avgPrice = await products
      .aggregate([
        {
          $group: {
            _id: "$category",
            average_price: { $avg: "$price" }
          }
        }
      ])
      .toArray();

    console.log("📊 Average price per category:");
    console.log(avgPrice);

    /* ============================================
       Operation 4: Update (2 marks)
       Increase stock by 10 for Electronics
       ============================================ */
    const updateResult = await products.updateMany(
      { category: "Electronics" },
      { $inc: { stock: 10 } }
    );

    console.log(
      `✏️ Updated ${updateResult.modifiedCount} Electronics products`
    );

    /* ============================================
       Operation 5: Delete (2 marks)
       Remove products with stock = 0
       ============================================ */
    const deleteResult = await products.deleteMany({ stock: 0 });

    console.log(
      `🗑️ Deleted ${deleteResult.deletedCount} out-of-stock products`
    );

  } catch (error) {
    console.error("❌ Error:", error);
  } finally {
    if (client) await client.close();
    if (mongod) await mongod.stop();
    console.log("🔒 MongoDB connection closed");
  }
}

// Run all operations
runOperations();
