"""Step 5.3. Exercise a new local MLflow registry without changing the saved registry."""

import hashlib
import json
import os
import shutil
import socket
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from deploy.stage import stage
from scripts.check_rollback import ROOT, evaluate, fit_head, probe, read
from src.predictor import Predictor

NAME = "ticket-router"


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf8")


def digest(folder):
    return hashlib.sha256((folder / "weights.npz").read_bytes()).hexdigest()


def main():
    os.chdir(ROOT)
    parent = ROOT / "models"
    config = read(parent / "config.json")
    if config.get("data_source") != "tickets" or len(config["labels"]) != 6:
        raise ValueError("Restore the six-queue ticket model before starting the drill.")
    source_run = config["mlflow_run_id"]
    source_digest = digest(parent)
    train = pd.read_csv("data/prepared/train.csv")
    test = pd.read_csv("data/prepared/test.csv")
    if set(train.text).intersection(test.text):
        raise ValueError("Training and evaluation texts overlap.")
    gate = yaml.safe_load((ROOT / "params.yaml").read_text())["gate"]
    baseline = read(ROOT / "metrics/baseline.json")["accuracy"]
    scratch = ROOT / "build"
    scratch.mkdir(exist_ok=True)
    lab = Path(tempfile.mkdtemp(prefix="drill-", dir=scratch))
    uri = "sqlite:///" + (lab / "registry.db").as_posix()
    os.environ.update(MLFLOW_TRACKING_URI=uri, MLFLOW_REGISTRY_URI=uri, MLFLOW_ENABLE_TELEMETRY="false",
                      MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR="false")
    import mlflow

    mlflow.set_tracking_uri(uri)
    mlflow.set_registry_uri(uri)
    client = mlflow.MlflowClient(tracking_uri=uri, registry_uri=uri)
    experiment = client.create_experiment(NAME, artifact_location=(lab / "artifacts").as_uri())
    client.create_registered_model(NAME)
    versions = []
    predictions = []
    for label in ["import-approved-export", "fine-tune-classifier"]:
        with mlflow.start_run(experiment_id=experiment, run_name=label) as run:
            run_id = run.info.run_id
            bundle = lab / label / "artifacts" / "models"
            bundle.parent.mkdir(parents=True)
            if not versions:
                bundle.mkdir()
                for name in ("config.json", "weights.npz", "featurizer.json"):
                    shutil.copyfile(parent / name, bundle / name)
            else:
                fit_head(parent, train, bundle)
                mlflow.log_params({"epochs": 1, "lr": 0.001, "seed": 42, "frozen_embeddings": True})
            cfg = read(bundle / "config.json")
            for k in ("local_run_id", "mlflow_model_uri", "registry_version"):
                cfg.pop(k, None)
            cfg.update(mlflow_run_id=run_id, parent_run_id=source_run)
            save(bundle / "config.json", cfg)
            predictor = Predictor(bundle)
            metrics, probs = evaluate(predictor, test, gate, baseline)
            predictions.append(probs.argmax(1))
            mlflow.log_params({"data_source": "tickets", "source_run": source_run, "operation": label})
            mlflow.log_metrics({k: metrics[k] for k in ("accuracy", "macro_f1")})
            mlflow.log_artifacts(str(bundle), artifact_path="export/artifacts/models")
            source = run.info.artifact_uri.rstrip("/") + "/export"
        version = client.create_model_version(NAME, source=source, run_id=run_id)
        versions.append({"version": int(version.version), "run": run_id, "operation": label,
                         "weights_sha256": digest(bundle), **metrics})

    different = np.flatnonzero(predictions[0] != predictions[1])
    if not len(different) or versions[0]["weights_sha256"] == versions[1]["weights_sha256"]:
        raise RuntimeError("The drill needs a prediction that distinguishes the two approved models.")
    # Include a test ticket where the models disagree. Keep customer text out of the report.
    cases = [(s + " " + b).strip() for _, s, b in read(ROOT / "docs/examples.json")]
    cases.append(test.text.iloc[int(different[0])])
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    phases = []
    for label, target in zip(("original", "trial", "rollback"), (versions[0], versions[1], versions[0])):
        start = time.monotonic()
        client.set_registered_model_alias(NAME, "champion", str(target["version"]))
        active = client.get_model_version_by_alias(NAME, "champion")
        if active.run_id != target["run"] or str(active.status) != "READY":
            raise RuntimeError("Unexpected alias destination.")
        deployed = stage(lab / "staged" / label) / "models"
        if digest(deployed) != target["weights_sha256"]:
            raise RuntimeError("Staged weights differ from the evaluated model.")
        predictor = Predictor(deployed)
        checks = probe(deployed, active.run_id, [(t, predictor.predict(t)) for t in cases], port, lab)
        phases.append({"phase": label, "version": int(active.version), "run_id": checks["model_run_id"],
                       "health": checks["health"], "predict": checks["predict"], "samples": len(cases),
                       "probe_queue": checks["sample_results"][-1][0], "seconds": round(time.monotonic() - start, 2)})
        print(phases[-1], flush=True)
    for field in ("run_id", "probe_queue"):
        if phases[0][field] != phases[2][field] or phases[0][field] == phases[1][field]:
            raise RuntimeError(f"Failed to verify switch and restoration of {field}.")
    if source_digest != digest(parent) or config != read(parent / "config.json"):
        raise RuntimeError("The original input changed during the drill.")
    report = {"scope": "Isolated SQLite MLflow registry and local FastAPI. No public request.",
              "original_training_run": source_run, "train_rows": len(train), "test_rows": len(test),
              "models": versions, "changed_predictions": len(different), "phases": phases, "restored": True}
    save(lab / "result.json", report)
    save(ROOT / "metrics/registry_drill.json", report)
    print("Restored the imported model. Evidence saved under metrics/registry_drill.json.")


if __name__ == "__main__":
    main()
