"""Free meal planner: no API key needed. Builds a 7-day plan from a built-in meal list."""
import random

from pydantic import BaseModel

from calculator import Profile, Targets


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


# (name, ingredients, calories, protein, carbs, fat, diet, allergens) for 1 serving
# diet: "vegan", "vegetarian" or "nonveg"
MEALS = {
    "breakfast": [
        ("Oats with banana and almonds", ["oats", "banana", "almonds", "milk or water"], 380, 12, 58, 12, "vegan", ["almond", "nuts"]),
        ("Vegetable poha with peanuts", ["flattened rice", "onion", "peas", "peanuts"], 350, 8, 55, 11, "vegan", ["peanut", "nuts"]),
        ("Besan chilla with mint chutney", ["gram flour", "onion", "tomato", "mint"], 320, 16, 38, 10, "vegan", []),
        ("Paneer paratha with curd", ["wheat flour", "paneer", "curd"], 480, 18, 50, 22, "vegetarian", ["milk", "dairy", "wheat", "gluten"]),
        ("Curd with fruit and chia seeds", ["curd", "seasonal fruit", "chia seeds"], 300, 15, 38, 9, "vegetarian", ["milk", "dairy"]),
        ("Masala omelette with 2 toast", ["eggs", "onion", "tomato", "whole wheat bread"], 360, 20, 30, 17, "nonveg", ["egg", "wheat", "gluten"]),
    ],
    "lunch": [
        ("Dal tadka with brown rice and salad", ["lentils", "brown rice", "cucumber", "tomato"], 520, 20, 85, 11, "vegan", []),
        ("Rajma with rice", ["kidney beans", "rice", "onion", "tomato"], 540, 20, 90, 9, "vegan", []),
        ("Chole with 2 roti", ["chickpeas", "whole wheat roti", "onion"], 550, 20, 85, 14, "vegan", ["wheat", "gluten"]),
        ("Paneer bhurji with 2 roti", ["paneer", "whole wheat roti", "onion", "tomato"], 560, 28, 48, 27, "vegetarian", ["milk", "dairy", "wheat", "gluten"]),
        ("Chicken curry with rice and salad", ["chicken", "rice", "onion", "cucumber"], 600, 40, 70, 16, "nonveg", []),
        ("Grilled fish with rice and vegetables", ["fish", "rice", "mixed vegetables"], 520, 38, 60, 14, "nonveg", ["fish"]),
    ],
    "dinner": [
        ("Mixed vegetable curry with 2 roti", ["mixed vegetables", "whole wheat roti"], 430, 12, 65, 14, "vegan", ["wheat", "gluten"]),
        ("Moong dal khichdi with vegetables", ["moong dal", "rice", "mixed vegetables"], 420, 18, 68, 8, "vegan", []),
        ("Tofu stir-fry with rice", ["tofu", "mixed vegetables", "rice"], 470, 24, 58, 15, "vegan", ["soy"]),
        ("Palak paneer with 2 roti", ["spinach", "paneer", "whole wheat roti"], 520, 24, 48, 26, "vegetarian", ["milk", "dairy", "wheat", "gluten"]),
        ("Grilled chicken with sauteed vegetables and roti", ["chicken", "mixed vegetables", "whole wheat roti"], 480, 42, 38, 16, "nonveg", ["wheat", "gluten"]),
        ("Egg curry with 2 roti", ["eggs", "onion", "tomato", "whole wheat roti"], 480, 26, 42, 22, "nonveg", ["egg", "wheat", "gluten"]),
    ],
    "snack": [
        ("Roasted chana", ["roasted chickpeas"], 180, 10, 27, 4, "vegan", []),
        ("Fruit salad", ["seasonal fruit"], 120, 1, 30, 0, "vegan", []),
        ("Sprouts chaat", ["sprouts", "onion", "tomato", "lemon"], 160, 9, 25, 2, "vegan", []),
        ("Handful of almonds", ["almonds"], 160, 6, 6, 14, "vegan", ["almond", "nuts"]),
        ("Sweet-free lassi", ["curd", "water"], 150, 7, 18, 5, "vegetarian", ["milk", "dairy"]),
        ("2 boiled eggs", ["eggs"], 150, 12, 1, 10, "nonveg", ["egg"]),
    ],
}

SLOT_SHARE = {"breakfast": 0.25, "lunch": 0.35, "dinner": 0.30, "snack": 0.10}
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def allowed_diets(diet_type: str) -> set[str]:
    diet = diet_type.lower()
    if diet == "vegan":
        return {"vegan"}
    if diet == "vegetarian":
        return {"vegan", "vegetarian"}
    return {"vegan", "vegetarian", "nonveg"}


def is_safe(meal: tuple, allergies: list[str]) -> bool:
    """Return False if the meal contains anything the user is allergic to."""
    name, ingredients, allergens = meal[0], meal[1], meal[7]
    blob = " ".join([name] + ingredients + allergens).lower()
    for a in (x.strip().lower() for x in allergies if x.strip()):
        if a in blob or any(tag in a for tag in allergens):
            return False
    return True


def scale(meal: tuple, target_calories: float) -> Meal:
    name, ingredients, cal, protein, carbs, fat, _diet, _allergens = meal
    servings = round(min(max(target_calories / cal, 0.5), 2.5) * 4) / 4
    label = f"{name} ({servings:g} serving{'s' if servings != 1 else ''})"
    return Meal(
        name=label,
        ingredients=ingredients,
        calories=round(cal * servings),
        protein_g=round(protein * servings),
        carbs_g=round(carbs * servings),
        fat_g=round(fat * servings),
    )


def generate_plan(p: Profile, t: Targets) -> WeekPlan:
    diets = allowed_diets(p.diet_type)
    options = {}
    for slot, meals in MEALS.items():
        usable = [m for m in meals if m[6] in diets and is_safe(m, p.allergies)]
        if not usable:
            raise ValueError(f"No safe {slot} options for this diet and allergies.")
        random.shuffle(usable)
        options[slot] = usable

    days = []
    for i, day in enumerate(DAYS):
        meals = []
        for slot, share in SLOT_SHARE.items():
            choice = options[slot][i % len(options[slot])]
            meals.append(scale(choice, t.calories * share))
        days.append(DayPlan(day=day, meals=meals))
    return WeekPlan(days=days)
