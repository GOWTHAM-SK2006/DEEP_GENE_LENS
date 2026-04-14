from datetime import datetime

from pydantic import BaseModel, Field


class DNAResponse(BaseModel):
    id: int
    name: str | None
    sequence: str
    source_filename: str | None
    created_at: datetime | None = None


class DNAListItem(BaseModel):
    id: int
    name: str | None
    length: int = Field(ge=0)
    created_at: datetime | None = None


class DNAAnalysisResponse(BaseModel):
    id: int
    length: int
    counts: dict[str, int]
    gc_percent: float
    reverse_complement: str

