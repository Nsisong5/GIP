from sqlalchemy import Integer, Float, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import Optional
from ..database import Base

class Assessment(Base):
    __tablename__ = "assessments"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    # Traffic signals
    monthly_visitors: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    traffic_source_organic: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    traffic_source_referral: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    traffic_source_direct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Conversion signals
    visitor_to_signup_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    signup_to_activation_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    activation_to_paid_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Revenue signals
    estimated_ltv: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estimated_cac: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    monthly_revenue: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    current_ad_spend: Mapped[Optional[float]] = mapped_column(Float, default=0, nullable=True)
    
    # Qualitative signals
    users_return_regularly: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    organic_word_of_mouth: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    founder_confidence: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    # Context
    business_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_stage: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    user: Mapped["User"] = relationship(back_populates="assessments")
    result: Mapped[Optional["Result"]] = relationship(back_populates="assessment", uselist=False)
