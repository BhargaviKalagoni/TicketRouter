# TicketRouter Model Card

## 1. Intended Use

TicketRouter is a fastText-based text classification
model designed to route English customer support
tickets to the appropriate support department.

## 2. Data

- Dataset: Tobi-Bueck/customer-support-tickets
- Original dataset size: 61,765
- Training samples: 17,026
- Testing samples: 4,257
- Language: English
- Licence: CC BY-NC 4.0 (Non-commercial use)

### Supported Queues

1. Technical Support
2. Product Support
3. Customer Service
4. IT Support
5. Billing and Payments
6. Returns and Exchanges

## 3. Results

| Metric | Baseline | fastText |
|--------|----------|----------|
| Accuracy | 55.93% | 59.27% |
| Macro F1 | 49.79% | 57.94% |
| Latency per ticket | Not measured | 0.134 ms |

The fastText model outperformed the baseline
in both accuracy and macro F1.

### Model Configuration

- Embedding dimension: 10
- Epochs: 10
- Learning rate: 0.5
- Batch size: 32
- N-grams: 2
- Buckets: 200000
- MLflow registered version: 2
- Model alias: champion

## 4. Weakest Queue

Returns and Exchanges is the weakest queue.

- Precision: 62.5%
- Recall: 38.5%
- F1 Score: 47.6%
- Test samples: 234

Possible reasons include class imbalance,
limited training examples and overlapping
language between support categories.

## 5. Known Limitations

- Supports English language only.
- Classification is limited to six queues.
- Unseen products may cause incorrect predictions.
- Ambiguous tickets require human review.
- Minority classes have lower performance.
- An independent evaluation is recommended
  because the test set was used during tuning.

## 6. How to Retrain

1. Update the labelled training dataset.
2. Update params.yaml as required.
3. Run dvc repro to execute the pipeline.
4. Run dvc metrics show to compare results.
5. Review accuracy, macro F1 and latency.
6. Verify release gate results and MLflow
   registration before deployment.
