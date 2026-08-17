from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "raw_data" / "Fraud Detection Dataset.csv"
REPORT_PATH = PROJECT_ROOT / "reports" / "raw_data_validation.md"
CHUNK_SIZE = 100_000

EXPECTED_CURRENCIES = {"USD"}
EXPECTED_FRAUD_LABELS = {0, 1}
EXPECTED_FRAUD_TYPES = {
    "card_testing",
    "geo_anomaly",
    "account_takeover",
    "money_laundering_ring",
}

seen_transaction_ids = set()
unique_customers = set()
unique_cards = set()
unique_devices = set()
unique_merchants = set()

duplicate_transaction_ids = 0
missing_transaction_ids = 0
invalid_amounts = 0
invalid_latitudes = 0
invalid_longitudes = 0
invalid_fraud_labels = 0
fraud_missing_type = 0
nonfraud_with_type = 0

unexpected_currencies = set()
unexpected_fraud_types = set()
total_rows = 0

for chunk_number, chunk in enumerate(
    pd.read_csv(DATA_PATH, chunksize = CHUNK_SIZE),
    start = 1,
):
    total_rows += len(chunk)

    transaction_ids = chunk["transaction_id"]
    missing_transaction_ids += transaction_ids.isna().sum()
    duplicate_transaction_ids += transaction_ids.duplicated().sum()

    current_ids = set(transaction_ids.dropna())
    duplicate_transaction_ids += len(current_ids & seen_transaction_ids)
    seen_transaction_ids.update(current_ids)

    unique_customers.update(chunk["customer_id"].dropna())
    unique_cards.update(chunk["card_id"].dropna())
    unique_devices.update(chunk["device_id"].dropna())
    unique_merchants.update(chunk["merchant_id"].dropna())

    amounts = pd.to_numeric(chunk["amount"], errors = "coerce")
    invalid_amounts += (amounts.isna() | (amounts <= 0)).sum()

    latitudes = pd.to_numeric(
        chunk["merchant_latitude"],
        errors = "coerce",
    )
    longitudes = pd.to_numeric(
        chunk["merchant_longitude"],
        errors = "coerce",
    )

    invalid_latitudes += (
        latitudes.isna() | ~latitudes.between(-90, 90)
    ).sum()
    invalid_longitudes += (
        longitudes.isna() | ~longitudes.between(-180, 180)
    ).sum()

    invalid_fraud_labels += (
        ~chunk["is_fraud"].isin(EXPECTED_FRAUD_LABELS)
    ).sum()

    fraud_missing_type += (
        (chunk["is_fraud"] == 1) & chunk["fraud_type"].isna()
    ).sum()

    nonfraud_with_type += (
        (chunk["is_fraud"] == 0) & chunk["fraud_type"].notna()
    ).sum()

    unexpected_currencies.update(
        set(chunk["currency"].dropna()) - EXPECTED_CURRENCIES
    )
    unexpected_fraud_types.update(
        set(chunk["fraud_type"].dropna()) - EXPECTED_FRAUD_TYPES
    )

    print(f"Validated chunk {chunk_number}: {total_rows:,} rows")

validation_passed = all(
    [
        duplicate_transaction_ids == 0,
        missing_transaction_ids == 0,
        invalid_amounts == 0,
        invalid_latitudes == 0,
        invalid_longitudes == 0,
        invalid_fraud_labels == 0,
        fraud_missing_type == 0,
        nonfraud_with_type == 0,
        not unexpected_currencies,
        not unexpected_fraud_types,
    ]
)

report = f"""# Raw Data Validation Report

## Dataset Coverage

- Total rows: {total_rows:,}
- Unique transaction IDs: {len(seen_transaction_ids):,}
- Unique customers: {len(unique_customers):,}
- Unique cards: {len(unique_cards):,}
- Unique devices: {len(unique_devices):,}
- Unique merchants: {len(unique_merchants):,}

## Validation Results

- Duplicate transaction IDs: {duplicate_transaction_ids:,}
- Missing transaction IDs: {missing_transaction_ids:,}
- Invalid or nonpositive amounts: {invalid_amounts:,}
- Invalid merchant latitudes: {invalid_latitudes:,}
- Invalid merchant longitudes: {invalid_longitudes:,}
- Invalid fraud labels: {invalid_fraud_labels:,}
- Fraud records missing fraud type: {fraud_missing_type:,}
- Legitimate records with fraud type: {nonfraud_with_type:,}
- Unexpected currencies: {sorted(unexpected_currencies) or "None"}
- Unexpected fraud types: {sorted(unexpected_fraud_types) or "None"}

## Overall Result

{"PASS" if validation_passed else "REVIEW REQUIRED"}
"""

REPORT_PATH.parent.mkdir(exist_ok = True)
REPORT_PATH.write_text(report, encoding = "utf-8")

print("\n" + report)
print(f"Report saved to: {REPORT_PATH}")