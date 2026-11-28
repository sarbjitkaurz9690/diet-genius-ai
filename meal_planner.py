"""Generates a 7-day meal plan with an LLM and validates the output."""
import json
import re

import anthropic
from pydantic import BaseModel

from calculator import Profile, Targets

MODEL = "claude-sonnet-5-5"
client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from environment


class Meal(BaseModel):
    name: str
    ingredients: list[str]
    calories: int
    protein_g: int
    carbs_g: int
    fat_g: int


class DayPlan(BaseModel):
    day: str
    meals: list[Meal]


class WeekPlan(BaseModel):
    days: list[DayPlan]


def build_prompt(p: Profile, t: Targets) -> str:
    return f"""Create a 7-day meal plan (breakfast, lunch, dinner, snack each day).

Daily targets: {t.calories} kcal, {t.protein_g}g protein, {t.carbs_g}g carbs, {t.fat_g}g fat.
Diet type: {p.diet_type}
Allergies (must NEVER appear): {", ".join(p.allergies) or "none"}

Return ONLY valid JSON, no markdown, in this shape:
{{"days": [{{"day": "Monday", "meals": [{{"name": "...", "ingredients": ["..."],
"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0}}]}}]}}"""


def generate_plan(p: Profile, t: Targets) -> WeekPlan:
    response = client.messages.create(
        model=MODEL,
        max_tokens=6000,
        messages=[{"role": "user", "content": build_prompt(p, t)}],
    )
    text = response.content[0].text
    text = re.sub(r"```json|```", "", text).strip()
    plan = WeekPlan(**json.loads(text))
    check_allergies(plan, p.allergies)
    return plan


def check_allergies(plan: WeekPlan, allergies: list[str]) -> None:
    """Safety net: reject any plan that mentions an allergen."""
    banned = [a.lower() for a in allergies]
    for day in plan.days:
        for meal in day.meals:
            text = (meal.name + " " + " ".join(meal.ingredients)).lower()
            for a in banned:
                if a in text:
                    raise ValueError(f"Allergen '{a}' found in {meal.name}")
