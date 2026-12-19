# FORESIGHT

**Personal Forecast Calibration Agent**

An agent that remembers predictions, evaluates outcomes, and corrects future estimates using personal historical bias.

## Project Overview

FORESIGHT is designed to improve task-duration estimates by learning from previous predictions and actual completion times. It uses historical records to identify estimation bias and adjust future forecasts.

## Person C – Data Quality, Evaluation and LLM Integration

### 1. Seed Dataset Generation

The seed dataset is generated using `scripts/seed_generator.py`.

The generated dataset is stored in `data/seed.json` and contains:

- 30 training records.
- 10 holdout records.
- 5 task categories:
  - Frontend
  - Backend
  - Testing
  - Documentation
  - Data Analysis

Each record contains a prediction ID, task description, category, estimated duration, actual duration, confidence score and memory setting.

### 2. Forecast Evaluation

The evaluation script is available at `scripts/eval.py`.

It evaluates forecasts using category-specific training records and tests them against separate holdout records.

The evaluation metrics include:

- **MAE (Mean Absolute Error):** Average prediction error.
- **RMSE (Root Mean Squared Error):** Measures prediction error while giving greater weight to larger errors.
- **Bias:** Measures whether predictions tend to overestimate or underestimate actual durations.

Evaluation results are saved in `data/eval_results.json`.

#### Sample Evaluation Results

| Metric | Original Estimate | Adjusted Estimate |
|---|---:|---:|
| MAE | 0.95 | 0.348 |
| RMSE | 0.9618 | 0.5979 |
| Bias | -0.85 | -0.314 |

The synthetic holdout dataset showed a 63.37% improvement in MAE after memory-based adjustment. These results represent the generated test dataset and do not establish real-world performance.

### 3. LLM Integration

The LLM explanation module is implemented in `backend/llm.py` using the Groq API.

Its responsibilities include:

- Generating natural-language explanations for forecasts.
- Explaining historical estimation bias.
- Using supplied forecast information as evidence.
- Avoiding changes to calculated forecast values.
- Providing a fallback explanation when an API key is unavailable or the service fails.

Configure the following environment variables in a local `.env` file when using the Groq API:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

Never commit the `.env` file or expose API keys.

### 4. Quality Testing

Person C quality tests are available in `tests/test_person_c_quality.py`.

The tests verify:

- Dataset size and category distribution.
- Separation of training and holdout records.
- Category-specific forecast adjustment.
- Behaviour when memory is disabled.
- Correct calculation of evaluation metrics.
- LLM fallback behaviour without an API key.

Run the Person C tests using:

```bash
python -m pytest tests/test_person_c_quality.py -v
```

### 5. Dependencies

Install project dependencies using:

```bash
python -m pip install -r requirements.txt
```

### 6. Generate Dataset and Run Evaluation

Generate the dataset:

```bash
python scripts/seed_generator.py
```

Run the evaluation:

```bash
python scripts/eval.py
```

### 7. Run Quality Tests

```bash
python -m pytest tests/test_person_c_quality.py -v
```

## Project Structure

```text
FORESIGHT/
├── backend/
│   ├── llm.py
│   └── ...
├── data/
│   ├── seed.json
│   └── eval_results.json
├── scripts/
│   ├── seed_generator.py
│   └── eval.py
├── tests/
│   └── test_person_c_quality.py
├── frontend/
├── requirements.txt
└── README.md
```

## Note

The LLM explanation module is implemented separately from the existing forecast API. API integration should be coordinated with the backend owner.