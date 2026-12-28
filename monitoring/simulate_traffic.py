"""Generate normal and drifted ticket traffic."""

import argparse
import random
from pathlib import Path
from urllib.parse import urlsplit

import httpx
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

OFF_TOPIC = [
    "Our warehouse scanners stopped reading barcodes after the firmware update.",
    "Die Rechnung für den letzten Monat ist doppelt abgebucht worden, bitte prüfen.",
    "We need a compliance certificate for the audit before the end of the quarter."
]


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--url",
        default="http://127.0.0.1:8000"
    )

    parser.add_argument(
        "--n",
        type=int,
        default=200
    )

    parser.add_argument(
        "--drift",
        action="store_true"
    )

    args = parser.parse_args()

    if urlsplit(args.url).hostname not in {"localhost", "127.0.0.1", "::1"}:
        parser.error("This demonstration only sends tickets to loopback.")
    rng = random.Random(0)

    texts = pd.read_csv(
        ROOT / "data/prepared/test.csv"
    )["text"].dropna().tolist()

    with httpx.Client(
        base_url=args.url,
        trust_env=False,
        timeout=10
    ) as client:

        for _ in range(args.n):

            body = rng.choice(texts)

            if args.drift:
                body = " ".join(
                    rng.choice(OFF_TOPIC)
                    for _ in range(rng.randint(3, 6))
                ) + " " + body

            response = client.post(
                "/predict",
                json={
                    "subject": "",
                    "body": body
                }
            )

            response.raise_for_status()

    traffic_type = "drifted" if args.drift else "normal"

    print(f"Sent {args.n} {traffic_type} tickets successfully")


if __name__ == "__main__":
    main()
