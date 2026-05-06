from dataclasses import dataclass
from typing import Optional
from app.schemas.assessment import AssessmentCreate

# Conservative SaaS midpoint: 3% visitor-to-signup is a reasonable
# baseline. Adjust after first 30 real assessments.
BENCHMARK_VISITOR_SIGNUP = 3.0

# 25% of sign-ups becoming active is a reasonable midpoint for
# early-stage SaaS. Adjust after first 30 real assessments.
BENCHMARK_SIGNUP_ACTIVATION = 25.0

# 10% of activated users converting to paid is conservative for
# early-stage SaaS. Adjust after first 30 real assessments.
BENCHMARK_ACTIVATION_PAID = 10.0

@dataclass
class Scores:
    signal_strength: float    # 0.0 – 1.0
    economic_viability: float # 0.0 – 1.0
    data_confidence: float    # 0.0 – 1.0

def _score_conversion_rate(actual: Optional[float], benchmark: float) -> Optional[float]:
    """
    Normalises conversion rates to a 0–1 scale.
    At 2x benchmark the score is 1.0. Below benchmark the score is below 0.5.
    """
    if actual is None:
        return None
    ratio = actual / (benchmark * 2)
    return round(min(ratio, 1.0), 3)

def compute_signal_strength_score(data: AssessmentCreate) -> float:
    """
    Computes SSS by weighted arithmetic.
    Handles None values by excluding missing signals from the weighted average.
    """
    signals = []
    
    # Conversion sub-scores
    v2s = _score_conversion_rate(data.visitor_to_signup_rate, BENCHMARK_VISITOR_SIGNUP)
    s2a = _score_conversion_rate(data.signup_to_activation_rate, BENCHMARK_SIGNUP_ACTIVATION)
    a2p = _score_conversion_rate(data.activation_to_paid_rate, BENCHMARK_ACTIVATION_PAID)
    
    if v2s is not None:
        signals.append((v2s, 2.5))
    if s2a is not None:
        signals.append((s2a, 3.0))
    if a2p is not None:
        signals.append((a2p, 3.5))
        
    # Qualitative signals (0/1/2 scaled to 0/0.5/1.0)
    if data.users_return_regularly is not None:
        signals.append((data.users_return_regularly / 2.0, 2.0))
    if data.organic_word_of_mouth is not None:
        signals.append((data.organic_word_of_mouth / 2.0, 1.5))
    if data.founder_confidence is not None:
        signals.append((data.founder_confidence / 2.0, 1.0))
        
    if not signals:
        return 0.0
        
    total_weight = sum(s[1] for s in signals)
    weighted_sum = sum(s[0] * s[1] for s in signals)
    return round(weighted_sum / total_weight, 3)

def compute_economic_viability_score(data: AssessmentCreate) -> float:
    """
    Computes EVS by weighted arithmetic.
    Handles None values by excluding missing signals from the weighted average.
    """
    signals = []
    
    if data.estimated_ltv is not None and data.estimated_cac is not None and data.estimated_cac > 0:
        ltv_cac = data.estimated_ltv / data.estimated_cac
        ltv_cac_score = min(ltv_cac / 10.0, 1.0)
        signals.append((ltv_cac_score, 4.0))
        
    if data.monthly_revenue is not None and data.monthly_revenue > 0:
        revenue_score = min(data.monthly_revenue / 20000, 1.0)
        signals.append((revenue_score, 2.0))
        
    if data.current_ad_spend is not None and data.current_ad_spend > 0:
        if data.monthly_revenue is None or data.monthly_revenue == 0:
            signals.append((0.0, 1.5))
            
    if not signals:
        return 0.0  # Requirement says return 0.0 if signals is empty
        
    total_weight = sum(s[1] for s in signals)
    weighted_sum = sum(s[0] * s[1] for s in signals)
    return round(weighted_sum / total_weight, 3)

def compute_data_confidence_score(data: AssessmentCreate) -> float:
    """
    Computes DCS by measuring data completeness.
    """
    confidence_signals = [
        (data.monthly_visitors is not None, 1.0),
        (data.visitor_to_signup_rate is not None, 2.0),
        (data.signup_to_activation_rate is not None, 2.0),
        (data.activation_to_paid_rate is not None, 2.0),
        (data.estimated_ltv is not None, 2.5),
        (data.estimated_cac is not None, 2.5),
        (data.monthly_revenue is not None, 1.5),
        (data.users_return_regularly is not None, 1.0),
        (data.organic_word_of_mouth is not None, 1.0),
        (data.founder_confidence is not None, 0.5),
    ]
    
    max_weight = sum(s[1] for s in confidence_signals)
    actual_weight = sum(s[1] for s in confidence_signals if s[0])
    return round(actual_weight / max_weight, 3)

def compute_scores(data: AssessmentCreate) -> Scores:
    """
    Public entry point to compute all three scores.
    """
    return Scores(
        signal_strength=compute_signal_strength_score(data),
        economic_viability=compute_economic_viability_score(data),
        data_confidence=compute_data_confidence_score(data),
    )
