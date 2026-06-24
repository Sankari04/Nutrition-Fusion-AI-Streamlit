"""
Calorie and health metrics calculation utilities.
Implements Mifflin-St Jeor equation for BMR and Harris-Benedict for TDEE.
"""

ACTIVITY_MULTIPLIERS = {
    "Sedentary (little or no exercise)": 1.2,
    "Lightly active (1-3 days/week)": 1.375,
    "Moderately active (3-5 days/week)": 1.55,
    "Very active (6-7 days/week)": 1.725,
    "Extra active (very hard exercise)": 1.9,
}

GOAL_ADJUSTMENTS = {
    "Lose weight (0.5 kg/week)": -500,
    "Lose weight (1 kg/week)": -1000,
    "Maintain weight": 0,
    "Gain muscle (lean bulk)": 300,
    "Gain weight (0.5 kg/week)": 500,
}


def calculate_bmr(age: int, height_cm: float, weight_kg: float, gender: str) -> float:
    """
    Calculate Basal Metabolic Rate using Mifflin-St Jeor equation.

    Args:
        age: Age in years
        height_cm: Height in centimetres
        weight_kg: Weight in kilograms
        gender: 'Male' or 'Female'

    Returns:
        BMR in kcal/day
    """
    if gender == "Male":
        return (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    else:
        return (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161


def calculate_tdee(bmr: float, activity_level: str) -> float:
    """
    Calculate Total Daily Energy Expenditure.

    Args:
        bmr: Basal Metabolic Rate (kcal/day)
        activity_level: Activity level string key from ACTIVITY_MULTIPLIERS

    Returns:
        TDEE in kcal/day
    """
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)
    return bmr * multiplier


def calculate_target_calories(tdee: float, goal: str) -> float:
    """
    Apply goal-based adjustment to TDEE.

    Args:
        tdee: Total Daily Energy Expenditure (kcal/day)
        goal: Goal string key from GOAL_ADJUSTMENTS

    Returns:
        Target daily calories
    """
    adjustment = GOAL_ADJUSTMENTS.get(goal, 0)
    return max(tdee + adjustment, 1200)


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """
    Calculate Body Mass Index.

    Args:
        weight_kg: Weight in kilograms
        height_cm: Height in centimetres

    Returns:
        BMI value
    """
    height_m = height_cm / 100
    return weight_kg / (height_m ** 2)


def get_bmi_category(bmi: float) -> tuple[str, str]:
    """
    Return BMI category label and associated colour.

    Args:
        bmi: Body Mass Index value

    Returns:
        Tuple of (category_label, hex_colour)
    """
    if bmi < 18.5:
        return "Underweight", "#60a5fa"
    elif bmi < 25.0:
        return "Normal weight", "#22c55e"
    elif bmi < 30.0:
        return "Overweight", "#f59e0b"
    else:
        return "Obese", "#ef4444"


def calculate_macros(target_calories: float, goal: str) -> dict[str, float]:
    """
    Calculate recommended macronutrient targets in grams.

    Args:
        target_calories: Daily calorie target
        goal: User's health goal

    Returns:
        Dict with protein_g, carbs_g, fat_g
    """
    if "Lose" in goal:
        protein_pct, carbs_pct, fat_pct = 0.35, 0.40, 0.25
    elif "Gain muscle" in goal:
        protein_pct, carbs_pct, fat_pct = 0.30, 0.45, 0.25
    else:
        protein_pct, carbs_pct, fat_pct = 0.25, 0.50, 0.25

    return {
        "protein_g": round((target_calories * protein_pct) / 4, 1),
        "carbs_g": round((target_calories * carbs_pct) / 4, 1),
        "fat_g": round((target_calories * fat_pct) / 9, 1),
    }


def calculate_ideal_weight(height_cm: float, gender: str) -> float:
    """
    Calculate ideal body weight using Devine formula.

    Args:
        height_cm: Height in centimetres
        gender: 'Male' or 'Female'

    Returns:
        Ideal weight in kilograms
    """
    height_in = height_cm / 2.54
    if gender == "Male":
        return 50 + 2.3 * max(0, height_in - 60)
    else:
        return 45.5 + 2.3 * max(0, height_in - 60)
