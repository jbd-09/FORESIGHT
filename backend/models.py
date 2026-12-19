
from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    task: str
    category: str
    estimated_days: float = Field(gt=0)
    confidence: int = Field(ge=0, le=100)
    memory_on: bool = True


class OutcomeRequest(BaseModel):
    prediction_id: str
    actual_days: float = Field(gt=0)
