from app.engine.scorer import Scores
from app.engine.classifier import GrowthState
from app.schemas.assessment import AssessmentCreate

def build_output(state: GrowthState, scores: Scores, data: AssessmentCreate) -> dict:
    """
    Public entry point for generating personalised decision output.
    """
    builders = {
        1: _build_state_1,
        2: _build_state_2,
        3: _build_state_3,
        4: _build_state_4,
        5: _build_state_5
    }
    output = builders[state.number](scores, data)
    output["description"] = state.description
    return output

def _build_state_1(scores: Scores, data: AssessmentCreate) -> dict:
    priority_action = (
        "Your data does not yet show clear evidence that people want this product enough to pay for it. "
        "Before spending any money on acquisition, focus entirely on talking directly to potential customers. "
        "Run five to ten founder interviews this week. Your goal is to find one person who says they would be "
        "genuinely upset if your product disappeared. Until you have that, advertising will only amplify an unproven message."
    )
    if data.activation_to_paid_rate is not None:
        priority_action += f" Your current paid conversion rate of {data.activation_to_paid_rate}% suggests the product is not yet solving the problem compellingly enough."

    return {
        "decision": "Do not run paid ads.",
        "decision_colour": "gray",
        "priority_action": priority_action,
        "risk_framing": (
            "Running paid ads now would be spending money to confirm that your message does not resonate. "
            "You would exhaust budget without learning anything you could not learn for free through direct conversations."
        ),
        "experiment_spec": None
    }

def _build_state_2(scores: Scores, data: AssessmentCreate) -> dict:
    priority_action = (
        "You have early signs of interest but not enough consistent signal to justify paid spend. "
        "Your most valuable next move is to sharpen what is working organically."
    )
    if data.visitor_to_signup_rate is not None:
        priority_action += f" Your visitor-to-signup rate is {data.visitor_to_signup_rate}%."
        if data.visitor_to_signup_rate < 3.0:
            priority_action += " This is below the SaaS baseline of 3%. Rewrite your landing page headline to state exactly who this is for and what problem it solves in one sentence."
        else:
            priority_action += " This is at or above baseline — your messaging is working. Now focus on improving your activation rate."
    
    if data.signup_to_activation_rate is not None:
        priority_action += f" Your sign-up to activation rate is {data.signup_to_activation_rate}%."
        if data.signup_to_activation_rate < 20.0:
            priority_action += " Getting users to their first meaningful moment in the product is your highest-leverage improvement right now."

    return {
        "decision": "Do not run paid ads yet.",
        "decision_colour": "blue",
        "priority_action": priority_action,
        "risk_framing": "Paying for traffic before your funnel can convert it means you will spend money to fill a leaking bucket. Fix the leaks first.",
        "experiment_spec": {
            "type": "organic_conversion",
            "action": "Rewrite your landing page headline and run it for two weeks against 200 organic visitors. Measure visitor-to-signup rate.",
            "success_criterion": "Visitor-to-signup rate improves by at least 1.5 percentage points.",
            "timeline": "2 weeks / minimum 200 visitors",
            "kill_criterion": "No improvement after 200 visitors — test a different value proposition instead."
        }
    }

def _build_state_3(scores: Scores, data: AssessmentCreate) -> dict:
    base_action = "Your conversion signal is strong — people want this product. But your economics are not yet ready for paid traffic. "
    if data.estimated_ltv and data.estimated_cac and data.estimated_cac > 0:
        ratio = round(data.estimated_ltv / data.estimated_cac, 1)
        base_action += f"Your current LTV to CAC ratio is {ratio}x. You need at least 3x before paid acquisition is sustainable. "
        if ratio < 1.0:
            base_action += "At this ratio, every paid customer costs you more than they generate. Paid ads would accelerate losses, not growth. "
    
    if data.activation_to_paid_rate is not None:
        base_action += f"Your activation-to-paid rate is currently {data.activation_to_paid_rate}%. "
        if data.activation_to_paid_rate < 10.0:
            base_action += "A 5 percentage point improvement here would significantly change your unit economics picture. Consider testing a simplified pricing page or a time-limited conversion offer."
    
    base_risk = "If you run paid ads in your current state, you will acquire customers at a cost that exceeds the value they generate. "
    if data.estimated_ltv and data.estimated_cac and data.estimated_cac > 0 and data.estimated_ltv < data.estimated_cac:
        base_risk += f"Concretely: you are spending ${data.estimated_cac} to acquire a customer worth ${data.estimated_ltv}. Every ad click makes this worse."
    else:
        base_risk += "You will spend capital to confirm the business model is broken — and have less left to fix it."

    return {
        "decision": "Do not run paid ads yet.",
        "decision_colour": "orange",
        "priority_action": base_action,
        "risk_framing": base_risk,
        "experiment_spec": {
            "type": "conversion_optimisation",
            "action": "Run an A/B test on your pricing or conversion page. Variant A is your current page. Variant B removes all options except one and adds a single compelling reason to act now.",
            "success_criterion": "Paid conversion rate improves by 3 or more percentage points within the test window.",
            "timeline": "2 weeks / minimum 200 activation events",
            "kill_criterion": "No improvement after 200 activation events — the problem is earlier in the funnel."
        }
    }

def _build_state_4(scores: Scores, data: AssessmentCreate) -> dict:
    base_action = "Your signal and unit economics support a structured paid acquisition experiment. Do not treat this as a license to spend freely — treat it as a license to run one controlled experiment. "
    if data.estimated_cac is not None:
        base_action += f"Your estimated CAC is ${data.estimated_cac}. "
    if data.estimated_ltv and data.estimated_cac and data.estimated_cac > 0:
        ratio = round(data.estimated_ltv / data.estimated_cac, 1)
        base_action += f"At a {ratio}x LTV:CAC ratio, paid acquisition is mathematically viable. "
    base_action += "Start with a daily budget of no more than $15 on one channel. Run for 5 days. Measure cost per sign-up against your estimated CAC. Do not scale until the experiment confirms the CAC holds at paid traffic volumes."

    return {
        "decision": "You are ready to run a paid experiment.",
        "decision_colour": "green",
        "priority_action": base_action,
        "risk_framing": "The risk here is over-scaling too fast. Founders in State 4 who move from $15/day to $150/day before confirming channel CAC often find the economics break at volume. Run the small experiment first.",
        "experiment_spec": {
            "type": "paid_acquisition",
            "action": "Run a $15/day campaign on one channel (Google Search or Meta, whichever aligns with where your organic traffic originates) targeting your exact customer profile. Use one ad creative and send traffic to your current landing page unchanged.",
            "success_criterion": f"Cost per sign-up stays within {round(data.estimated_cac * 1.2, 0) if data.estimated_cac else 'your estimated CAC'} after 5 days.",
            "timeline": "5 days / minimum $75 total spend",
            "kill_criterion": "Cost per sign-up exceeds 2x your estimated CAC after day 3. Stop the campaign and audit the landing page before resuming."
        }
    }

def _build_state_5(scores: Scores, data: AssessmentCreate) -> dict:
    base_action = "Your signal strength does not yet support the ad spend you are running or planning. Paid traffic is amplifying a funnel that cannot convert it. "
    if data.current_ad_spend and data.current_ad_spend > 0:
        base_action += f"You are currently spending ${data.current_ad_spend}/month on ads. "
    if data.monthly_revenue is not None:
        if data.monthly_revenue == 0:
            base_action += "You are generating zero revenue from this spend. This is the definition of premature scaling. Pause the ads today. "
        elif data.current_ad_spend and data.monthly_revenue < data.current_ad_spend:
            base_action += f"Your monthly revenue of ${data.monthly_revenue} is less than your ad spend of ${data.current_ad_spend}. You are paying more to acquire customers than they generate. "
    base_action += "Redirect this budget toward improving the weakest point in your funnel. Run your assessment again in 30 days after making the improvement."

    return {
        "decision": "Stop current ad spend immediately.",
        "decision_colour": "red",
        "priority_action": base_action,
        "risk_framing": (
            "Continuing to spend on ads in your current state will not fix the underlying problem — it will only exhaust your runway faster. "
            "Every dollar spent on paid traffic right now is a dollar taken from the product improvements that could actually change your situation."
        ),
        "experiment_spec": {
            "type": "funnel_audit",
            "action": "Map every step from first visit to paid conversion. Identify the single step with the highest drop-off rate. Spend the next two weeks improving only that step.",
            "success_criterion": "Drop-off at the weakest funnel step reduces by 20% or more.",
            "timeline": "2 weeks",
            "kill_criterion": "If drop-off does not improve, the problem is product-market fit, not funnel optimisation. Go back to customer interviews."
        }
    }
