from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, Response
from sqlalchemy.orm import Session
from datetime import datetime
import io

from backend.app.api.deps import get_current_user
from backend.app.db.session import get_db
from backend.app.models.dna import DNASequence
from backend.app.models.prediction import PredictionResult
from backend.app.models.user import User
from backend.app.schemas.clinical import (
    AccessionRecord,
    DiagnosticReport,
    GenomicFinding,
    ReportSummary,
)
from backend.app.services.analysis import normalize_sequence, validate_sequence, gc_percent
from backend.app.services.prediction import predict_disease_from_dna, load_rules
from backend.app.services.reporting import generate_clinical_pdf

router = APIRouter(tags=["clinical"])

@router.post("/upload-dna", response_model=AccessionRecord)
async def upload_dna(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    name: str | None = Form(default=None),
    sequence_text: str | None = Form(default=None),
    file: UploadFile | None = File(default=None),
):
    if not sequence_text and not file:
        raise HTTPException(status_code=400, detail="DNA sequence or file is required")

    raw = sequence_text or ""
    filename = None
    if file:
        filename = file.filename
        content = await file.read()
        raw = content.decode("utf-8", errors="ignore")

    seq = normalize_sequence(raw)
    try:
        validate_sequence(seq)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    dna = DNASequence(owner_id=user.id, name=name, sequence=seq, source_filename=filename)
    db.add(dna)
    db.commit()
    db.refresh(dna)

    return AccessionRecord(
        accession_id=dna.id,
        received_at=dna.created_at,
        source_type="file" if file else "text",
        filename=filename
    )

@router.post("/predict-disease", response_model=DiagnosticReport)
async def predict_clinical(
    dna_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    dna = db.query(DNASequence).filter(DNASequence.id == dna_id, DNASequence.owner_id == user.id).first()
    if not dna:
        raise HTTPException(status_code=404, detail="Accession not found")

    disease, confidence, version = predict_disease_from_dna(dna.sequence)
    
    # Extract detailed findings from rules system for "medical-style" report
    rules_data = load_rules()
    findings = []
    for rule in rules_data.get("rules", []):
        if rule["pattern"].upper() in dna.sequence.upper():
            findings.append(GenomicFinding(
                marker=rule["pattern"],
                significance="High" if rule["confidence"] > 0.7 else "Moderate",
                description=rule["description"]
            ))

    # Persist the prediction
    pr = PredictionResult(
        owner_id=user.id,
        dna_id=dna.id,
        predicted_disease=disease,
        confidence=confidence,
        model_version=version,
    )
    db.add(pr)
    db.commit()
    db.refresh(pr)

    return DiagnosticReport(
        report_id=pr.id,
        subject_id=user.id,
        generated_at=pr.created_at,
        primary_finding=disease,
        findings=findings,
        clinical_interpretation=f"Analysis of genomic sequence {dna_id} indicates {disease.lower()}. Markers detected suggests specific risk profiles.",
        confidence_score=confidence,
        model_version=version,
        disclaimer=rules_data.get("default_disclaimer", "For research use only.")
    )

@router.get("/history", response_model=list[ReportSummary])
def get_clinical_history(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    predictions = db.query(PredictionResult).filter(PredictionResult.owner_id == user.id).order_by(PredictionResult.created_at.desc()).all()
    return [
        ReportSummary(
            report_id=p.id,
            date=p.created_at,
            conclusion=p.predicted_disease,
            confidence=p.confidence
        ) for p in predictions
    ]

@router.get("/reports/{report_id}/download")
def download_report(
    report_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # 1. Fetch prediction result
    pr = db.query(PredictionResult).filter(PredictionResult.id == report_id, PredictionResult.owner_id == user.id).first()
    if not pr:
        raise HTTPException(status_code=404, detail="Diagnostic report not found")

    # 2. Fetch DNA metadata
    dna = db.query(DNASequence).filter(DNASequence.id == pr.dna_id).first()
    if not dna:
        raise HTTPException(status_code=404, detail="Associated DNA record missing")

    # 3. Reconstruct report object and findings for the PDF generator
    # Load findings (logic from predict_clinical)
    rules_data = load_rules()
    findings = []
    for rule in rules_data.get("rules", []):
        if rule["pattern"].upper() in dna.sequence.upper():
            findings.append(GenomicFinding(
                marker=rule["pattern"],
                significance="High" if rule["confidence"] > 0.7 else "Moderate",
                description=rule["description"]
            ))

    report_obj = DiagnosticReport(
        report_id=pr.id,
        subject_id=user.id,
        generated_at=pr.created_at,
        primary_finding=pr.predicted_disease,
        findings=findings,
        clinical_interpretation=f"Official genomic analysis of specimen {dna.id}. Classification based on model {pr.model_version}.",
        confidence_score=pr.confidence,
        model_version=pr.model_version,
        disclaimer=rules_data.get("default_disclaimer", "Standard medical disclaimer.")
    )

    metrics = {
        "length": len(dna.sequence),
        "gc_percent": gc_percent(dna.sequence),
        "source": dna.source_filename or "Laboratory Accession"
    }

    # 4. Generate PDF
    pdf_bytes = generate_clinical_pdf(report_obj, metrics)
    
    filename = f"Report_{report_id}_{dna.name or 'specimen'}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
