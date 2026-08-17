from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "raw_data" / "Fraud Detection Dataset.csv"

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset was not found: {DATA_PATH}")

preview = pd.read_csv(DATA_PATH, nrows = 5)
file_size_mb = DATA_PATH.stat().st_size / (1024 ** 2)

print(f"Dataset: {DATA_PATH.name}")
print(f"File size: {file_size_mb:,.1f} MB")
print(f"Column count: {len(preview.columns)}")

print("\nColumn names:")
for position, column in enumerate(preview.columns, start = 1):
    print(f"{position: > 2}. {column}")

print("\nFirst five records:")
print(preview.to_string(index = False))

