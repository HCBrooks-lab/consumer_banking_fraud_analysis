from pathlib import Path
import sqlite3

import pandas as pd
import pyarrow.parquet as pq


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PARQUET_PATH = (
    PROJECT_ROOT
    / "processed_data"
    / "banking_transactions_clean.parquet"
)
DATABASE_PATH = (
    PROJECT_ROOT
    / "processed_data"
    / "banking_fraud_analysis.sqlite"
)
TEMP_DATABASE_PATH = (
    PROJECT_ROOT
    / "processed_data"
    / "banking_fraud_analysis_loading.sqlite"
)

BATCH_SIZE = 100_000

if TEMP_DATABASE_PATH.exists():
    TEMP_DATABASE_PATH.unlink()

connection = sqlite3.connect(TEMP_DATABASE_PATH)
cursor = connection.cursor()

cursor.executescript(
    """
    PRAGMA journal_mode = MEMORY;
    PRAGMA synchronous = OFF;
    PRAGMA temp_store = MEMORY;

    CREATE TABLE transactions (
        transaction_id TEXT PRIMARY KEY,
        timestamp TEXT NOT NULL,
        customer_id TEXT NOT NULL,
        card_id TEXT NOT NULL,
        device_id TEXT NOT NULL,
        ip_address TEXT NOT NULL,
        merchant_id TEXT NOT NULL,
        merchant_category TEXT NOT NULL,
        merchant_country TEXT NOT NULL,
        merchant_city TEXT NOT NULL,
        merchant_latitude REAL NOT NULL,
        merchant_longitude REAL NOT NULL,
        transaction_type TEXT NOT NULL,
        amount REAL NOT NULL,
        currency TEXT NOT NULL,
        is_fraud INTEGER NOT NULL
            CHECK (is_fraud IN (0, 1)),
        fraud_type TEXT,
        fraud_type_label TEXT NOT NULL,
        fraud_status TEXT NOT NULL,
        transaction_date TEXT NOT NULL,
        transaction_year INTEGER NOT NULL,
        transaction_month INTEGER NOT NULL,
        transaction_month_name TEXT NOT NULL,
        transaction_day_of_week TEXT NOT NULL,
        transaction_hour INTEGER NOT NULL,
        is_weekend INTEGER NOT NULL
            CHECK (is_weekend IN (0, 1))
    );
    """
)

parquet_file = pq.ParquetFile(PARQUET_PATH)
loaded_rows = 0

for batch_number, batch in enumerate(
    parquet_file.iter_batches(batch_size=BATCH_SIZE),
    start=1,
):
    frame = batch.to_pandas()

    frame["timestamp"] = frame["timestamp"].astype(str)
    frame["transaction_date"] = frame["transaction_date"].astype(str)
    frame["is_weekend"] = frame["is_weekend"].astype("int8")

    frame["fraud_type"] = (
        frame["fraud_type"]
        .astype(object)
        .where(frame["fraud_type"].notna(), None)
    )

    frame.to_sql(
        "transactions",
        connection,
        if_exists="append",
        index=False,
        chunksize=5_000,
    )

    connection.commit()
    loaded_rows += len(frame)

    print(
        f"Loaded batch {batch_number}: "
        f"{loaded_rows:,} rows"
    )

print("\nCreating indexes...")

cursor.executescript(
    """
    CREATE INDEX idx_transactions_timestamp
        ON transactions(timestamp);

    CREATE INDEX idx_transactions_fraud
        ON transactions(is_fraud, fraud_type);

    CREATE INDEX idx_transactions_customer
        ON transactions(customer_id);

    CREATE INDEX idx_transactions_merchant
        ON transactions(merchant_id);

    CREATE INDEX idx_transactions_category
        ON transactions(merchant_category);

    CREATE INDEX idx_transactions_type
        ON transactions(transaction_type);

    ANALYZE;
    """
)

connection.commit()

row_count = cursor.execute(
    "SELECT COUNT(*) FROM transactions"
).fetchone()[0]

unique_transaction_count = cursor.execute(
    "SELECT COUNT(DISTINCT transaction_id) FROM transactions"
).fetchone()[0]

fraud_count = cursor.execute(
    "SELECT SUM(is_fraud) FROM transactions"
).fetchone()[0]

integrity_result = cursor.execute(
    "PRAGMA integrity_check"
).fetchone()[0]

connection.close()

if row_count != loaded_rows:
    raise ValueError(
        f"Row-count mismatch: loaded {loaded_rows:,}, "
        f"database contains {row_count:,}"
    )

if unique_transaction_count != row_count:
    raise ValueError("Transaction IDs are not unique.")

if integrity_result != "ok":
    raise ValueError(
        f"SQLite integrity check failed: {integrity_result}"
    )

TEMP_DATABASE_PATH.replace(DATABASE_PATH)

database_size_mb = DATABASE_PATH.stat().st_size / (1024**2)

print("\nSQLITE LOAD COMPLETE")
print(f"Rows loaded: {row_count:,}")
print(f"Unique transaction IDs: {unique_transaction_count:,}")
print(f"Fraudulent transactions: {fraud_count:,}")
print(f"Integrity check: {integrity_result}")
print(f"Database size: {database_size_mb:,.1f} MB")
print(f"Database file: {DATABASE_PATH}")