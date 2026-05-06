from pydantic import BaseModel, Field, field_validator
from typing import Optional

class AssessmentCreate(BaseModel):
    monthly_visitors: Optional[int] = Field(None, ge=0, le=10_000_000)
    traffic_source_organic: Optional[float] = Field(None, ge=0, le=100)
    traffic_source_referral: Optional[float] = Field(None, ge=0, le=100)
    traffic_source_direct: Optional[float] = Field(None, ge=0, le=100)
    visitor_to_signup_rate: Optional[float] = Field(None, ge=0, le=100)
    signup_to_activation_rate: Optional[float] = Field(None, ge=0, le=100)
    activation_to_paid_rate: Optional[float] = Field(None, ge=0, le=100)
    estimated_ltv: Optional[float] = Field(None, ge=0)
    estimated_cac: Optional[float] = Field(None, ge=0)
    monthly_revenue: Optional[float] = Field(None, ge=0)
    current_ad_spend: Optional[float] = Field(None, ge=0)
    users_return_regularly: Optional[int] = Field(None, ge=0, le=2)
    organic_word_of_mouth: Optional[int] = Field(None, ge=0, le=2)
    founder_confidence: Optional[int] = Field(None, ge=0, le=2)
    business_category: Optional[str] = Field(None, max_length=100)
    product_stage: Optional[str] = Field(None, max_length=50)

    @field_validator("visitor_to_signup_rate")
    @classmethod
    def validate_v2s_rate(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v > 80:
            raise ValueError("Visitor-to-signup rate above 80% is unusual — please double-check this figure.")
        return v
