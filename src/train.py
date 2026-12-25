
import json
import random
import time
import math
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
import torch
import yaml

from torch import nn

from src.features import Featurizer
from src.model import FastText, collate
from src.tracking import setup_mlflow
from src.mlflow_model import TicketRouterModel


MODEL_DIR = Path("models")


def batches(xs, ys, size, shuffle, rng):

    idx = list(range(len(xs)))

    if shuffle:
        rng.shuffle(idx)

    for i in range(0, len(idx), size):

        chunk = idx[i:i + size]

        yield (
            [xs[j] for j in chunk],
            torch.tensor(
                [ys[j] for j in chunk],
                dtype=torch.long
            )
        )


@torch.no_grad()
def accuracy(model, xs, ys, size=512):

    model.eval()

    correct = 0

    for bx, by in batches(
        xs, ys, size, False, None
    ):

        output = model(*collate(bx))

        predicted = output.argmax(1)

        correct += (predicted == by).sum().item()

    return correct / len(xs)


def main():

    with open("params.yaml") as file:
        params = yaml.safe_load(file)

    fp = params["features"]
    tp = params["train"]

    random.seed(tp["seed"])
    np.random.seed(tp["seed"])
    torch.manual_seed(tp["seed"])

    rng = random.Random(tp["seed"])

    train = pd.read_csv("data/prepared/train.csv")
    test = pd.read_csv("data/prepared/test.csv")

    labels = sorted(train["label"].unique())

    lab2id = {
        lab: i for i, lab in enumerate(labels)
    }

    feat = Featurizer.fit(
        train["text"],
        fp["ngrams"],
        fp["min_count"],
        fp["buckets"]
    )

    xtr = [
        feat.transform_one(t)
        for t in train["text"]
    ]

    xte = [
        feat.transform_one(t)
        for t in test["text"]
    ]

    ytr = [
        lab2id[lab]
        for lab in train["label"]
    ]

    yte = [
        lab2id.get(lab, -1)
        for lab in test["label"]
    ]

    model = FastText(
        feat.num_embeddings,
        tp["dim"],
        len(labels)
    )

    opt = torch.optim.SGD(
        model.parameters(),
        lr=tp["lr"]
    )

    total_steps = tp["epochs"] * math.ceil(
        len(xtr) / tp["batch_size"]
    )

    sched = torch.optim.lr_scheduler.LambdaLR(
        opt,
        lambda s: max(
            0.0, 1 - s / total_steps
        )
    )

    loss_fn = nn.CrossEntropyLoss(
        reduction="sum"
    )

    setup_mlflow()

    with mlflow.start_run(
        run_name=f"fasttext-h{tp['dim']}-ng{fp['ngrams']}"
    ) as run:

        mlflow.log_params({
            **{f"feat_{k}": v for k, v in fp.items()},
            **tp,
            "data_source": params["data"]["source"],
            "vocab_size": len(feat.vocab),
            "num_classes": len(labels),
            "n_train": len(xtr)
        })

        t0 = time.time()

        for epoch in range(tp["epochs"]):

            model.train()

            total = 0.0

            for bx, by in batches(
                xtr, ytr, tp["batch_size"], True, rng
            ):

                opt.zero_grad()

                output = model(*collate(bx))

                loss = loss_fn(output, by)

                loss.backward()

                opt.step()

                sched.step()

                total += loss.item()

            test_acc = accuracy(model, xte, yte)

            mlflow.log_metrics({
                "train_loss": total / len(xtr),
                "test_accuracy": test_acc
            }, step=epoch)

            print(
                f"Epoch {epoch + 1}: "
                f"loss={total / len(xtr):.4f} "
                f"test_acc={test_acc:.4f}",
                flush=True
            )

        mlflow.log_metric(
            "train_seconds",
            time.time() - t0
        )

        MODEL_DIR.mkdir(exist_ok=True)

        torch.save(
            model.state_dict(),
            MODEL_DIR / "model.pt"
        )

        np.savez(
            MODEL_DIR / "weights.npz",
            embedding=model.embedding.weight.detach().numpy(),
            fc_weight=model.fc.weight.detach().numpy(),
            fc_bias=model.fc.bias.detach().numpy()
        )

        feat.save(
            MODEL_DIR / "featurizer.json"
        )

        config = {
            "labels": labels,
            "dim": tp["dim"],
            "num_embeddings": feat.num_embeddings,
            "mlflow_run_id": run.info.run_id,
            "data_source": params["data"]["source"]
        }

        with open(MODEL_DIR / "config.json", "w") as f:
            json.dump(config, f, indent=2)

        info = mlflow.pyfunc.log_model(
            name="model",
            python_model=TicketRouterModel(),
            artifacts={"model_dir": str(MODEL_DIR)},
            code_paths=["src"],
            pip_requirements=["numpy", "pandas"]
        )

        config["mlflow_model_uri"] = info.model_uri

        with open(MODEL_DIR / "config.json", "w") as f:
            json.dump(config, f, indent=2)

        print("Model saved successfully")

        print("MLflow Run ID:", run.info.run_id)


if __name__ == "__main__":
    main()
