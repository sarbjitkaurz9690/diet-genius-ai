"""FastAPI backend. Run: uvicorn main:app --reload  (website at /, API docs at /docs)"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from calculator import Profile, Targets, calculate_targets
from meal_planner import WeekPlan, generate_plan

app = FastAPI(title="AI Diet Planner")

DISCLAIMER = "This is general information, not medical advice. Consult a professional."
INDEX = Path(__file__).parent / "index.html"


@app.get("/")
def home():
    return FileResponse(INDEX)


@app.get("/health")
def health():
    return {"status": "ok", "disclaimer": DISCLAIMER}


@app.post("/targets", response_model=Targets)
def targets(profile: Profile):
    return calculate_targets(profile)


@app.post("/plan", response_model=WeekPlan)
def plan(profile: Profile):
    t = calculate_targets(profile)
    try:
        return generate_plan(profile, t)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
