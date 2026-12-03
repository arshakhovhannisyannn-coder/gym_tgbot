import pytest

from fitness_coach.calculations import calculate_bmr, calculate_targets
from fitness_coach.constants import ACTIVITY_FACTORS


def original_formula(age, height, weight, gender_is_male, factor):
    """The exact formula from the original main.py, for regression checks."""
    if gender_is_male:
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    tdee = bmr * factor
    protein = weight * 2
    fats = weight * 0.8
    carbs = (tdee - (protein * 4 + fats * 9)) / 4
    return round(tdee), round(protein), round(fats), round(carbs)


def test_bmr_male_and_female():
    assert calculate_bmr(30, 180, 80, "male") == pytest.approx(1780)
    assert calculate_bmr(30, 165, 60, "female") == pytest.approx(1320.25)


@pytest.mark.parametrize("activity", list(ACTIVITY_FACTORS))
@pytest.mark.parametrize("gender", ["male", "female"])
def test_matches_original_formula(activity, gender):
    result = calculate_targets(28, 178, 75, gender, activity)
    expected = original_formula(28, 178, 75, gender == "male", ACTIVITY_FACTORS[activity])
    assert (result.calories, result.protein_g, result.fat_g, result.carbs_g) == expected


def test_known_example():
    # 28 y, 178 cm, 75 kg, male, moderate:
    # BMR = 750 + 1112.5 - 140 + 5 = 1727.5; TDEE = 1727.5 * 1.55 = 2677.6
    result = calculate_targets(28, 178, 75, "male", "moderate")
    assert result.calories == 2678
    assert result.protein_g == 150
    assert result.fat_g == 60
    assert result.carbs_g == round((2677.625 - (150 * 4 + 60 * 9)) / 4)


def test_carbs_never_negative():
    result = calculate_targets(100, 100, 300, "female", "sedentary")
    assert result.carbs_g >= 0


def test_unknown_values_rejected():
    with pytest.raises(ValueError):
        calculate_targets(28, 178, 75, "male", "Moderate")  # label, not key
    with pytest.raises(ValueError):
        calculate_targets(28, 178, 75, "other", "moderate")
