# Customer Brief

## 1. Problem Statement

SupportDesk receives thousands of support tickets daily.
Manual ticket routing takes up to four hours.

## 2. Objective

Automatically classify customer support tickets
into the correct queue and provide a confidence score.

## 3. Success Metrics

- Accuracy
- Macro-F1

## 4. Constraints

- CPU-only execution
- Response time well below 50 milliseconds
- Explainable predictions
- Performance monitoring
- Model rollback support

## 5. AG News Dataset Observations

### Observation 1 - Class Distribution

The training dataset contains 120,000 articles
distributed equally across four categories.
Each category contains 30,000 samples.

### Observation 2 - Text Length

The average article length is 37.85 words.
The minimum length is 8 words.
The maximum length is 177 words.
The median length is 37 words.

### Observation 3 - Data Quality

Some articles contain HTML tags, special characters
and encoding artifacts that may require preprocessing.
