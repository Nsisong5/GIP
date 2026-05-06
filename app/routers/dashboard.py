from fastapi import APIRouter, Depends, Request, HTTPException, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.assessment import Assessment
from ..models.result import Result
from ..engine.scorer import Scores
from ..engine.classifier import classify_state
from ..engine.simulator import run_simulation
from .auth import get_current_user
from ..models.user import User
from typing import Optional

router = APIRouter(prefix="", tags=["dashboard"])
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    user: Optional[User] = None
    token = request.cookies.get("access_token")
    if token:
        try:
            from ..auth import decode_token
            db = next(get_db())
            user_id = decode_token(token)
            user = db.query(User).filter(User.id == user_id).first()
        except:
            pass
            
    return templates.TemplateResponse("index.html", {"request": request, "user": user})

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    assessments = db.query(Assessment).filter(Assessment.user_id == user.id).order_by(Assessment.created_at.desc()).all()
    
    # Map assessment IDs to their results for easy linking
    results_map = {r.assessment_id: r.id for r in db.query(Result).filter(Result.assessment_id.in_([a.id for a in assessments])).all()}
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request, 
        "user": user, 
        "assessments": assessments,
        "results_map": results_map
    })

@router.get("/results/{result_id}", response_class=HTMLResponse)
async def view_results(result_id: int, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    result = db.query(Result).filter(Result.id == result_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Result not found")
    
    assessment = db.query(Assessment).filter(Assessment.id == result.assessment_id, Assessment.user_id == user.id).first()
    if not assessment:
        raise HTTPException(status_code=403, detail="Not authorized to view these results")

    return templates.TemplateResponse("results/decision.html", {
        "request": request,
        "user": user,
        "result": result,
        "output": result.decision_output,
        "sss": round(result.signal_strength_score * 100),
        "evs": round(result.economic_viability_score * 100),
        "dcs": round(result.data_confidence_score * 100),
    })

@router.get("/assessment/simulate/{result_id}", response_class=HTMLResponse)
async def simulate_get(result_id: int, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    result = db.query(Result).filter(Result.id == result_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Result not found")
    
    assessment = db.query(Assessment).filter(Assessment.id == result.assessment_id, Assessment.user_id == user.id).first()
    if not assessment:
        raise HTTPException(status_code=403, detail="Not authorized to view these results")

    from ..schemas.assessment import AssessmentCreate
    validated = AssessmentCreate(**{
        k: v for k, v in assessment.__dict__.items()
        if not k.startswith('_')
    })

    budget = 500.0
    scenarios = run_simulation(validated, monthly_budget=budget)

    return templates.TemplateResponse("results/simulation.html", {
        "request": request,
        "user": user,
        "result": result,
        "scenarios": scenarios,
        "budget": budget,
        "sss": round(result.signal_strength_score * 100),
        "evs": round(result.economic_viability_score * 100),
        "dcs": round(result.data_confidence_score * 100),
    })

@router.post("/assessment/simulate/{result_id}", response_class=HTMLResponse)
async def simulate_post(
    result_id: int, 
    request: Request, 
    budget: float = Form(...), 
    user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    if budget <= 0 or budget > 100000:
        return RedirectResponse(url=f"/assessment/simulate/{result_id}", status_code=status.HTTP_303_SEE_OTHER)

    result = db.query(Result).filter(Result.id == result_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Result not found")
    
    assessment = db.query(Assessment).filter(Assessment.id == result.assessment_id, Assessment.user_id == user.id).first()
    if not assessment:
        raise HTTPException(status_code=403, detail="Not authorized")

    from ..schemas.assessment import AssessmentCreate
    validated = AssessmentCreate(**{
        k: v for k, v in assessment.__dict__.items()
        if not k.startswith('_')
    })

    scenarios = run_simulation(validated, monthly_budget=budget)

    return templates.TemplateResponse("results/simulation.html", {
        "request": request,
        "user": user,
        "result": result,
        "scenarios": scenarios,
        "budget": budget,
        "sss": round(result.signal_strength_score * 100),
        "evs": round(result.economic_viability_score * 100),
        "dcs": round(result.data_confidence_score * 100),
    })
