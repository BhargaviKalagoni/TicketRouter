"""Prepare the champion model and serving files."""

import shutil
from pathlib import Path

SERVE_SRC = [
    "__init__.py",
    "features.py",
    "predictor.py"
]


def stage(dest: Path, alias: str = "champion") -> Path:
    import os

    local_model_dir = os.getenv("TICKETROUTER_LOCAL_MODEL_DIR")

    if local_model_dir:
        model_dir = Path(local_model_dir)
        print("Using local model files:", model_dir)

    else:
        import mlflow
        from src.tracking import setup_mlflow

        setup_mlflow()

        local = Path(
            mlflow.artifacts.download_artifacts(
                artifact_uri=f"models:/ticket-router@{alias}"
            )
        )

        model_dir = local / "artifacts" / "models"

    if not (model_dir / "weights.npz").is_file():
        raise FileNotFoundError("Champion model files missing")

    (dest / "src").mkdir(parents=True, exist_ok=True)

    shutil.copytree(
        model_dir,
        dest / "models",
        dirs_exist_ok=True
    )

    for f in SERVE_SRC:
        shutil.copy(
            Path("src") / f,
            dest / "src" / f
        )

    shutil.copytree(
        "app",
        dest / "app",
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__")
    )

    for f in ["Dockerfile", "requirements-serve.txt"]:
        shutil.copy(f, dest / f)

    shutil.copytree(
        "frontend",
        dest / "frontend",
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(
            "node_modules",
            "dist",
            ".env",
            ".env.*"
        )
    )

    shutil.copy(".dockerignore", dest / ".dockerignore")

    print("React frontend staged successfully")

    print("Champion model staged successfully")
    print("Deployment folder:", dest)

    return dest
