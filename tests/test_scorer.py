import pytest
from app.schemas.assessment import AssessmentCreate
from app.engine.scorer import compute_scores
from app.engine.classifier import classify_state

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

class TestSignalStrengthScore:

    def test_all_none_returns_zero(self):
        data = make_assessment()
        scores = compute_scores(data)
        assert scores.signal_strength == 0.0

    def test_high_conversion_returns_high_sss(self):
        data = make_assessment(
            visitor_to_signup_rate=8.0,
            signup_to_activation_rate=50.0,
            activation_to_paid_rate=20.0,
            users_return_regularly=2,
            organic_word_of_mouth=2,
        )
        scores = compute_scores(data)
        assert scores.signal_strength >= 0.70

    def test_below_benchmark_returns_below_half(self):
        data = make_assessment(
            visitor_to_signup_rate=1.0,
            signup_to_activation_rate=5.0,
            activation_to_paid_rate=2.0,
        )
        scores = compute_scores(data)
        assert scores.signal_strength < 0.50

    def test_partial_data_does_not_return_zero(self):
        data = make_assessment(
            activation_to_paid_rate=15.0,
            founder_confidence=2,
        )
        scores = compute_scores(data)
        assert 0.0 < scores.signal_strength < 1.0

class TestEconomicViabilityScore:

    def test_strong_ltv_cac_returns_high_evs(self):
        data = make_assessment(estimated_ltv=900.0, estimated_cac=100.0)
        scores = compute_scores(data)
        assert scores.economic_viability >= 0.70

    def test_ltv_below_cac_returns_low_evs(self):
        data = make_assessment(estimated_ltv=50.0, estimated_cac=200.0)
        scores = compute_scores(data)
        assert scores.economic_viability < 0.30

    def test_spend_with_no_revenue_penalises_evs(self):
        data = make_assessment(
            current_ad_spend=500.0,
            monthly_revenue=0.0,
        )
        scores = compute_scores(data)
        assert scores.economic_viability == 0.0

class TestDataConfidenceScore:

    def test_all_none_returns_zero(self):
        data = make_assessment()
        scores = compute_scores(data)
        assert scores.data_confidence == 0.0

    def test_all_fields_provided_returns_one(self):
        data = make_assessment(
            monthly_visitors=1000,
            visitor_to_signup_rate=4.0,
            signup_to_activation_rate=25.0,
            activation_to_paid_rate=10.0,
            estimated_ltv=300.0,
            estimated_cac=80.0,
            monthly_revenue=2000.0,
            users_return_regularly=2,
            organic_word_of_mouth=1,
            founder_confidence=2,
        )
        scores = compute_scores(data)
        assert scores.data_confidence == 1.0

class TestClassifier:

    def test_strong_data_returns_state_4(self):
        data = make_assessment(
            visitor_to_signup_rate=6.0,
            signup_to_activation_rate=40.0,
            activation_to_paid_rate=15.0,
            estimated_ltv=600.0,
            estimated_cac=100.0,
            monthly_revenue=5000.0,
            users_return_regularly=2,
            organic_word_of_mouth=2,
            founder_confidence=2,
            monthly_visitors=2000,
        )
        scores = compute_scores(data)
        state = classify_state(scores)
        assert state.number == 4

    def test_spend_no_revenue_returns_state_5(self):
        data = make_assessment(
            current_ad_spend=500.0,
            monthly_revenue=0.0,
            visitor_to_signup_rate=1.0,
            activation_to_paid_rate=1.0,
        )
        scores = compute_scores(data)
        state = classify_state(scores)
        assert state.number == 5

    def test_empty_data_returns_state_1_or_2(self):
        data = make_assessment()
        scores = compute_scores(data)
        state = classify_state(scores)
        assert state.number in [1, 2]
