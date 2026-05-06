import pytest
from app.engine.simulator import run_simulation, FALLBACK_CAC, FALLBACK_LTV
from app.schemas.assessment import AssessmentCreate

def make_assessment(**kwargs) -> AssessmentCreate:
    defaults = {
        "monthly_visitors": None,
        "traffic_source_organic": None,
        "traffic_source_referral": None,
        "traffic_source_direct": None,
        "visitor_to_signup_rate": None,
        "signup_to_activation_rate": None,
        "activation_to_paid_rate": None,
        "estimated_ltv": None,
        "estimated_cac": None,
        "monthly_revenue": None,
        "current_ad_spend": 0,
        "users_return_regularly": None,
        "organic_word_of_mouth": None,
        "founder_confidence": None,
        "business_category": None,
        "product_stage": None,
    }
    defaults.update(kwargs)
    return AssessmentCreate(**defaults)

class TestSimulator:

    def test_returns_three_scenarios(self):
        data = make_assessment(estimated_cac=100.0, estimated_ltv=400.0)
        results = run_simulation(data, monthly_budget=500.0)
        assert len(results) == 3

    def test_scenario_labels_correct(self):
        data = make_assessment(estimated_cac=100.0, estimated_ltv=400.0)
        results = run_simulation(data, monthly_budget=500.0)
        labels = [r.label for r in results]
        assert labels == ['Conservative', 'Moderate', 'Aggressive']

    def test_conservative_has_highest_cac(self):
        data = make_assessment(estimated_cac=100.0, estimated_ltv=400.0)
        results = run_simulation(data, monthly_budget=500.0)
        conservative = results[0]
        aggressive = results[2]
        assert conservative.estimated_cac > aggressive.estimated_cac

    def test_profitable_when_ltv_exceeds_cac(self):
        data = make_assessment(estimated_cac=50.0, estimated_ltv=500.0)
        results = run_simulation(data, monthly_budget=500.0)
        moderate = results[1]
        assert moderate.is_profitable is True

    def test_not_profitable_when_cac_exceeds_ltv(self):
        data = make_assessment(estimated_cac=600.0, estimated_ltv=100.0)
        results = run_simulation(data, monthly_budget=500.0)
        for scenario in results:
            assert scenario.is_profitable is False

    def test_fallback_used_when_no_cac(self):
        data = make_assessment(estimated_ltv=300.0)
        results = run_simulation(data, monthly_budget=500.0)
        moderate = results[1]
        assert moderate.estimated_cac == FALLBACK_CAC
        assert 'fallback' in moderate.verdict.lower()

    def test_budget_affects_new_customers(self):
        data = make_assessment(estimated_cac=100.0, estimated_ltv=400.0)
        results_low  = run_simulation(data, monthly_budget=200.0)
        results_high = run_simulation(data, monthly_budget=1000.0)
        assert results_high[1].new_customers > results_low[1].new_customers
