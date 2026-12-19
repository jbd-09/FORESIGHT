
import json
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.models import PredictionRequest, OutcomeRequest
from backend.forecast import calculate_forecast
from backend.memory import store_memory, recall_memory, reflect_memory
from backend.llm import generate_forecast_explanation


app = FastAPI(title="FORESIGHT API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "records.json"


def load_records():
    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r") as file:
        content = file.read().strip()
        return json.loads(content) if content else []


def save_records(records):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(DATA_FILE, "w") as file:
        json.dump(records, file, indent=4)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "project": "FORESIGHT"
    }


@app.post("/predict")
def predict(request: PredictionRequest):

    records = load_records()
    history = []
    memories = []
    memory_insight = None

    if request.memory_on:
        try:
            memories = recall_memory(
                f"Recall my past experiences and completed predictions "
                f"related to {request.category}, including estimates "
                "and actual durations."
            )

            memory_insight = reflect_memory(
                f"Reflect on my past completed {request.category} "
                "predictions. Identify whether I usually underestimate "
                "or overestimate task durations."
            )

        except Exception as error:
            raise HTTPException(
                status_code=502,
                detail=f"Hindsight memory operation failed: {error}"
            )

        history = [
            record for record in records
            if record.get("category") == request.category
            and record.get("actual_days") is not None
        ]

    result = calculate_forecast(
        request.estimated_days,
        history,
        request.memory_on
    )

    # Generate a natural-language explanation using Groq.
    # The LLM explains the result but never changes the estimate.
    explanation = generate_forecast_explanation(
        task=request.task,
        category=request.category,
        forecast=result,
        historical_records=history
    )

    prediction_id = str(uuid.uuid4())

    record = {
        "prediction_id": prediction_id,
        "task": request.task,
        "category": request.category,
        "estimated_days": request.estimated_days,
        "adjusted_days": result["adjusted_estimate"],
        "confidence": request.confidence,
        "actual_days": None,
        "memory_on": request.memory_on
    }

    records.append(record)
    save_records(records)

    if request.memory_on:
        try:
            store_memory(
                f"Prediction ID: {prediction_id}. "
                f"Task: {request.task}. "
                f"Category: {request.category}. "
                f"Original estimate: {request.estimated_days} days. "
                f"Adjusted estimate: {result['adjusted_estimate']} days."
            )

        except Exception as error:
            records.pop()
            save_records(records)

            raise HTTPException(
                status_code=502,
                detail=f"Hindsight retain failed: {error}"
            )

    return {
        "prediction_id": prediction_id,
        **result,
        "explanation": explanation,
        "evidence": history[-5:] if result["adjusted"] else [],
        "memories_found": len(memories),
        "memory_insight": memory_insight
    }


@app.post("/outcome")
def outcome(request: OutcomeRequest):

    records = load_records()

    for record in records:

        if record["prediction_id"] == request.prediction_id:

            if record["actual_days"] is not None:
                raise HTTPException(
                    status_code=400,
                    detail="Outcome already recorded"
                )

            record["actual_days"] = request.actual_days
            save_records(records)

            if record.get("memory_on", True):
                try:
                    store_memory(
                        f"Completed prediction ID: {request.prediction_id}. "
                        f"Task: {record['task']}. "
                        f"Category: {record['category']}. "
                        f"Original estimate: {record['estimated_days']} days. "
                        f"Actual duration: {request.actual_days} days."
                    )

                except Exception as error:
                    record["actual_days"] = None
                    save_records(records)

                    raise HTTPException(
                        status_code=502,
                        detail=f"Hindsight retain failed: {error}"
                    )

            return {
                "message": "Outcome recorded successfully",
                "record": record
            }

    raise HTTPException(
        status_code=404,
        detail="Prediction not found"
    )


@app.get("/history")
def history():
    return load_records()


@app.get("/calibration")
def calibration():

    records = load_records()

    completed = [
        record for record in records
        if record["actual_days"] is not None
    ]

    return {
        "completed_predictions": completed
    }
