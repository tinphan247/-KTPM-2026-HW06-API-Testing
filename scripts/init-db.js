/**
 * Initialize the EShop SQLite database and exit cleanly.
 *
 * Usage:
 *   node scripts/init-db.js
 *   SUT_BACKEND=C:\path\to\eshop\backend node scripts/init-db.js
 */
const path = require("path");
const fs = require("fs");

const backendDir =
  process.env.SUT_BACKEND ||
  path.resolve(__dirname, "..", "eshop-sut", "backend");
const databaseModule = path.join(backendDir, "database.js");

if (!fs.existsSync(databaseModule)) {
  console.error(`[init-db] Cannot find ${databaseModule}`);
  console.error(
    "[init-db] Clone the SUT into ./eshop-sut or set SUT_BACKEND to the backend folder."
  );
  process.exit(1);
}

const db = require(databaseModule);

// database.js runs CREATE/INSERT asynchronously; wait for the event loop to drain.
setTimeout(() => {
  db.close((err) => {
    if (err) {
      console.error("[init-db] Failed to close database:", err.message);
      process.exit(1);
    }
    console.log("[init-db] Database initialized and closed.");
    process.exit(0);
  });
}, 2500);
