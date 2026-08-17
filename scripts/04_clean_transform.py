from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "raw_data" / "Fraud Detection Dataset.csv"
OUTPUT_PATH = (
    PROJECT_ROOT
    / "processed_data"
    / "banking_transactions_clean.parquet"
)

CHUNK_SIZE = 100_000

STRING_COLUMNS = [
    "transaction_id",
    "customer_id",
    "card_id",
    "device_id",
    "ip_address",
    "merchant_id",
    "merchant_category",
    "merchant_country",
    "merchant_city",
    "transaction_type",
    "currency",
    "fraud_type",
]

writer = None
processed_rows = 0

try:
    for chunk_number, chunk in enumerate(
        pd.read_csv(RAW_PATH, chunksize=CHUNK_SIZE),
        start=1,
    ):
        for column in STRING_COLUMNS:
            chunk[column] = chunk[column].astype("string").str.strip()

        chunk["timestamp"] = pd.to_datetime(
            chunk["timestamp"],
            errors="raise",
            utc=True,
        )

        chunk["amount"] = pd.to_numeric(
            chunk["amount"],
            errors="raise",
        )

        chunk["merchant_latitude"] = pd.to_numeric(
            chunk["merchant_latitude"],
            errors="raise",
        )
        chunk["merchant_longitude"] = pd.to_numeric(
            chunk["merchant_longitude"],
            errors="raise",
        )

        chunk["is_fraud"] = pd.to_numeric(
            chunk["is_fraud"],
            errors="raise",
        ).astype("int8")

        chunk["merchant_category"] = (
            chunk["merchant_category"].str.lower()
        )
        chunk["merchant_country"] = (
            chunk["merchant_country"].str.upper()
        )
        chunk["transaction_type"] = (
            chunk["transaction_type"].str.lower()
        )
        chunk["currency"] = chunk["currency"].str.upper()
        chunk["fraud_type"] = chunk["fraud_type"].str.lower()

        chunk["fraud_type_label"] = (
            chunk["fraud_type"].fillna("not_fraud")
        )
        chunk["fraud_status"] = chunk["is_fraud"].map(
            {0: "Legitimate", 1: "Fraud"}
        )

        chunk["transaction_date"] = chunk["timestamp"].dt.date
        chunk["transaction_year"] = (
            chunk["timestamp"].dt.year.astype("int16")
        )
        chunk["transaction_month"] = (
            chunk["timestamp"].dt.month.astype("int8")
        )
        chunk["transaction_month_name"] = (
            chunk["timestamp"].dt.month_name()
        )
        chunk["transaction_day_of_week"] = (
            chunk["timestamp"].dt.day_name()
        )
        chunk["transaction_hour"] = (
            chunk["timestamp"].dt.hour.astype("int8")
        )
        chunk["is_weekend"] = (
            chunk["timestamp"].dt.dayofweek >= 5
        )

        table = pa.Table.from_pandas(
            chunk,
            preserve_index=False,
        )

        if writer is None:
            writer = pq.ParquetWriter(
                OUTPUT_PATH,
                table.schema,
                compression="snappy",
            )

        writer.write_table(table)
        processed_rows += len(chunk)

        print(
            f"Transformed chunk {chunk_number}: "
            f"{processed_rows:,} rows"
        )

finally:
    if writer is not None:
        writer.close()

parquet_file = pq.ParquetFile(OUTPUT_PATH)
saved_rows = parquet_file.metadata.num_rows
saved_columns = parquet_file.metadata.num_columns
file_size_mb = OUTPUT_PATH.stat().st_size / (1024**2)

if saved_rows != processed_rows:
    raise ValueError(
        f"Row-count mismatch: processed {processed_rows:,}, "
        f"saved {saved_rows:,}"
    )

print("\nTRANSFORMATION COMPLETE")
print(f"Rows saved: {saved_rows:,}")
print(f"Columns saved: {saved_columns:,}")
print(f"Parquet size: {file_size_mb:,.1f} MB")
print(f"Output file: {OUTPUT_PATH}")