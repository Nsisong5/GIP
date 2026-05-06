import pytest
from app.schemas.assessment import AssessmentCreate
from app.engine.scorer import compute_scores
from app.engine.classifier import classify_state
from app.engine.output_builder import build_output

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

def test_output_builder_state_1():
    data = make_assessment()
    scores = compute_scores(data)
    state = classify_state(scores)
    output = build_output(state, scores, data)
    
    assert output["decision"] == "Do not run paid ads."
    assert output["experiment_spec"] is None

def test_output_builder_state_4():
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
    output = build_output(state, scores, data)
    
    assert output["decision"] == "You are ready to run a paid experiment."
    assert "$100.0" in output["priority_action"]
    assert "6.0x" in output["priority_action"]
    assert output["experiment_spec"]["type"] == "paid_acquisition"
    assert "120.0" in output["experiment_spec"]["success_criterion"]

def test_output_builder_state_5():
    data = make_assessment(
        current_ad_spend=1000.0,
        monthly_revenue=500.0,
        visitor_to_signup_rate=1.0,
        activation_to_paid_rate=1.0,
    )
    scores = compute_scores(data)
    state = classify_state(scores)
    output = build_output(state, scores, data)
    
    assert output["decision"] == "Stop current ad spend immediately."
    assert "$1000.0/month" in output["priority_action"]
    assert "$500.0" in output["priority_action"]
    assert output["experiment_spec"]["type"] == "funnel_audit"
