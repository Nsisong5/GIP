from dataclasses import dataclass
from typing import Optional, List
from app.schemas.assessment import AssessmentCreate

@dataclass
class ScenarioResult:
    label: str
    colour: str
    ad_spend: float
    cac_multiplier: float
    estimated_cac: float
    new_customers: float
    projected_revenue: float
    projected_profit: float
    break_even_months: float
    is_profitable: bool
    verdict: str

# CAC assumption multipliers
# CALIBRATION TARGET — adjust after first real campaign data.
CONSERVATIVE_MULTIPLIER = 1.5
MODERATE_MULTIPLIER = 1.0
AGGRESSIVE_MULTIPLIER = 0.7

# Fallback values for missing founder data
FALLBACK_CAC = 150.0
FALLBACK_LTV = 300.0

# LTV spread assumption
# CALIBRATION TARGET — refine post-MVP with real churn data.
LTV_MONTHLY_DIVISOR = 12

def _build_verdict(label: str, profit: float, break_even: float, used_fallback: bool) -> str:
    """
    Constructs a qualitative verdict based on scenario performance.
    """
    base = ""
    if used_fallback:
        base = (
            "Note: your estimated CAC or LTV was not provided, so industry "
            "fallback values were used. Enter your own figures for a more "
            "accurate projection. "
        )
    
    if profit > 0 and break_even <= 3:
        base += (
            f"{label} scenario: Positive ROI. You recover your ad spend in "
            f"{round(break_even, 1)} months. This is strong economics for "
            "paid acquisition."
        )
    elif profit > 0 and break_even <= 6:
        base += (
            f"{label} scenario: Profitable but slow. Break-even at "
            f"{round(break_even, 1)} months. Viable if you have runway."
        )
    elif profit > 0:
        base += (
            f"{label} scenario: Eventually profitable but break-even takes "
            f"{round(break_even, 1)} months. High runway risk."
        )
    else:
        base += (
            f"{label} scenario: Net loss. This budget and CAC combination "
            "does not produce a return within a standard customer lifetime."
        )
    return base

def _run_single_scenario(
    label: str, 
    colour: str, 
    multiplier: float,
    monthly_budget: float, 
    base_cac: float,
    ltv: float, 
    used_fallback: bool
) -> ScenarioResult:
    """
    Calculates outcomes for a single performance scenario.
    """
    estimated_cac = round(base_cac * multiplier, 2)
    
    if estimated_cac > 0:
        new_customers = monthly_budget / estimated_cac
    else:
        new_customers = 0.0
        
    projected_revenue = round(new_customers * ltv, 2)
    projected_profit = round(projected_revenue - monthly_budget, 2)
    
    monthly_revenue_per_customer = ltv / LTV_MONTHLY_DIVISOR
    if monthly_revenue_per_customer > 0:
        break_even = estimated_cac / monthly_revenue_per_customer
    else:
        break_even = 999.0
        
    is_profitable = projected_profit > 0
    verdict = _build_verdict(label, projected_profit, break_even, used_fallback)
    
    return ScenarioResult(
        label=label,
        colour=colour,
        ad_spend=monthly_budget,
        cac_multiplier=multiplier,
        estimated_cac=estimated_cac,
        new_customers=round(new_customers, 1),
        projected_revenue=projected_revenue,
        projected_profit=projected_profit,
        break_even_months=round(break_even, 1),
        is_profitable=is_profitable,
        verdict=verdict,
    )

def run_simulation(data: AssessmentCreate, monthly_budget: float) -> List[ScenarioResult]:
    """
    Public entry point to run all three scenarios.
    """
    used_fallback = False
    base_cac = data.estimated_cac
    ltv = data.estimated_ltv
    
    if base_cac is None:
        base_cac = FALLBACK_CAC
        used_fallback = True
    if ltv is None:
        ltv = FALLBACK_LTV
        used_fallback = True
        
    scenarios = [
        ('Conservative', 'orange', CONSERVATIVE_MULTIPLIER),
        ('Moderate',     'blue',   MODERATE_MULTIPLIER),
        ('Aggressive',   'green',  AGGRESSIVE_MULTIPLIER),
    ]
    
    return [
        _run_single_scenario(label, colour, multiplier, 
                            monthly_budget, base_cac, ltv, used_fallback)
        for label, colour, multiplier in scenarios
    ]
