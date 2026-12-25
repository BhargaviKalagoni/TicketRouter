
import json
from pathlib import Path

import numpy as np

from src.features import Featurizer


class Predictor:

    def __init__(self, model_dir="models"):

        d = Path(model_dir)

        with open(d / "config.json") as f:
            self.config = json.load(f)

        self.labels = self.config["labels"]

        self.feat = Featurizer.load(
            d / "featurizer.json"
        )

        with np.load(d / "weights.npz") as w:

            self.emb = w["embedding"]

            self.fc_w = w["fc_weight"]

            self.fc_b = w["fc_bias"]

    def predict_proba(self, texts):

        hidden = np.stack([
            self.emb[
                self.feat.transform_one(t)
            ].mean(axis=0)
            for t in texts
        ])

        logits = hidden @ self.fc_w.T + self.fc_b

        logits -= logits.max(
            axis=1,
            keepdims=True
        )

        e = np.exp(logits)

        return e / e.sum(
            axis=1,
            keepdims=True
        )

    def predict(self, text, k=3):

        probs = self.predict_proba([text])[0]

        top = np.argsort(-probs)[
            :min(k, len(self.labels))
        ]

        ranked = [
            {
                "queue": self.labels[i],
                "score": round(float(probs[i]), 4)
            }
            for i in top
        ]

        return {
            "queue": ranked[0]["queue"],
            "confidence": ranked[0]["score"],
            "top_k": ranked
        }
