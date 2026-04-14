from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base


class PredictionResult(Base):
    __tablename__ = "prediction_results"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    dna_id: Mapped[int] = mapped_column(ForeignKey("dna_sequences.id"), index=True)

    predicted_disease: Mapped[str] = mapped_column(String(200))
    confidence: Mapped[float] = mapped_column()
    model_version: Mapped[str] = mapped_column(String(64), default="toy-v1")

    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    dna = relationship("DNASequence")
    owner = relationship("User")

