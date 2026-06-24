"""
Nutrition advice generation utilities.
Wraps IBM Granite calls with structured recommendation logic.
"""

from utils.ibm_granite import IBMGraniteClient


def get_recommendations(food_analysis: dict, user_profile: dict, granite_client: IBMGraniteClient) -> str:
    """
    Generate personalised food recommendations from IBM Granite.

    Args:
        food_analysis: Nutritional data dict from food analyzer
        user_profile: User health profile dict
        granite_client: Configured IBMGraniteClient instance

    Returns:
        Markdown-formatted recommendations string
    """
    return granite_client.get_recommendations(food_analysis, user_profile)


def get_daily_meal_plan(user_profile: dict, granite_client: IBMGraniteClient) -> str:
    """
    Generate a one-day personalised meal plan from IBM Granite.

    Args:
        user_profile: User health profile dict
        granite_client: Configured IBMGraniteClient instance

    Returns:
        Markdown-formatted meal plan string
    """
    return granite_client.get_daily_meal_plan(user_profile)


def get_general_nutrition_tip(goal: str, granite_client: IBMGraniteClient) -> str:
    """
    Generate a short, goal-specific nutrition tip.

    Args:
        goal: User's health goal string
        granite_client: Configured IBMGraniteClient instance

    Returns:
        Plain-text tip string
    """
    prompt = f"""You are a certified nutritionist.
Give one concise, practical nutrition tip (2-3 sentences) for someone whose goal is: {goal}
Be specific, actionable, and evidence-based. No bullet points — just a short paragraph."""
    return granite_client.generate(prompt, max_new_tokens=150, temperature=0.7)


GENERAL_TIPS_BY_GOAL = {
    "Lose weight (0.5 kg/week)": [
        "Create a moderate calorie deficit of ~500 kcal/day — drastic cuts slow metabolism.",
        "Prioritise protein at every meal to preserve muscle mass during weight loss.",
        "Fill half your plate with non-starchy vegetables to stay full with fewer calories.",
        "Track your food for at least 2 weeks to identify hidden calorie sources.",
    ],
    "Lose weight (1 kg/week)": [
        "A 1 kg/week deficit is aggressive — ensure you meet minimum protein needs (1.6–2g/kg body weight).",
        "Avoid liquid calories: juices, sodas, and alcohol add up quickly.",
        "Plan and prep meals ahead to avoid impulsive, high-calorie food choices.",
        "Monitor your energy levels — if you feel fatigued, consider a less aggressive deficit.",
    ],
    "Maintain weight": [
        "Focus on food quality rather than strict calorie counting for long-term maintenance.",
        "Aim for 80/20 nutrition: 80% whole foods, 20% flexibility for enjoyment.",
        "Regular meal timing helps regulate hunger hormones and prevents overeating.",
        "Stay hydrated — thirst is often mistaken for hunger.",
    ],
    "Gain muscle (lean bulk)": [
        "Consume 1.6–2.2g of protein per kg of body weight to maximise muscle protein synthesis.",
        "Time your carbohydrate intake around workouts for optimal energy and recovery.",
        "A small calorie surplus (200–300 kcal) minimises fat gain during bulking.",
        "Include creatine monohydrate (5g/day) — the most evidence-backed muscle-building supplement.",
    ],
    "Gain weight (0.5 kg/week)": [
        "Add calorie-dense, nutrient-rich foods: nuts, avocado, olive oil, whole milk, oats.",
        "Eat 5–6 smaller meals throughout the day if three large meals feel overwhelming.",
        "Liquid calories (smoothies, milk-based shakes) can help hit your calorie target more easily.",
        "Prioritise compound strength exercises to channel extra calories into muscle, not fat.",
    ],
}


def get_static_tips(goal: str) -> list[str]:
    """
    Return a list of static nutrition tips for a given goal.

    Args:
        goal: User's health goal string

    Returns:
        List of tip strings (empty if goal not found)
    """
    return GENERAL_TIPS_BY_GOAL.get(goal, [])
