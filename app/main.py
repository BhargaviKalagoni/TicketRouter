import json
import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field

from src.predictor import Predictor

MODEL_DIR = os.getenv("MODEL_DIR", "models")

LOG_PATH = Path(
    os.getenv("PREDICTION_LOG", "logs/predictions.jsonl")
)

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("ticketrouter")

app = FastAPI(
    title="TicketRouter",
    version="1.0.0",
    description="AI-based customer support ticket routing system"
)

predictor = Predictor(MODEL_DIR)


def served_run_id():
    return predictor.config.get("local_run_id") or predictor.config["mlflow_run_id"]


class Ticket(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    subject: str = Field("", max_length=300)
    body: str = Field(..., min_length=3, max_length=10000)


class Prediction(BaseModel):
    queue: str
    confidence: float
    top_k: list[dict]
    latency_ms: float
    model_run_id: str


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_run_id": served_run_id(),
        "queues": len(predictor.labels)
    }


@app.post("/predict", response_model=Prediction)
def predict(ticket: Ticket):

    start = time.perf_counter()

    text = f"{ticket.subject} {ticket.body}".strip()

    result = predictor.predict(text)

    latency = round(
        (time.perf_counter() - start) * 1000, 2
    )

    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "text_length": len(text),
        "word_count": len(text.split()),
        "queue": result["queue"],
        "confidence": result["confidence"],
        "latency_ms": latency
    }

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with LOG_PATH.open("a") as f:
        f.write(json.dumps(record) + "\n")

    log.info(json.dumps(record))

    return {
        **result,
        "latency_ms": latency,
        "model_run_id": served_run_id()
    }


@app.get("/legacy", response_class=HTMLResponse)
def home():
    return r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TicketRouter</title>

<style>
* {
    box-sizing: border-box;
}

body {
    font-family: Arial, sans-serif;
    background: #eef3fa;
    color: #172b4d;
    margin: 0;
    padding: 40px 16px;
}

.container {
    max-width: 650px;
    margin: auto;
    background: white;
    padding: 32px;
    border-radius: 18px;
    box-shadow: 0 8px 30px #193b6515;
}

h1 {
    color: #1849a9;
    margin-bottom: 8px;
}

p {
    color: #52647a;
}

label {
    display: block;
    margin-top: 22px;
    font-weight: bold;
}

input, textarea {
    width: 100%;
    padding: 14px;
    margin-top: 8px;
    border: 1px solid #c7d3e3;
    border-radius: 8px;
    font: inherit;
}

button {
    background: #2056c9;
    color: white;
    width: 100%;
    padding: 15px;
    margin-top: 20px;
    border: none;
    border-radius: 8px;
    font-size: 16px;
    cursor: pointer;
}

button:hover {
    background: #153e98;
}

button:disabled {
    opacity: 0.6;
}

#result {
    margin-top: 22px;
    padding: 18px;
    background: #edf8f3;
    border-radius: 10px;
    white-space: pre-wrap;
    line-height: 1.8;
}

a {
    color: #1849a9;
}
</style>
</head>

<body>
<main class="container">

<h1>TicketRouter</h1>
<p>AI-powered customer support ticket classification</p>

<form id="ticketForm">

<label for="subject">Ticket Subject</label>
<input id="subject" maxlength="300"
       placeholder="Enter ticket subject">

<label for="body">Ticket Description</label>
<textarea id="body" rows="6" required
          minlength="3" maxlength="10000"
          placeholder="Describe your issue"></textarea>

<button id="routeButton" type="submit">
Route Ticket
</button>

</form>

<div id="result" role="status" hidden></div>

<p>
<a href="docs">API Documentation</a> |
<a href="health">System Health</a>
</p>

</main>

<script>
const form = document.getElementById("ticketForm");

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    const button = document.getElementById("routeButton");
    const output = document.getElementById("result");

    const subject = document.getElementById("subject").value;
    const body = document.getElementById("body").value.trim();

    output.hidden = false;

    if (body.length < 3) {
        output.textContent = "Please enter a valid description.";
        return;
    }

    button.disabled = true;
    output.textContent = "Predicting department...";

    try {
        const response = await fetch("predict", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({subject, body})
        });

        if (!response.ok) {
            throw new Error("Prediction failed. Check your input.");
        }

        const data = await response.json();

        let message =
            "Department: " + data.queue +
            "\nConfidence: " +
            (data.confidence * 100).toFixed(2) + "%" +
            "\nPrediction time: " + data.latency_ms + " ms" +
            "\n\nTop 3 Predictions:\n";

        data.top_k.forEach((item, index) => {
            message += (index + 1) + ". " +
                item.queue + " - " +
                (item.score * 100).toFixed(2) + "%\n";
        });

        output.textContent = message;

    } catch (error) {
        output.textContent = error.message;
    } finally {
        button.disabled = false;
    }
});
</script>

</body>
</html>
"""


# Full-stack ticket management
from app.database import init_db
from app.tickets import configure_routes

init_db()

app.include_router(
    configure_routes(predictor, served_run_id())
)


from app.dashboard import router as dashboard_router

app.include_router(dashboard_router)


from app.ticket_management import router as management_router

app.include_router(management_router)


# React frontend integration

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import HTTPException

FRONTEND_DIST = (
    Path(__file__).resolve().parents[1]
    / "frontend"
    / "dist"
)

if FRONTEND_DIST.is_dir():

    app.mount(
        "/assets",
        StaticFiles(directory=FRONTEND_DIST / "assets"),
        name="frontend-assets"
    )

@app.get("/", include_in_schema=False)
@app.get("/dashboard", include_in_schema=False)
@app.get("/tickets", include_in_schema=False)
def react_frontend():

    index_file = FRONTEND_DIST / "index.html"

    if not index_file.is_file():
        raise HTTPException(
            status_code=503,
            detail="Frontend build unavailable"
        )

    return FileResponse(index_file)
