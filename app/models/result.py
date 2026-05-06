from sqlalchemy import Integer, Float, String, JSON, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import Optional, Any
from ..database import Base

class Result(Base):
    __tablename__ = "results"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    assessment_id: Mapped[int] = mapped_column(ForeignKey("assessments.id"), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    signal_strength_score: Mapped[float] = mapped_column(Float, nullable=False)
    economic_viability_score: Mapped[float] = mapped_column(Float, nullable=False)
    data_confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    growth_state: Mapped[int] = mapped_column(Integer, nullable=False)
    growth_state_label: Mapped[str] = mapped_column(String(100), nullable=False)
    decision_output: Mapped[dict] = mapped_column(JSON, nullable=False)
    simulation_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    assessment: Mapped["Assessment"] = relationship(back_populates="result")
