# Paper Card - fastText

## 1. Research Paper

Bag of Tricks for Efficient Text Classification

## 2. Authors

Joulin et al., 2016

## 3. Input and Output

Input: Text documents or news articles.
Output: Predicted class and class probabilities.

## 4. Model Architecture

1. Convert words and n-grams into embeddings.
2. Average the embedding vectors.
3. Apply a linear classification layer.
4. Apply softmax to obtain probabilities.

## 5. Training Recipe

| Parameter | Paper Value | Our Value |
|---|---|---|
| Hidden dimension | 10 | 10 |
| Epochs | 5 | 5 |
| Learning rate | 0.05, 0.1, 0.25 or 0.5 | 0.5 |
| Optimizer | SGD | SGD |
| N-grams | Unigrams and Bigrams | Same |
| Hash buckets | 10000000 | 200000 |

## 6. Reasons for Differences

- Fewer hash buckets reduce memory usage.
- Mini-batches improve training efficiency.
- The initial learning rate is fixed at 0.5.
- The learning rate decreases linearly.

## 7. Reproduction Results on AG News

| Model | Paper Accuracy | Our Accuracy | Gap (percentage points) |
|---|---|---|---|
| fastText Unigram | 91.50% | 91.45% | -0.05 |
| fastText Bigram | 92.50% | 91.68% | -0.82 |

### Baseline Model Results

- Algorithm: TF-IDF + Logistic Regression
- Accuracy: 91.91%
- Macro-F1: 91.89%

### Ablation Experiments

| Experiment | Accuracy | Training Time |
|---|---|---|
| Original Bigram | 91.68% | 61.02 sec |
| Dimension 50 | 91.59% | 416.23 sec |
| Buckets 2000000 | 92.04% | 996.27 sec |
| Learning Rate 0.1 | 91.92% | 71.93 sec |
| Epochs 10 | 91.28% | 148.33 sec |

### Key Observations

- Increasing hash buckets improved accuracy.
- Increasing embedding dimension increased training time.
- Reducing learning rate improved accuracy.
- Increasing epochs did not improve final accuracy.
- The highest observed accuracy was 92.04%.

### Reasons for Reproduction Gap

Possible reasons include fewer hash buckets,
different tokenization and mini-batch training.

### Conclusion

The original bigram model achieved 91.68% accuracy,
within 0.82 percentage points of the paper's 92.50%.

The best observed ablation result was 92.04%,
within 0.46 percentage points of the paper's result.

The reproduction target was achieved.

## 8. What the Paper Does Not Tell Us

- Performance on customer support tickets.
- Performance on individual support queues.
- Prediction latency on the customer's CPU.
- Performance on changing customer data.

## 9. Plan for Customer Data

- Collect and prepare support tickets.
- Train the fastText classifier.
- Predict the appropriate support queue.
- Evaluate accuracy and macro-F1.
- Compare against a baseline model.
- Monitor model performance.

## Day 3 - Ticket Classification Experiment

### Experiment Objective

Evaluate the effect of increasing training epochs
from 5 to 10 while keeping other settings unchanged.

### Results

| Metric | 5 Epochs | 10 Epochs |
|--------|----------|-----------|
| Accuracy | 50.93% | 59.27% |
| Macro F1 | 45.77% | 57.94% |
| Latency (ms) | 0.14913 | 0.10774 |

### Baseline Comparison

- Baseline Accuracy: 55.93%
- Baseline Macro F1: 49.79%
- FastText Accuracy: 59.27%
- FastText Macro F1: 57.94%

### Decision

Retain the 10-epoch configuration because it
improved accuracy and macro F1 while reducing
observed prediction latency.

The model also outperformed the baseline.

### Limitations

Returns and Exchanges remains the weakest queue.
Both experiments used the same test set, so an
independent evaluation is needed to confirm performance.
