"""Rehearse rollback between two independently evaluated ticket models on loopback."""

import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

import httpx
import numpy as np
import pandas as pd
import yaml

from src.predictor import Predictor

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate(predictor, data, gate, baseline):
    probs = predictor.predict_proba(data.text.tolist())
    idx = {name: i for i, name in enumerate(predictor.labels)}
    truth = data.label.map(idx).to_numpy(dtype=int)
    counts = np.zeros((len(idx), len(idx)), dtype=int)
    np.add.at(counts, (truth, probs.argmax(1)), 1)
    acc = float(counts.trace() / len(data))
    f1 = 2 * counts.diagonal() / (counts.sum(0) + counts.sum(1))
    passed = acc >= gate["min_accuracy"] and acc >= baseline - gate["max_gap_to_baseline"]
    if not passed:
        raise ValueError(f"Release gate rejected accuracy {acc:.5f}. No switch made.")
    return {"accuracy": acc, "macro_f1": float(f1.mean()), "passed": passed}, probs


def fit_head(parent, train, dest):
    model = Predictor(parent)
    idx = {label: i for i, label in enumerate(model.labels)}
    target = train.label.map(idx).to_numpy(dtype=int)
    # Keep the learned embedding table fixed. Update only the classifier on training rows.
    features = np.stack([model.emb[model.feat.transform_one(x)].mean(0) for x in train.text])
    order = np.random.default_rng(42).permutation(len(features))
    for start in range(0, len(order), 32):
        batch = order[start:start + 32]
        x = features[batch]
        scores = x @ model.fc_w.T + model.fc_b
        gradients = np.exp(scores - scores.max(1, keepdims=True))
        gradients /= gradients.sum(1, keepdims=True)
        gradients[np.arange(len(batch)), target[batch]] -= 1
        model.fc_w -= 0.001 * (gradients.T @ x)
        model.fc_b -= 0.001 * gradients.sum(0)
    dest.mkdir()
    np.savez(dest / "weights.npz", embedding=model.emb, fc_weight=model.fc_w, fc_bias=model.fc_b)
    (dest / "featurizer.json").write_bytes((parent / "featurizer.json").read_bytes())
    cfg = dict(model.config)
    cfg["parent_run_id"] = cfg.pop("mlflow_run_id")
    cfg.pop("mlflow_model_uri", None)
    cfg.pop("registry_version", None)
    cfg["local_run_id"] = "local-" + uuid.uuid4().hex
    (dest / "config.json").write_text(json.dumps(cfg, indent=2))
    return Predictor(dest)


def probe(path, run_id, expected, port, scratch):
    url = f"http://127.0.0.1:{port}"
    env = dict(os.environ, MODEL_DIR=str(path), PREDICTION_LOG=str(scratch / "probe.jsonl"))
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1",
                             "--port", str(port), "--no-access-log"], env=env, cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        with httpx.Client(base_url=url, trust_env=False, timeout=3) as client:
            for _ in range(100):
                if proc.poll() is not None:
                    raise RuntimeError("The isolated API did not start")
                try:
                    health = client.get("/health").raise_for_status().json()
                    break
                except httpx.ConnectError:
                    time.sleep(.12)
            else:
                raise TimeoutError("No health response")
            if health["model_run_id"] != run_id or health["status"] != "ok" or health["queues"] != 6:
                raise ValueError("Unexpected model returned by /health")
            answers = []
            for text, result in expected:
                actual = client.post("/predict", json={"body": text}).raise_for_status().json()
                if actual["model_run_id"] != run_id or actual["top_k"] != result["top_k"]:
                    raise ValueError("Unexpected result from /predict")
                answers.append([actual["queue"], actual["confidence"]])
            return {"model_run_id": run_id, "health": 200, "predict": 200, "sample_results": answers}
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def main():
    parent = ROOT / "models"
    train = pd.read_csv(ROOT / "data/prepared/train.csv")
    test = pd.read_csv(ROOT / "data/prepared/test.csv")
    gate = yaml.safe_load((ROOT / "params.yaml").read_text())["gate"]
    baseline = read(ROOT / "metrics/baseline.json")["accuracy"]
    original = Predictor(parent)
    if original.config["data_source"] != "tickets" or len(original.labels) != 6:
        raise ValueError("Restore the six-queue tickets model first.")
    if set(train.text).intersection(test.text):
        raise ValueError("The test split overlaps training.")
    cases = [f"{s} {b}".strip() for _, s, b in read(ROOT / "docs/examples.json")]
    with tempfile.TemporaryDirectory() as td:
        scratch = Path(td)
        other = scratch / "candidate"
        candidate = fit_head(parent, train, other)
        a, pa = evaluate(original, test, gate, baseline)
        b, pb = evaluate(candidate, test, gate, baseline)
        print("Gate checks", a, b, flush=True)
        changed = int(np.count_nonzero(pa.argmax(1) != pb.argmax(1)))
        if np.allclose(pa, pb):
            raise ValueError("The models produce indistinguishable scores.")
        models = {"original": (parent, original, original.config["mlflow_run_id"]),
                  "candidate": (other, candidate, candidate.config["local_run_id"])}
        fingerprints = {k: hashlib.sha256(m.fc_w.tobytes() + m.fc_b.tobytes()).hexdigest()
                        for k, (_, m, _) in models.items()}
        if len(set(fingerprints.values())) != 2:
            raise ValueError("Classifier weights must differ.")
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        phases = []
        for phase in ("original", "candidate", "original"):
            path, model, run = models[phase]
            samples = [(text, model.predict(text)) for text in cases]
            check = probe(path, run, samples, port, scratch)
            phases.append(check)
            print(phase, check["model_run_id"], "OK", flush=True)
        if phases[0] != phases[2] or phases[0]["model_run_id"] == phases[1]["model_run_id"]:
            raise ValueError("Restoration did not pass")
        report = {"scope": "Temporary local FastAPI processes. MLflow registry unchanged.",
                  "training": "One epoch, frozen embeddings, SGD on classifier, batch 32, lr 0.001, seed 42",
                  "train": len(train), "test": len(test), "baseline": baseline,
                  "gate": {k: v for k, v in gate.items() if k != "register"},
                  "original": a, "candidate": b, "classifier_sha256": fingerprints,
                  "changed_top1": changed, "phases": phases, "restored": True}
        (ROOT / "metrics/local_rollback.json").write_text(json.dumps(report, indent=2) + "\n")
        print("Different top predictions", changed, "out of", len(test))


if __name__ == "__main__":
    main()
