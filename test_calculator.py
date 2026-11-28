from calculator import Profile, calculate_targets


def make(**kw):
    base = dict(age=30, sex="male", height_cm=180, weight_kg=80,
                activity="moderate", goal="maintain")
    base.update(kw)
    return Profile(**base)


def test_bmr_male():
    assert calculate_targets(make()).bmr == 1780


def test_lose_is_below_maintain():
    assert calculate_targets(make(goal="lose")).calories < calculate_targets(make()).calories


def test_safety_floor():
    t = calculate_targets(make(sex="female", weight_kg=40, height_cm=150,
                               age=60, activity="sedentary", goal="lose"))
    assert t.calories >= 1200
