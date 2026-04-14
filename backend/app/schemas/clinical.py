from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

class AccessionRecord(BaseModel):
    accession_id: int
    status: str = "received"
    received_at: datetime
    source_type: str
    filename: Optional[str] = None

class GenomicFinding(BaseModel):
    marker: str
    significance: str  # e.g., "High", "Moderate", "Low"
    description: str

class DiagnosticReport(BaseModel):
    model_config = {"protected_namespaces": ()}
    report_id: int
    subject_id: int
    status: str = "final"
    generated_at: datetime
    primary_finding: str
    findings: List[GenomicFinding]
    clinical_interpretation: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    model_version: str
    disclaimer: str

class ReportSummary(BaseModel):
    report_id: int
    date: datetime
    conclusion: str
    confidence: float
