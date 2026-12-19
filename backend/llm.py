
import os

from dotenv import load_dotenv

load_dotenv()


def _fallback_explanation(forecast):
    """Return a simple explanation without calling an LLM."""
    reason = forecast.get(
        "reason",
        "The forecast is based on the available historical information."
    )

    return f"Forecast explanation: {reason}"


def generate_forecast_explanation(
    task,
    category,
    forecast,
    historical_records=None,
):
    """
    Generate a natural-language explanation for an existing forecast.

    The LLM explains the calculated result. It must never calculate
    or modify the original or adjusted estimate.
    """

    if historical_records is None:
        historical_records = []

    api_key = os.getenv("GROQ_API_KEY")

    # Use a fallback when no API key is configured.
    if not api_key:
        return _fallback_explanation(forecast)

    try:
        from groq import Groq

        model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        )

        client = Groq(api_key=api_key)

        # Send only the evidence needed to explain the forecast.
        evidence = [
            {
                "estimated_days": record.get("estimated_days"),
                "actual_days": record.get("actual_days"),
            }
            for record in historical_records
            if record.get("estimated_days") is not None
            and record.get("actual_days") is not None
        ]

        prompt = {
            "task": task,
            "category": category,
            "original_estimate": forecast.get("original_estimate"),
            "adjusted_estimate": forecast.get("adjusted_estimate"),
            "bias_factor": forecast.get("bias_factor"),
            "history_count": forecast.get("history_count"),
            "adjusted": forecast.get("adjusted"),
            "reason": forecast.get("reason"),
            "historical_evidence": evidence,
        }

        completion = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are FORESIGHT's forecast explanation assistant. "
                        "Explain the forecast in simple, clear English. "
                        "Use only the supplied forecast values and historical "
                        "evidence. Do not calculate, change, or recommend "
                        "different numerical estimates. Do not invent "
                        "historical records or claim evidence that is absent. "
                        "If there is insufficient history, explain that "
                        "more completed records are needed. Keep the "
                        "explanation within 3 sentences."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        "Explain this forecast using the supplied information:\n"
                        f"{prompt}"
                    ),
                },
            ],
                        temperature=0.2,
            max_completion_tokens=512,
            include_reasoning=False,
        )

        explanation = completion.choices[0].message.content

        if explanation and explanation.strip():
            return explanation.strip()

        return _fallback_explanation(forecast)

    except Exception:
        # Keep the forecasting application usable if Groq is unavailable.
        return _fallback_explanation(forecast)
