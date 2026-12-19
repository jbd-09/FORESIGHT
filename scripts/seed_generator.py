
import json
from pathlib import Path


# Six completed training examples per category.
# Each tuple contains: task, estimated_days, actual_days, confidence.

TRAINING_CASES = {
    "frontend": [
        ("Build login page", 3, 4, 85),
        ("Create dashboard UI", 5, 6, 80),
        ("Implement navigation", 2, 2.5, 90),
        ("Build profile page", 4, 5, 75),
        ("Add responsive styling", 3, 3.5, 85),
        ("Integrate frontend forms", 4, 5, 80),
    ],
    "backend": [
        ("Create authentication API", 5, 4, 85),
        ("Build prediction endpoint", 4, 3.5, 80),
        ("Implement database operations", 6, 5, 75),
        ("Add input validation", 2, 2, 90),
        ("Integrate external API", 5, 6, 70),
        ("Implement error handling", 3, 2.5, 85),
    ],
    "testing": [
        ("Write unit tests", 3, 4, 80),
        ("Perform API testing", 4, 5, 75),
        ("Test authentication flow", 2, 2.5, 85),
        ("Perform integration testing", 5, 6, 70),
        ("Fix failing test cases", 3, 4, 80),
        ("Perform regression testing", 4, 5, 75),
    ],
    "documentation": [
        ("Write project README", 2, 2.5, 90),
        ("Prepare API documentation", 3, 4, 80),
        ("Write setup instructions", 2, 2, 85),
        ("Document database design", 3, 3.5, 75),
        ("Prepare technical report", 5, 6, 70),
        ("Update user guide", 2, 3, 80),
    ],
    "data_analysis": [
        ("Clean project dataset", 3, 4, 80),
        ("Analyze historical records", 4, 5, 75),
        ("Calculate evaluation metrics", 2, 2.5, 85),
        ("Generate data visualizations", 3, 4, 80),
        ("Prepare analysis report", 4, 5, 75),
        ("Validate dataset quality", 2, 3, 85),
    ],
}


# Two separate holdout examples per category.
# These records are reserved for evaluation, not training.

HOLDOUT_CASES = {
    "frontend": [
        ("Build settings page", 4, 5, 80),
        ("Improve mobile layout", 3, 4, 85),
    ],
    "backend": [
        ("Add reporting endpoint", 4, 3.5, 80),
        ("Optimize API performance", 5, 6, 75),
    ],
    "testing": [
        ("Test complete user workflow", 4, 5, 80),
        ("Perform security testing", 3, 4, 75),
    ],
    "documentation": [
        ("Prepare deployment guide", 3, 4, 85),
        ("Write testing documentation", 2, 3, 80),
    ],
    "data_analysis": [
        ("Evaluate prediction accuracy", 3, 4, 80),
        ("Prepare final evaluation results", 4, 5, 75),
    ],
}


def create_record(record_id, category, case):
    task, estimated_days, actual_days, confidence = case

    return {
        "prediction_id": record_id,
        "task": task,
        "category": category,
        "estimated_days": estimated_days,
        "actual_days": actual_days,
        "confidence": confidence,
        "memory_on": True,
    }


def generate_dataset():
    training = []
    holdout = []

    training_number = 1
    holdout_number = 1

    for category, cases in TRAINING_CASES.items():
        for case in cases:
            record = create_record(
                f"seed-training-{training_number:03d}",
                category,
                case,
            )
            training.append(record)
            training_number += 1

    for category, cases in HOLDOUT_CASES.items():
        for case in cases:
            record = create_record(
                f"seed-holdout-{holdout_number:03d}",
                category,
                case,
            )
            holdout.append(record)
            holdout_number += 1

    return {
        "training": training,
        "holdout": holdout,
    }


def main():
    project_root = Path(__file__).resolve().parents[1]
    output_file = project_root / "data" / "seed.json"

    output_file.parent.mkdir(parents=True, exist_ok=True)

    dataset = generate_dataset()

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(dataset, file, indent=4)

    print("Dataset generated successfully!")
    print(f"Training records: {len(dataset['training'])}")
    print(f"Holdout records: {len(dataset['holdout'])}")
    print(f"Total records: {len(dataset['training']) + len(dataset['holdout'])}")
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()
