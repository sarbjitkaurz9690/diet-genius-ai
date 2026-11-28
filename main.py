"""FastAPI backend. Run: uvicorn main:app --reload  (docs at /docs)"""
from fastapi import FastAPI, HTTPException

from calculator import Profile, Targets, calculate_targets
from meal_planner import WeekPlan, generate_plan

app = FastAPI(title="AI Diet Planner")

DISCLAIMER = "This is general information, not medical advice. Consult a professional."


@app.get("/")
def root():
    return {"status": "ok", "disclaimer": DISCLAIMER}


@app.post("/targets", response_model=Targets)
def targets(profile: Profile):
    return calculate_targets(profile)


@app.post("/plan", response_model=WeekPlan)
def plan(profile: Profile):
    t = calculate_targets(profile)
    for _ in range(2):  # retry once if the model returns bad output
        try:
            return generate_plan(profile, t)
        except Exception as e:
            last_error = e
    raise HTTPException(status_code=502, detail=f"Plan generation failed: {last_error}")
