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

| Model | Paper Accuracy | Our Accuracy | Gap |
|---|---|---|---|
| fastText Unigram | 91.5% | Pending | Pending |
| fastText Bigram | 92.5% | Pending | Pending |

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
