from datetime import datetime

from pydantic import BaseModel, Field


class PredictionResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    id: int
    dna_id: int
    predicted_disease: str
    confidence: float = Field(ge=0.0, le=1.0)
    model_version: str
    created_at: datetime | None = None


class PredictionCreateResponse(BaseModel):
    prediction: PredictionResponse
    disclaimer: str

