
import os

import mlflow


def setup_mlflow():

    mlflow.set_tracking_uri(
        os.getenv(
            "MLFLOW_TRACKING_URI",
            "sqlite:///mlflow.db"
        )
    )

    mlflow.set_experiment("ticket-router")
