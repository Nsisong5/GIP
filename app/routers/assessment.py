from fastapi import APIRouter, Depends, Request, Form, status
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.assessment import Assessment
from ..models.result import Result
from ..schemas.assessment import AssessmentCreate
from ..engine.scorer import compute_scores
from ..engine.classifier import classify_state
from .auth import get_current_user
from ..models.user import User

router = APIRouter(prefix="/assessment", tags=["assessment"])
templates = Jinja2Templates(directory="app/templates")

@router.get("/step/1", response_class=HTMLResponse)
async def step1(request: Request, user: User = Depends(get_current_user)):
    return templates.TemplateResponse("assessment/step1_traffic.html", {"request": request, "user": user})

@router.post("/step/1")
async def step1_post(
    request: Request,
    monthly_visitors: str = Form(None),
    traffic_source_organic: str = Form(None),
    traffic_source_referral: str = Form(None),
    traffic_source_direct: str = Form(None),
    user: User = Depends(get_current_user)
):
    request.session["step1"] = {
        "monthly_visitors": monthly_visitors,
        "traffic_source_organic": traffic_source_organic,
        "traffic_source_referral": traffic_source_referral,
        "traffic_source_direct": traffic_source_direct,
    }
    return RedirectResponse(url="/assessment/step/2", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/step/2", response_class=HTMLResponse)
async def step2(request: Request, user: User = Depends(get_current_user)):
    return templates.TemplateResponse("assessment/step2_conversion.html", {"request": request, "user": user})

@router.post("/step/2")
async def step2_post(
    request: Request,
    visitor_to_signup_rate: str = Form(None),
    signup_to_activation_rate: str = Form(None),
    activation_to_paid_rate: str = Form(None),
    user: User = Depends(get_current_user)
):
    request.session["step2"] = {
        "visitor_to_signup_rate": visitor_to_signup_rate,
        "signup_to_activation_rate": signup_to_activation_rate,
        "activation_to_paid_rate": activation_to_paid_rate,
    }
    return RedirectResponse(url="/assessment/step/3", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/step/3", response_class=HTMLResponse)
async def step3(request: Request, user: User = Depends(get_current_user)):
    return templates.TemplateResponse("assessment/step3_revenue.html", {"request": request, "user": user})

@router.post("/step/3")
async def step3_post(
    request: Request,
    estimated_ltv: str = Form(None),
    estimated_cac: str = Form(None),
    monthly_revenue: str = Form(None),
    current_ad_spend: str = Form(None),
    user: User = Depends(get_current_user)
):
    request.session["step3"] = {
        "estimated_ltv": estimated_ltv,
        "estimated_cac": estimated_cac,
        "monthly_revenue": monthly_revenue,
        "current_ad_spend": current_ad_spend,
    }
    return RedirectResponse(url="/assessment/step/4", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/step/4", response_class=HTMLResponse)
async def step4(request: Request, user: User = Depends(get_current_user)):
    return templates.TemplateResponse("assessment/step4_qualitative.html", {"request": request, "user": user})

@router.post("/step/4")
async def step4_post(
    request: Request,
    users_return_regularly: str = Form(None),
    organic_word_of_mouth: str = Form(None),
    founder_confidence: str = Form(None),
    business_category: str = Form(None),
    product_stage: str = Form(None),
    user: User = Depends(get_current_user)
):
    request.session["step4"] = {
        "users_return_regularly": users_return_regularly,
        "organic_word_of_mouth": organic_word_of_mouth,
        "founder_confidence": founder_confidence,
        "business_category": business_category,
        "product_stage": product_stage,
    }
    return RedirectResponse(url="/assessment/submit", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/submit")
async def submit(
    request: Request, 
    user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    raw_data = {}
    for step in ["step1", "step2", "step3", "step4"]:
        raw_data.update(request.session.get(step, {}))
    
    # Convert empty strings to None
    clean_data = {k: (v if v != "" and v is not None else None) for k, v in raw_data.items()}
    
    try:
        validated_data = AssessmentCreate(**clean_data)
    except Exception as e:
        return RedirectResponse(url="/assessment/step/1", status_code=status.HTTP_303_SEE_OTHER)
    
    # Save Assessment
    assessment = Assessment(
        user_id=user.id,
        **validated_data.model_dump()
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    
    # Calculate scores and classify state
    scores = compute_scores(validated_data)
    state = classify_state(scores)
    
    # Generate personalised output
    from ..engine.output_builder import build_output
    output = build_output(state, scores, validated_data)
    
    # Save Result
    result = Result(
        assessment_id=assessment.id,
        signal_strength_score=scores.signal_strength,
        economic_viability_score=scores.economic_viability,
        data_confidence_score=scores.data_confidence,
        growth_state=state.number,
        growth_state_label=state.label,
        decision_output=output,
        simulation_data=None, # To be implemented in Phase 4
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    
    # Clear session
    for step in ["step1", "step2", "step3", "step4"]:
        request.session.pop(step, None)
        
    return RedirectResponse(url=f"/results/{result.id}", status_code=status.HTTP_303_SEE_OTHER)
