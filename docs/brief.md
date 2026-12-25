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

## Day 3 - Customer Ticket Analysis

### Dataset Observations

- Training samples: 17,026
- Testing samples: 4,257
- Number of queues: 6
- Median ticket length: 61 words
- The dataset is imbalanced.
- Technical Support has the highest proportion (32.2%).
- Returns and Exchanges has the lowest proportion (5.5%).

### Which two queues will be hardest to tell apart?

Technical Support and IT Support are likely to be
difficult to distinguish because both involve software
issues, system integration, security and troubleshooting.

This hypothesis needs verification through a confusion matrix.

### Could a human do it reliably?

A human agent may also struggle to distinguish these
categories when ticket descriptions lack sufficient context.

Clear routing guidelines and additional customer information
could improve classification consistency.
