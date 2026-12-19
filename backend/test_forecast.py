
from backend.forecast import calculate_forecast

history = [
    {"estimated_days": 5, "actual_days": 10},
    {"estimated_days": 4, "actual_days": 8},
    {"estimated_days": 6, "actual_days": 12}
]

result = calculate_forecast(5, history)

print("Original:", result["original_estimate"])
print("Adjusted:", result["adjusted_estimate"])
print("Bias factor:", result["bias_factor"])
print("Reason:", result["reason"])

print("\nTesting Memory OFF:")

result = calculate_forecast(5, history, memory_on=False)
print("Adjusted:", result["adjusted_estimate"])
