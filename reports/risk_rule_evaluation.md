# Fraud Risk Rule Evaluation

## Objective

This analysis compares five transaction-review rules using fraud detection, false positives, customer friction, and fraudulent value captured. A flagged legitimate transaction is treated as a manual-review case, not an automatic decline.

## Rules Evaluated

1. **Transfer only:** Flags all transfer transactions.
2. **Single-use device:** Flags customer-device combinations appearing once.
3. **Customer with 4+ devices:** Flags transactions from customers associated with at least four devices.
4. **Strict combined rule:** Flags transfers or single-use devices associated with customers using at least four devices.
5. **Broad combined rule:** Flags transfers, single-use devices, or customers using at least four devices.

## Results

| Rule | Flagged | True Positives | False Positives | Precision | Recall | False-Positive Rate | Fraud Value Captured | Value Capture |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Transfer only | 80 | 80 | 0 | 100.00% | 5.37% | 0.0000% | $2,200.45 | 5.92% |
| Single-use device | 15,321 | 1,096 | 14,225 | 7.15% | 73.56% | 1.4246% | $22,701.41 | 61.12% |
| Customer with 4+ devices | 3,563 | 471 | 3,092 | 13.22% | 31.61% | 0.3097% | $19,994.16 | 53.83% |
| Strict combined rule | 618 | 522 | 96 | 84.47% | 35.03% | 0.0096% | $21,459.53 | 57.77% |
| Broad combined rule | 18,320 | 1,099 | 17,221 | 6.00% | 73.76% | 1.7247% | $22,745.02 | 61.24% |

## Key Finding

The strict combined rule produced the strongest operational balance. It captured $21,459.53, or 57.77% of fraudulent value, while flagging only 96 legitimate transactions.

The broad combined rule captured only 3.47 percentage points more fraudulent value but generated 17,125 additional false positives. This added review volume would create substantial operational workload and unnecessary customer friction.

## Recommendation

Use the strict combined rule for high-priority manual review. Broader device-based rules may support secondary monitoring, but their low precision makes them unsuitable for automatic transaction blocking.

## Limitations

This evaluation uses synthetic data with embedded fraud patterns. Results demonstrate analytical and rule-evaluation methods but should not be treated as production-ready banking controls without validation on real transaction data.
