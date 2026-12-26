import json
from pathlib import Path

import numpy as np
import pytest
import torch
from fastapi.testclient import TestClient

from app.main import app, predictor
from src.model import FastText, collate

client = TestClient(app)


# Test 1: Health check
def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


# Test 2: Prediction and logging
def test_predict_returns_known_queue(tmp_path, monkeypatch):

    monkeypatch.setattr(
        "app.main.LOG_PATH",
        tmp_path / "p.jsonl"
    )

    response = client.post(
        "/predict",
        json={
            "subject": "Refund",
            "body": "I was charged twice for my subscription"
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["queue"] in predictor.labels
    assert 0 <= body["confidence"] <= 1
    assert len(body["top_k"]) == 3
    assert (tmp_path / "p.jsonl").exists()


# Tests 3, 4 and 5: Invalid inputs
@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"body": ""},
        {"body": "x" * 20000}
    ]
)
def test_predict_rejects_bad_input(payload):

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


# Test 6: Billing prediction
def test_billing_ticket_routes_to_billing():

    result = predictor.predict(
        "my credit card was charged twice, please refund the payment"
    )

    assert "Billing" in result["queue"]


# Test 7: NumPy and PyTorch comparison
def test_numpy_matches_pytorch():

    cfg = json.loads(
        Path("models/config.json").read_text()
    )

    model = FastText(
        cfg["num_embeddings"],
        cfg["dim"],
        len(cfg["labels"])
    )

    model.load_state_dict(
        torch.load(
            "models/model.pt",
            map_location="cpu",
            weights_only=True
        )
    )

    model.eval()

    texts = [
        "refund my double charge",
        "vpn keeps disconnecting",
        "pricing for 200 users",
        "zzz"
    ]

    with torch.no_grad():

        ids = [
            predictor.feat.transform_one(t)
            for t in texts
        ]

        expected = torch.softmax(
            model(*collate(ids)), dim=1
        ).numpy()

    assert np.allclose(
        predictor.predict_proba(texts),
        expected,
        atol=1e-5
    )


# Test 8: Product return
def test_product_return():

    result = predictor.predict(
        "I want to return my product. Please send me a return label."
    )

    assert result["queue"] in {
        "Returns",
        "Returns and Exchanges"
    }


# Test 9: Product exchange
def test_product_exchange():

    result = predictor.predict(
        "I received the wrong size and want to exchange the item."
    )

    assert result["queue"] in {
        "Returns",
        "Returns and Exchanges"
    }
