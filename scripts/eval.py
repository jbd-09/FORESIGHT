
import json
import sys
from pathlib import Path

# Find the project root so backend modules can be imported.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.forecast import calculate_forecast


DATA_FILE = PROJECT_ROOT / "data" / "seed.json"
RESULT_FILE = PROJECT_ROOT / "data" / "eval_results.json"


def load_dataset():
    """Load and validate the training and holdout records."""
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}. "
            "Run scripts/seed_generator.py first."
        )

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    training = dataset.get("training", [])
    holdout = dataset.get("holdout", [])

    if not training or not holdout:
        raise ValueError("Training and holdout records must not be empty.")

    # Check that training and holdout IDs are separate.
    training_ids = {record["prediction_id"] for record in training}
    holdout_ids = {record["prediction_id"] for record in holdout}

    if training_ids.intersection(holdout_ids):
        raise ValueError("Training and holdout records must have separate IDs.")

    # Every record must have valid numerical values.
    for record in training + holdout:
        if record["estimated_days"] <= 0 or record["actual_days"] <= 0:
            raise ValueError(
                f"Invalid duration in record: {record['prediction_id']}"
            )

    return training, holdout


def calculate_metrics(predictions, actuals):
    """Calculate MAE, RMSE, and signed prediction bias."""
    errors = [
        predicted - actual
        for predicted, actual in zip(predictions, actuals)
    ]

    mae = sum(abs(error) for error in errors) / len(errors)

    rmse = (
        sum(error ** 2 for error in errors) / len(errors)
    ) ** 0.5

    bias = sum(errors) / len(errors)

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "bias": round(bias, 4),
    }


def evaluate():
    """Compare original and memory-adjusted estimates on holdout data."""
    training, holdout = load_dataset()

    original_predictions = []
    adjusted_predictions = []
    actual_values = []
    case_results = []

    for test_record in holdout:
        category = test_record["category"]

        # Use only training records from the same category.
        category_history = [
            record
            for record in training
            if record["category"] == category
        ]

        forecast = calculate_forecast(
            estimated_days=test_record["estimated_days"],
            historical_records=category_history,
            memory_on=True,
        )

        original = test_record["estimated_days"]
        adjusted = forecast["adjusted_estimate"]
        actual = test_record["actual_days"]

        original_predictions.append(original)
        adjusted_predictions.append(adjusted)
        actual_values.append(actual)

        case_results.append({
            "prediction_id": test_record["prediction_id"],
            "task": test_record["task"],
            "category": category,
            "original_estimate": original,
            "adjusted_estimate": adjusted,
            "actual_days": actual,
            "history_count": forecast["history_count"],
            "adjusted": forecast["adjusted"],
        })

    original_metrics = calculate_metrics(
        original_predictions,
        actual_values,
    )

    adjusted_metrics = calculate_metrics(
        adjusted_predictions,
        actual_values,
    )

    original_mae = original_metrics["mae"]
    adjusted_mae = adjusted_metrics["mae"]

    if original_mae > 0:
        improvement = (
            (original_mae - adjusted_mae) / original_mae
        ) * 100
    else:
        improvement = 0.0

    results = {
        "dataset_summary": {
            "training_records": len(training),
            "holdout_records": len(holdout),
            "total_records": len(training) + len(holdout),
            "categories": sorted({
                record["category"] for record in training
            }),
        },
        "original_estimate_metrics": original_metrics,
        "adjusted_estimate_metrics": adjusted_metrics,
        "mae_improvement_percentage": round(improvement, 2),
        "holdout_results": case_results,
    }

    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(RESULT_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("Evaluation completed successfully!")
    print(f"Training records: {len(training)}")
    print(f"Holdout records: {len(holdout)}")
    print()
    print("Original estimate metrics:")
    print(original_metrics)
    print()
    print("Memory-adjusted estimate metrics:")
    print(adjusted_metrics)
    print()
    print(f"MAE improvement: {improvement:.2f}%")
    print(f"Results saved to: {RESULT_FILE}")


if __name__ == "__main__":
    evaluate()
