"""Calorie and macro calculations (Mifflin-St Jeor)."""
from pydantic import BaseModel, Field

ACTIVITY = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}
GOAL_ADJUSTMENT = {"lose": -0.20, "maintain": 0.0, "gain": 0.10}
MIN_CALORIES = {"male": 1500, "female": 1200}  # safety floor


class Profile(BaseModel):
    age: int = Field(ge=18, le=90)
    sex: str = Field(pattern="^(male|female)$")
    height_cm: float = Field(gt=100, lt=250)
    weight_kg: float = Field(gt=30, lt=300)
    activity: str = Field(pattern="^(sedentary|light|moderate|active|very_active)$")
    goal: str = Field(pattern="^(lose|maintain|gain)$")
    diet_type: str = "none"  # vegetarian, vegan, halal, keto...
    allergies: list[str] = []


class Targets(BaseModel):
    bmr: int
    tdee: int
    calories: int
    protein_g: int
    carbs_g: int
    fat_g: int


def bmr(p: Profile) -> float:
    base = 10 * p.weight_kg + 6.25 * p.height_cm - 5 * p.age
    return base + 5 if p.sex == "male" else base - 161


def calculate_targets(p: Profile) -> Targets:
    b = bmr(p)
    tdee = b * ACTIVITY[p.activity]
    calories = max(tdee * (1 + GOAL_ADJUSTMENT[p.goal]), MIN_CALORIES[p.sex])

    protein_per_kg = 1.6 if p.goal == "maintain" else 1.8
    protein_g = protein_per_kg * p.weight_kg
    fat_g = calories * 0.25 / 9
    carbs_g = (calories - protein_g * 4 - fat_g * 9) / 4

    return Targets(
        bmr=round(b),
        tdee=round(tdee),
        calories=round(calories),
        protein_g=round(protein_g),
        carbs_g=round(max(carbs_g, 0)),
        fat_g=round(fat_g),
    )
