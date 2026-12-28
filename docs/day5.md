# Day 5 evidence and demo

## What remains

| Guide step | Evidence | Pending |
|---|---|---|
| 5.1 | The saved practice scripts stage a local preview. | The saved copy only supports a dry run. |
| 5.2 | GitHub deploy snapshot `318b3e9` contains the six-queue model. A local API check returned HTTP 200 for health and all six requests. | Public URL, live API, one example per queue, a phone check and the wrong predictions. |
| 5.3 | Registry movement and a separate local test with two classifiers. | Verify that the public service switches between distinct approved run IDs, then confirm restoration. |
| 5.4 and 5.5 | Both simulated windows were tested locally as the guide specifies. | Explain the four signals during the presentation. |
| 5.6 | [Runbook](runbook.md) has all seven headings. | Add the verified public address, operating procedure and real rollback record. |
| 5.7 | A timed script and three example tickets are below. | Deliver the live demonstration and submit the repository and public URLs. |

The last verified [main branch CI run](https://github.com/BhargaviKalagoni/TicketRouter/actions/runs/51882732336) covers Day 4 commit `ee19a2c`. Run CI again for the Day 5 changes and confirm a clean checkout can reproduce all five stages.

## Two different rollback checks

The MLflow registry exercise changed the alias from v2 to v1 and back to v2. Those two registered versions shared a training run. The separate local exercise below used different weights without modifying MLflow.

| Phase | Accuracy | Macro F1 | HTTP checks |
|---|---:|---:|---|
| Original ticket model | 59.27% | 57.94% | Health and six predictions passed |
| Temporary fine-tuned model | 59.15% | 57.80% | Health and six predictions passed |
| Original restored | 59.27% | 57.94% | Original ID and six results matched |

We froze the embeddings and trained the classifier for one more epoch using the 17,026 training tickets. Both models cleared the original accuracy gate. Their predicted queues differed on 41 of the 4,257 test tickets. The trial used three separate FastAPI processes on the same loopback port. The temporary model had a local run ID and was never promoted. See [local results](../metrics/local_rollback.json) and [registry rehearsal](../metrics/rollback.json).

## Drift experiment

Each simulated window had 150 requests. The reference set held 4,257 tickets. The original Evidently reports and a SciPy replay gave the same four decisions in each window.

| Signal | Normal | Shifted | Interpretation |
|---|---:|---:|---|
| Mean characters | 423.80 | 751.14 | Messages grew longer. |
| Mean words | 62.23 | 112.66 | Added text increased the word count. |
| Mean confidence | 70.3% | 78.5% | The model grew more confident. Check labels before inferring better accuracy. |
| Technical Support predictions | 55/150 | 117/150 | This team would receive a much larger share of suggestions. |
| Features flagged | 0/4 | 4/4 | Only the shifted window triggered the alert. |

The four p-values per window are stored in metrics/drift_normal.json and metrics/drift_shifted.json. The smoke test got 3/6 expected teams, including a wrong Billing suggestion at 97.18% confidence for an account update. See metrics/smoke.json.

## Three tickets for the demonstration

Use these synthetic examples. The expected queue comes from the exercise. Enter the actual live result separately when available.

| Subject | Description | Expected | Local prediction | Live result |
|---|---|---|---|---|
| Payment issue | My credit card was charged twice for my subscription. | Billing and Payments | Billing and Payments | Pending |
| Return request | I received a damaged product and want to return it. | Returns and Exchanges | Returns and Exchanges | Pending |
| Application error | The application keeps crashing whenever I open it. | Technical Support | Product Support | Pending |

The [six examples](examples.json) cover all queues. Six requests succeeded locally and three suggestions matched the expected queues. Overall evaluation accuracy uses the larger 4,257-ticket test set.

## Ten-minute presentation

| Minutes | Show |
|---|---|
| 0-1 | Explain the four-hour manual routing delay. |
| 1-2 | Show the redrawn word and bigram embedding diagram. |
| 2-3 | Explain the 0.82-point AG News gap. |
| 3-5 | Compare ticket accuracy, macro F1, returns recall and inference time. |
| 5-7 | Demonstrate double charge, damaged product and app crash. Discuss the incorrect app crash suggestion. |
| 7-9 | Show CI, the 59% gate, MLflow and the same-run rollback limitation. |
| 9-10 | Compare both drift windows and explain why fresh labels are needed. |

Local tests passed. A public URL, verification from a phone, an MLflow rollback between distinct training runs and a public presentation remain unverified.
