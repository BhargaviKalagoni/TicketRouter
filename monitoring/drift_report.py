from argparse import ArgumentParser
from pathlib import Path

import pandas as pd

from src.predictor import Predictor

ROOT = Path(__file__).resolve().parents[1]

COLS = [
    "text_length",
    "word_count",
    "confidence",
    "queue"
]


def reference_frame():

    test = pd.read_csv(
        ROOT / "data/prepared/test.csv"
    )

    texts = test["text"].dropna().str.strip().reset_index(drop=True)

    model = Predictor(ROOT / "models")

    probs = model.predict_proba(texts.tolist())

    return pd.DataFrame({
        "text_length": texts.str.len(),
        "word_count": texts.str.split().str.len(),
        "confidence": probs.max(axis=1).astype(float).round(4),
        "queue": [
            model.labels[i]
            for i in probs.argmax(axis=1)
        ]
    })


def main():

    parser = ArgumentParser()

    parser.add_argument(
        "--log",
        default="logs/predictions.jsonl"
    )

    parser.add_argument("--tail", type=int, default=0)

    parser.add_argument(
        "--fail-on-drift",
        action="store_true"
    )

    args = parser.parse_args()

    log = ROOT / args.log

    if not log.is_file() or not log.stat().st_size:
        raise SystemExit("Generate ticket traffic first.")

    current = pd.read_json(log, lines=True)[COLS]

    if args.tail:
        current = current.tail(args.tail)

    reference = reference_frame()

    try:
        from evidently import Report
        from evidently.presets import DataDriftPreset
    except ModuleNotFoundError as missing:
        if missing.name != "evidently":
            raise
        from monitoring.local_stats import compare

        count = compare(reference, current, ROOT / "reports")
        if args.fail_on_drift and count >= 2:
            raise SystemExit(1)
        return

    preset = DataDriftPreset(
        columns=COLS,
        num_method="ks",
        cat_method="chisquare",
        threshold=0.05,
        drift_share=0.5
    )

    snapshot = Report([preset]).run(
        current_data=current,
        reference_data=reference
    )

    output = ROOT / "reports/drift.html"

    output.parent.mkdir(exist_ok=True)

    snapshot.save_html(str(output))

    print("Current predictions:", len(current))
    print("Reference rows:", len(reference))

    share = None

    for metric in snapshot.dict()["metrics"]:

        name = metric["metric_name"]
        value = metric["value"]

        if name.startswith("DriftedColumnsCount"):

            share = value["share"]

            print(
                "Drifted columns:",
                int(value["count"]),
                "of",
                len(COLS)
            )

        elif name.startswith("ValueDrift"):

            col = name.split("column=")[-1].split(",")[0].rstrip(")")

            result = (
                "DRIFT" if value < 0.05
                else "No drift detected"
            )

            print(f"{col}: p={value:.4g} | {result}")

    print("Report saved:", output)

    if args.fail_on_drift:
        if share is None:
            raise SystemExit("Drift summary missing")
        if share >= 0.5:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
