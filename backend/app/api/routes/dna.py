from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.db.session import get_db
from backend.app.models.dna import DNASequence
from backend.app.models.prediction import PredictionResult
from backend.app.models.user import User
from backend.app.schemas.dna import DNAAnalysisResponse, DNAListItem, DNAResponse
from backend.app.schemas.prediction import PredictionCreateResponse, PredictionResponse
from backend.app.services.analysis import (
    base_counts,
    gc_percent,
    normalize_sequence,
    reverse_complement,
    validate_sequence,
)
from backend.app.services.prediction import predict_disease_from_dna

router = APIRouter(prefix="/dna", tags=["dna"])


@router.post("", response_model=DNAResponse)
async def create_dna(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    name: str | None = Form(default=None),
    sequence_text: str | None = Form(default=None),
    file: UploadFile | None = File(default=None),
):
    if not sequence_text and not file:
        raise HTTPException(
            status_code=400, detail="Provide either sequence_text or a file"
        )

    raw = sequence_text or ""
    source_filename = None
    if file is not None:
        source_filename = file.filename
        content = await file.read()
        try:
            raw = content.decode("utf-8", errors="ignore")
        except Exception:
            raise HTTPException(status_code=400, detail="Could not read uploaded file")

    seq = normalize_sequence(raw)
    try:
        validate_sequence(seq)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    dna = DNASequence(
        owner_id=user.id,
        name=name,
        sequence=seq,
        source_filename=source_filename,
    )
    db.add(dna)
    db.commit()
    db.refresh(dna)

    return DNAResponse(
        id=dna.id,
        name=dna.name,
        sequence=dna.sequence,
        source_filename=dna.source_filename,
        created_at=getattr(dna, "created_at", None),
    )


@router.get("", response_model=list[DNAListItem])
def list_dna(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rows = (
        db.query(DNASequence)
        .filter(DNASequence.owner_id == user.id)
        .order_by(DNASequence.created_at.desc())
        .all()
    )
    return [
        DNAListItem(
            id=r.id,
            name=r.name,
            length=len(r.sequence or ""),
            created_at=getattr(r, "created_at", None),
        )
        for r in rows
    ]


@router.get("/{dna_id}", response_model=DNAResponse)
def get_dna(
    dna_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    dna = (
        db.query(DNASequence)
        .filter(DNASequence.id == dna_id, DNASequence.owner_id == user.id)
        .first()
    )
    if not dna:
        raise HTTPException(status_code=404, detail="DNA sequence not found")
    return DNAResponse(
        id=dna.id,
        name=dna.name,
        sequence=dna.sequence,
        source_filename=dna.source_filename,
        created_at=getattr(dna, "created_at", None),
    )


@router.get("/{dna_id}/analysis", response_model=DNAAnalysisResponse)
def analyze_dna(
    dna_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    dna = (
        db.query(DNASequence)
        .filter(DNASequence.id == dna_id, DNASequence.owner_id == user.id)
        .first()
    )
    if not dna:
        raise HTTPException(status_code=404, detail="DNA sequence not found")

    seq = dna.sequence or ""
    return DNAAnalysisResponse(
        id=dna.id,
        length=len(seq),
        counts=base_counts(seq),
        gc_percent=gc_percent(seq),
        reverse_complement=reverse_complement(seq),
    )


@router.post("/{dna_id}/predict", response_model=PredictionCreateResponse)
def predict(
    dna_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    dna = (
        db.query(DNASequence)
        .filter(DNASequence.id == dna_id, DNASequence.owner_id == user.id)
        .first()
    )
    if not dna:
        raise HTTPException(status_code=404, detail="DNA sequence not found")

    disease, confidence, model_version = predict_disease_from_dna(dna.sequence or "")
    pr = PredictionResult(
        owner_id=user.id,
        dna_id=dna.id,
        predicted_disease=disease,
        confidence=confidence,
        model_version=model_version,
    )
    db.add(pr)
    db.commit()
    db.refresh(pr)

    return PredictionCreateResponse(
        prediction=PredictionResponse(
            id=pr.id,
            dna_id=pr.dna_id,
            predicted_disease=pr.predicted_disease,
            confidence=pr.confidence,
            model_version=pr.model_version,
            created_at=getattr(pr, "created_at", None),
        ),
        disclaimer="This is a toy, non-medical demo predictor. Do not use for real health decisions.",
    )


@router.get("/{dna_id}/predictions", response_model=list[PredictionResponse])
def list_predictions(
    dna_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    dna = (
        db.query(DNASequence)
        .filter(DNASequence.id == dna_id, DNASequence.owner_id == user.id)
        .first()
    )
    if not dna:
        raise HTTPException(status_code=404, detail="DNA sequence not found")

    rows = (
        db.query(PredictionResult)
        .filter(PredictionResult.owner_id == user.id, PredictionResult.dna_id == dna.id)
        .order_by(PredictionResult.created_at.desc())
        .all()
    )
    return [
        PredictionResponse(
            id=r.id,
            dna_id=r.dna_id,
            predicted_disease=r.predicted_disease,
            confidence=r.confidence,
            model_version=r.model_version,
            created_at=getattr(r, "created_at", None),
        )
        for r in rows
    ]

