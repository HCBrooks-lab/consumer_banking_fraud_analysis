# Consumer Banking Fraud Risk Analysis

## Project Overview

This project analyzes 1,000,000 synthetic consumer banking transactions to identify fraud patterns, quantify financial exposure, and evaluate behavioral rules for manual transaction review.

The workflow combines data validation, Python-based transformation, SQLite analysis, and business-focused visualizations. The analysis emphasizes the operational tradeoff between detecting fraud and incorrectly flagging legitimate customers.

## Business Questions

- Which fraud types drive the greatest case volume and financial exposure?
- Do device-use patterns provide meaningful fraud-risk indicators?
- When and within which merchant categories does fraud exposure occur?
- Which review rule provides the most practical balance between fraud detection and false positives?
- How can the analytical results be translated into an operational recommendation?

## How I Approached the Analysis

- **Question:** I wanted to determine which fraud patterns created the most cases and financial exposure, whether customer and device behavior could help identify higher-risk transactions, and which rule could support manual review without flagging too many legitimate transactions.
- **Approach:** I first validated and prepared the transaction data, then used SQL and Python to compare fraud by type, transaction value, device behavior, time period, and merchant category. I also tested strict and broad review rules using precision, recall, fraudulent value captured, and false positives.
- **Reasoning:** Fraud frequency alone does not show the full operational risk because a common fraud type may create many low-value cases, while a less frequent type may produce greater financial losses. Precision shows how often reviewed transactions are actually fraudulent, recall shows how much known fraud the rule detects, and false positives show the potential workload and customer impact.
- **Validation:** I checked transaction IDs, required fields, amounts, coordinates, currencies, and fraud labels before analysis. I also reconciled record counts and fraud totals across the processed data, SQLite database, SQL results, and final KPI calculations to confirm that the reported results were consistent.
- **Conclusion and limitations:** Within this synthetic dataset, the strict rule provided the most practical starting point for manual review because it maintained high precision and limited false positives while capturing more than half of fraudulent value. The rule should not be interpreted as an automatic decline decision or a production-ready fraud control because it was developed and evaluated on the same synthetic dataset.

## Dataset

| Attribute | Description |
| --- | --- |
| Source | Mendeley Data |
| Records | 1,000,000 transactions |
| Original columns | 17 |
| Analytical columns | 26 |
| Analysis period | October 30, 2024 through October 30, 2025 |
| Unique customers | 99,996 |
| Unique merchants | 20,080 |
| Currency | USD |
| Fraud cases | 1,490 |
| Data type | Fully synthetic |

The project uses Version 2 of the [Synthetic Banking Transaction Dataset with Multi-Pattern Fraud Labels](https://doi.org/10.17632/ktbthg777x.2), published by Md Mehedi Hasan and Maria Rashid.

The dataset contains four embedded fraud patterns: card testing, geographic anomalies, account takeovers, and money-laundering rings. Because the records are synthetic, the results demonstrate an analytical workflow rather than production-ready fraud controls.

## Data Workflow

1. Inspected the raw CSV structure and column values.
2. Profiled 1,000,000 records in memory-efficient chunks.
3. Validated transaction IDs, required values, amounts, coordinates, currencies, and fraud labels.
4. Cleaned and transformed the data into a 26-column analytical dataset.
5. Converted the 167.4 MB CSV into a 68.3 MB Parquet file, reducing storage by 59.2%.
6. Loaded the processed data into an indexed SQLite database.
7. Used SQL to calculate fraud KPIs, behavioral indicators, and review-rule performance.
8. Presented the findings in a business-focused Jupyter notebook.

## Tools and Skills

- Python
- Pandas
- SQLite and SQL
- Jupyter Notebook
- Matplotlib and Seaborn
- Parquet and PyArrow
- Data Validation
- Chunk-Based Processing
- Feature Engineering
- Behavioral Segmentation
- KPI Development
- Rule Evaluation
- Data Visualization
- Business Interpretation

## Key Results

| Metric | Result |
| --- | ---: |
| Total transactions | 1,000,000 |
| Total transaction value | $38,200,372.42 |
| Fraudulent transactions | 1,490 |
| Overall fraud rate | 0.149% |
| Fraudulent transaction value | $37,143.72 |
| Largest fraud exposure | Account takeover: $18,968.78 |
| Single-use device fraud rate | 7.15% |
| Strict-rule precision | 84.47% |
| Strict-rule recall | 35.03% |
| Strict-rule value capture | 57.77% |
| Strict-rule false positives | 96 |

## Key Insights

- Card testing generated 53.69% of fraud cases but only $1,407.99 in fraudulent value.
- Account takeovers represented 14.09% of cases but produced the greatest financial exposure at $18,968.78.
- Single-use customer-device combinations had a 7.15% fraud rate, compared with approximately 0.04% for reused devices.
- Customers associated with six or more devices reached a 34.75% fraud rate, but this was a small segment containing only 32 customers.
- Weekend transactions had a slightly higher fraud rate than weekday transactions, although weekdays produced more total fraudulent value because of their greater transaction volume.
- Entertainment and fashion generated the largest fraudulent transaction values among merchant categories.

## Visual Analysis

### Fraud Frequency and Financial Exposure

![Fraud cases and fraudulent value by fraud type](images/fraud_type_volume_vs_value.png)

Card testing occurred most frequently, while account takeover created the greatest financial exposure. This comparison shows why fraud operations should evaluate both case counts and dollar value instead of relying on frequency alone.

### Device Behavior and Fraud Risk

![Fraud rates by device reuse and customer device count](images/device_behavior_fraud_rates.png)

Single-use devices and unusually high customer device counts were associated with substantially higher fraud rates. These behaviors can support risk-based review decisions, but they should not be treated as proof of fraud by themselves.

### Strict and Broad Review Rules

![Comparison of strict and broad fraud review rules](images/strict_vs_broad_rule_comparison.png)

The strict rule maintained high precision and generated only 96 false positives while capturing 57.77% of fraudulent value. The broad rule increased recall but incorrectly flagged 17,221 legitimate transactions for only a small additional increase in value capture.

## Business Recommendation

Use the strict combined rule as the starting strategy for manual transaction review. This rule routes all transfer transactions to manual review. It also routes transactions involving a single-use customer-device combination when the customer is associated with four or more devices.

Within this dataset, the approach achieved 84.47% precision and captured $21,459.53 in fraudulent transaction value while limiting legitimate transactions sent for review to 96. The broader rule captured only 3.47 percentage points more fraudulent value but created 17,125 additional false positives.

Account-takeover cases should also receive elevated review priority because they generated the greatest financial exposure despite representing a smaller share of fraud cases.

## Limitations

- The dataset is synthetic and may not reproduce the full complexity of real banking behavior.
- Fraud patterns were intentionally embedded and may appear more pronounced than they would in production data.
- All transactions are denominated in USD.
- Merchant coordinates are randomized and do not represent actual merchant locations.
- All 80 transfer transactions were labeled as fraudulent, indicating a dataset-specific pattern.
- Rule results were measured on the same data used to identify the behavioral patterns.
- Flagged transactions are interpreted as referrals for manual review, not automatic declines.
- Production use would require validation with real data, independent testing, governance review, and ongoing performance monitoring.

## Repository Structure

```text
consumer_banking_fraud_analysis/
├── images/
│   ├── device_behavior_fraud_rates.png
│   ├── fraud_case_composition.png
│   ├── fraud_type_volume_vs_value.png
│   ├── strict_vs_broad_rule_comparison.png
│   └── temporal_and_merchant_category_risk.png
├── notebooks/
│   └── 01_fraud_analysis.ipynb
├── processed_data/
│   └── .gitkeep
├── raw_data/
│   └── .gitkeep
├── reports/
│   ├── raw_data_validation.md
│   └── risk_rule_evaluation.md
├── scripts/
│   ├── 01_inspect_raw_data.py
│   ├── 02_profile_raw_data.py
│   ├── 03_validate_raw_data.py
│   ├── 04_clean_transform.py
│   └── 05_load_sqlite.py
├── sql/
│   ├── 01_database_validation.sql
│   ├── 02_fraud_kpis.sql
│   ├── 03_behavioral_risk.sql
│   ├── 04_device_behavior.sql
│   └── 05_risk_rule_evaluation.sql
├── .gitignore
├── README.md
└── requirements.txt
```

Raw and processed datasets are excluded from version control because of their size. Empty data directories are retained with `.gitkeep` files.

## Reproducing the Analysis

### 1. Clone the Repository

```bash
git clone https://github.com/HCBrooks-lab/consumer_banking_fraud_analysis.git
cd consumer_banking_fraud_analysis
```

### 2. Create and Activate the Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install the Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the Dataset

Download Version 2 from [Mendeley Data](https://doi.org/10.17632/ktbthg777x.2) and place the CSV at:

```text
raw_data/Fraud Detection Dataset.csv
```

### 5. Run the Data Pipeline

```bash
python scripts/01_inspect_raw_data.py
python scripts/02_profile_raw_data.py
python scripts/03_validate_raw_data.py
python scripts/04_clean_transform.py
python scripts/05_load_sqlite.py
```

### 6. Open the Analysis Notebook

```bash
jupyter lab notebooks/01_fraud_analysis.ipynb
```

## Project Files

- [Complete Analysis Notebook](notebooks/01_fraud_analysis.ipynb)
- [Raw Data Validation Report](reports/raw_data_validation.md)
- [Fraud Review Rule Evaluation](reports/risk_rule_evaluation.md)

## Author

**Hallene Brooks**

[GitHub Portfolio](https://github.com/HCBrooks-lab)
