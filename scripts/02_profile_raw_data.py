from collections import Counter
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "raw_data" / "Fraud Detection Dataset.csv"
CHUNK_SIZE = 100_000

total_rows = 0
missing_counts = None
invalid_amounts = 0
invalid_timestamps = 0

fraud_counts = Counter()
fraud_type_counts = Counter()
transaction_type_counts = Counter()
currency_counts = Counter()

amount_sum = 0.0
amount_count = 0
minimum_amount = float("inf")
maximum_amount = float("-inf")
earliest_timestamp = None
latest_timestamp = None

for chunk_number, chunk in enumerate(
    pd.read_csv(DATA_PATH, chunksize=CHUNK_SIZE),
    start = 1,
):
    total_rows += len(chunk)

    chunk_missing = chunk.isna().sum()
    if missing_counts is None:
        missing_counts = chunk_missing
    else:
        missing_counts = missing_counts.add(chunk_missing, fill_value=0)

    fraud_counts.update(chunk["is_fraud"].value_counts(dropna = False).to_dict())
    fraud_type_counts.update(
        chunk["fraud_type"].fillna("not_fraud").value_counts().to_dict()
    )
    transaction_type_counts.update(
        chunk["transaction_type"].value_counts(dropna = False).to_dict()
    )
    currency_counts.update(
        chunk["currency"].value_counts(dropna = False).to_dict()
    )

    amounts = pd.to_numeric(chunk["amount"], errors="coerce")
    invalid_amounts += amounts.isna().sum()

    valid_amounts = amounts.dropna()
    if not valid_amounts.empty:
        amount_sum += valid_amounts.sum()
        amount_count += valid_amounts.count()
        minimum_amount = min(minimum_amount, valid_amounts.min())
        maximum_amount = max(maximum_amount, valid_amounts.max())

    timestamps = pd.to_datetime(
        chunk["timestamp"],
        errors = "coerce",
        utc = True,
    )
    invalid_timestamps += timestamps.isna().sum()

    valid_timestamps = timestamps.dropna()
    if not valid_timestamps.empty:
        chunk_earliest = valid_timestamps.min()
        chunk_latest = valid_timestamps.max()

        if earliest_timestamp is None or chunk_earliest < earliest_timestamp:
            earliest_timestamp = chunk_earliest

        if latest_timestamp is None or chunk_latest > latest_timestamp:
            latest_timestamp = chunk_latest

    print(f"Processed chunk {chunk_number:,}: {total_rows:,} rows")

average_amount = amount_sum / amount_count

print("\nRAW DATA PROFILE")
print(f"Total rows: {total_rows:,}")
print(f"Total columns: {len(missing_counts):,}")
print(f"Earliest timestamp: {earliest_timestamp}")
print(f"Latest timestamp: {latest_timestamp}")
print(f"Minimum amount: ${minimum_amount:,.2f}")
print(f"Maximum amount: ${maximum_amount:,.2f}")
print(f"Average amount: ${average_amount:,.2f}")
print(f"Invalid amounts: {invalid_amounts:,}")
print(f"Invalid timestamps: {invalid_timestamps:,}")

print("\nMissing values:")
missing_found = missing_counts[missing_counts > 0].astype(int)
print(missing_found.to_string() if not missing_found.empty else "None")

print("\nFraud status counts:")
print(dict(fraud_counts))

print("\nFraud type counts:")
print(dict(fraud_type_counts))

print("\nTransaction type counts:")
print(dict(transaction_type_counts))

print("\nCurrency counts:")
print(dict(currency_counts))