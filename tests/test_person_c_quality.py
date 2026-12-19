
import json
from pathlib import Path

from backend.forecast import calculate_forecast
from backend.llm import generate_forecast_explanation
from scripts.eval import load_dataset, calculate_metrics


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SEED_FILE = PROJECT_ROOT / "data" / "seed.json"


def test_seed_dataset_has_40_records():
    """Check that the generated dataset has 30 training and 10 holdout records."""
    with open(SEED_FILE, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    assert len(dataset["training"]) == 30
    assert len(dataset["holdout"]) == 10


def test_each_category_has_six_training_and_two_holdout_records():
    """Check the distribution of records across all five categories."""
    training, holdout = load_dataset()

    categories = {
        "frontend",
        "backend",
        "testing",
        "documentation",
        "data_analysis",
    }

    for category in categories:
        training_count = sum(
            record["category"] == category for record in training
        )
        holdout_count = sum(
            record["category"] == category for record in holdout
        )

        assert training_count == 6
        assert holdout_count == 2


def test_training_and_holdout_ids_are_separate():
    """Ensure holdout records are not included in training data."""
    training, holdout = load_dataset()

    training_ids = {record["prediction_id"] for record in training}
    holdout_ids = {record["prediction_id"] for record in holdout}

    assert training_ids.isdisjoint(holdout_ids)


def test_forecast_uses_category_training_history():
    """Check that sufficient historical records adjust a forecast."""
    training, _ = load_dataset()

    frontend_history = [
        record for record in training
        if record["category"] == "frontend"
    ]

    result = calculate_forecast(
        estimated_days=4,
        historical_records=frontend_history,
        memory_on=True,
    )

    assert result["adjusted"] is True
    assert result["history_count"] == 6
    assert result["adjusted_estimate"] != 4


def test_memory_off_keeps_original_estimate():
    """Check that disabling memory prevents estimate adjustment."""
    training, _ = load_dataset()

    result = calculate_forecast(
        estimated_days=5,
        historical_records=training,
        memory_on=False,
    )

    assert result["adjusted"] is False
    assert result["original_estimate"] == 5
    assert result["adjusted_estimate"] == 5


def test_evaluation_metrics_are_calculated_correctly():
    """Check MAE, RMSE, and bias using a small known example."""
    metrics = calculate_metrics(
        predictions=[2, 4],
        actuals=[3, 3],
    )

    assert metrics["mae"] == 1.0
    assert metrics["rmse"] == 1.0
    assert metrics["bias"] == 0.0


def test_llm_fallback_works_without_api_key(monkeypatch):
    """Check that an explanation is returned without a Groq API key."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    forecast = {
        "reason": "You tend to underestimate task durations."
    }

    explanation = generate_forecast_explanation(
        task="Build login page",
        category="frontend",
        forecast=forecast,
    )

    assert explanation == (
        "Forecast explanation: You tend to underestimate task durations."
    )
