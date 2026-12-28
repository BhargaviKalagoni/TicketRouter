# TicketRouter

An English ticket classifier suggests three support teams for an agent to review. A FastAPI app serves the fastText model trained with PyTorch and exported to NumPy. The agent decides where the ticket goes.

## Day 5 progress

The [Day 5 notes](docs/day5.md) separate local checks from the remaining live checks. The [runbook](docs/runbook.md) covers local operation. See [viva practice](docs/viva.md) for questions in English with Telugu explanations.

The practice scripts in `deploy/` only prepare a local preview. The original MLflow database and matching artifacts are needed to resolve the registered champion. No public URL has been verified.

## Local demonstration

With Python 3.12 and the approved model files restored to the models directory, run the following from the project root.

```sh
python -m pip install -r requirements-serve.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [the local form](http://127.0.0.1:8000/) or [health](http://127.0.0.1:8000/health). No verified public URL is available. For training, install requirements.txt and run the five DVC stages with `dvc repro`.

## Evaluation

AG News bigram accuracy was 91.68% versus the paper's 92.50%. The 0.82 point gap may reflect tokenization, hashing and mini-batches. Increasing hash buckets brought accuracy to 92.04%.

| Ticket model | Accuracy | Macro F1 |
|---|---:|---:|
| TF-IDF + logistic regression | 55.93% | 49.79% |
| fastText, 5 epochs | 50.93% | 45.77% |
| fastText, 10 epochs | 59.27% | 57.94% |

The selected model got 2,523 of 4,257 right. Returns and Exchanges had 47.6% F1 and 38.5% recall. Batch inference averaged 0.134 ms per ticket in Colab. The test set informed tuning, so independent evaluation remains important.

See the [brief](docs/brief.md), [paper comparison](docs/paper_card.md), [model card](docs/model_card.md), [runbook](docs/runbook.md) and [Day 5 evidence](docs/day5.md).


## Local rollback verification

To verify an actual MLflow alias change, use `python -m scripts.rehearse_registry` from the repository root after installing requirements.txt and restoring the approved model and prepared data. Each invocation creates a fresh SQLite registry under build. The [drill record](metrics/registry_drill.json) confirms that the original ID and prediction returned after a model change. See [demo notes](docs/demo_script.md) for a timed rehearsal.

With the approved ticket model in models, both prepared CSVs in data/prepared and the project dependencies installed, run `python -m scripts.check_rollback`. This trains a temporary alternative and checks the existing accuracy gate. It then verifies the original, candidate and restored original through the API using a loopback port. Neither the original files nor the MLflow registry are overwritten. The [evidence](metrics/local_rollback.json) records 41 changed queue predictions, two distinct weight digests and a successful local restoration.
