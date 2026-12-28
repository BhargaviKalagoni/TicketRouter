import argparse
import os
from pathlib import Path

from deploy.stage import stage

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "build" / "preview"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--alias", default="champion")
    parser.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()

    if not args.dry_run:
        parser.error("Use --dry-run for local verification")

    os.chdir(ROOT)

    print("Starting Dry Run...")

    stage(DEST, args.alias)

    required_files = [
        "Dockerfile",
        "requirements-serve.txt",
        "app/main.py",
        "src/features.py",
        "src/predictor.py",
        "models/config.json",
        "models/featurizer.json",
        "models/weights.npz"
    ]

    for file in required_files:
        if not (DEST / file).exists():
            raise FileNotFoundError(file)
        print("Verified:", file)

    print("Dry run completed successfully")
    print("Nothing pushed.")


if __name__ == "__main__":
    main()
