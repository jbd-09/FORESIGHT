
from statistics import median

MIN_HISTORY = 3


def calculate_forecast(estimated_days, historical_records, memory_on=True):

    original = estimated_days

    if not memory_on:
        return {
            "original_estimate": original,
            "adjusted_estimate": original,
            "bias_factor": 1.0,
            "history_count": 0,
            "adjusted": False,
            "reason": "Memory is OFF. Original estimate retained."
        }

    ratios = []

    for record in historical_records:
        estimated = record.get("estimated_days")
        actual = record.get("actual_days")

        if (
            estimated is not None
            and actual is not None
            and estimated > 0
            and actual > 0
        ):
            ratios.append(actual / estimated)

    if len(ratios) < MIN_HISTORY:
        return {
            "original_estimate": original,
            "adjusted_estimate": original,
            "bias_factor": 1.0,
            "history_count": len(ratios),
            "adjusted": False,
            "reason": "Not enough comparable history. Minimum 3 required."
        }

    factor = median(ratios)
    adjusted = round(original * factor, 2)

    if factor > 1:
        reason = "You tend to underestimate task durations."
    elif factor < 1:
        reason = "You tend to overestimate task durations."
    else:
        reason = "Your estimates are generally accurate."

    return {
        "original_estimate": original,
        "adjusted_estimate": adjusted,
        "bias_factor": round(factor, 2),
        "history_count": len(ratios),
        "adjusted": True,
        "reason": reason
    }
