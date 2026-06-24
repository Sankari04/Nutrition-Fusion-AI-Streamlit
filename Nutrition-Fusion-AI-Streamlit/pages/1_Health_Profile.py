"""
Health Profile Page
Collects user personal health information and persists it to session state.
"""

import streamlit as st
from utils.calorie_calculator import (
    calculate_bmr,
    calculate_tdee,
    calculate_target_calories,
    calculate_bmi,
    get_bmi_category,
    calculate_macros,
    calculate_ideal_weight,
    ACTIVITY_MULTIPLIERS,
    GOAL_ADJUSTMENTS,
)

st.set_page_config(page_title="Health Profile — Nutrition Fusion AI", page_icon="👤", layout="wide")

# Ensure session state keys exist
if "profile_saved" not in st.session_state:
    st.session_state.profile_saved = False
if "user_profile" not in st.session_state:
    st.session_state.user_profile = {}

st.title("👤 Health Profile")
st.caption("Enter your personal details to unlock personalised calorie targets and AI recommendations.")
st.divider()

saved = st.session_state.user_profile

col_form, col_preview = st.columns([1, 1])

with col_form:
    st.subheader("Personal Information")

    name = st.text_input("Your Name", value=saved.get("name", ""), placeholder="e.g. Alex Smith")

    col_age, col_gender = st.columns(2)
    with col_age:
        age = st.number_input("Age (years)", min_value=10, max_value=100, value=int(saved.get("age", 25)), step=1)
    with col_gender:
        gender = st.selectbox("Gender", ["Male", "Female"], index=0 if saved.get("gender", "Male") == "Male" else 1)

    st.subheader("Body Measurements")
    col_h, col_w = st.columns(2)
    with col_h:
        height_cm = st.number_input(
            "Height (cm)", min_value=100.0, max_value=250.0,
            value=float(saved.get("height_cm", 170.0)), step=0.5
        )
    with col_w:
        weight_kg = st.number_input(
            "Weight (kg)", min_value=30.0, max_value=300.0,
            value=float(saved.get("weight_kg", 70.0)), step=0.5
        )

    st.subheader("Activity & Goal")
    activity_options = list(ACTIVITY_MULTIPLIERS.keys())
    saved_activity = saved.get("activity_level", activity_options[2])
    activity_idx = activity_options.index(saved_activity) if saved_activity in activity_options else 2
    activity_level = st.selectbox("Activity Level", activity_options, index=activity_idx)

    goal_options = list(GOAL_ADJUSTMENTS.keys())
    saved_goal = saved.get("goal", goal_options[2])
    goal_idx = goal_options.index(saved_goal) if saved_goal in goal_options else 2
    goal = st.selectbox("Health Goal", goal_options, index=goal_idx)

    st.divider()
    if st.button("💾 Save Profile", use_container_width=True, type="primary"):
        bmr = calculate_bmr(age, height_cm, weight_kg, gender)
        tdee = calculate_tdee(bmr, activity_level)
        target_calories = calculate_target_calories(tdee, goal)
        bmi = calculate_bmi(weight_kg, height_cm)
        bmi_category, bmi_colour = get_bmi_category(bmi)
        macros = calculate_macros(target_calories, goal)
        ideal_weight = calculate_ideal_weight(height_cm, gender)

        st.session_state.user_profile = {
            "name": name or "User",
            "age": age,
            "gender": gender,
            "height_cm": height_cm,
            "weight_kg": weight_kg,
            "activity_level": activity_level,
            "goal": goal,
            "bmr": bmr,
            "tdee": tdee,
            "target_calories": target_calories,
            "bmi": bmi,
            "bmi_category": bmi_category,
            "bmi_colour": bmi_colour,
            "ideal_weight": ideal_weight,
            **macros,
        }
        st.session_state.profile_saved = True
        st.success(f"✅ Profile saved for {name or 'User'}!")
        st.rerun()


with col_preview:
    if st.session_state.profile_saved:
        import plotly.graph_objects as go
        profile = st.session_state.user_profile

        st.subheader("📊 Your Health Metrics")

        m1, m2 = st.columns(2)
        m1.metric("BMI", f"{profile['bmi']:.1f}", profile["bmi_category"])
        m2.metric("Ideal Weight", f"{profile['ideal_weight']:.1f} kg",
                  f"{profile['weight_kg'] - profile['ideal_weight']:+.1f} kg vs current")

        m3, m4 = st.columns(2)
        m3.metric("BMR", f"{profile['bmr']:.0f} kcal/day", "at rest")
        m4.metric("TDEE", f"{profile['tdee']:.0f} kcal/day", "with activity")

        st.metric("🎯 Daily Calorie Target", f"{profile['target_calories']:.0f} kcal")

        st.subheader("Macro Targets")
        macro_data = {
            "Macronutrient": ["Protein", "Carbohydrates", "Fat"],
            "Grams": [profile["protein_g"], profile["carbs_g"], profile["fat_g"]],
            "Calories": [
                round(profile["protein_g"] * 4),
                round(profile["carbs_g"] * 4),
                round(profile["fat_g"] * 9),
            ],
        }
        import pandas as pd
        st.dataframe(
            pd.DataFrame(macro_data),
            use_container_width=True,
            hide_index=True,
        )

        # BMI gauge
        st.subheader("BMI Gauge")
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=profile["bmi"],
            title={"text": f"BMI — {profile['bmi_category']}", "font": {"color": "#f8fafc"}},
            gauge={
                "axis": {"range": [10, 40], "tickcolor": "#f8fafc"},
                "bar": {"color": profile["bmi_colour"]},
                "steps": [
                    {"range": [10, 18.5], "color": "#93c5fd"},
                    {"range": [18.5, 25], "color": "#86efac"},
                    {"range": [25, 30], "color": "#fcd34d"},
                    {"range": [30, 40], "color": "#fca5a5"},
                ],
                "threshold": {
                    "line": {"color": "white", "width": 3},
                    "thickness": 0.75,
                    "value": profile["bmi"],
                },
            },
        ))
        fig.update_layout(
            height=280,
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f8fafc",
            margin=dict(l=20, r=20, t=40, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("👈 Fill in your details and click **Save Profile** to see your health metrics here.")

        # Placeholder illustration
        st.markdown("""
### What you'll get after saving:
- **BMI** with category and ideal weight
- **BMR** (calories burned at rest)
- **TDEE** (total daily energy expenditure)
- **Daily calorie target** aligned to your goal
- **Macro breakdown** (protein, carbs, fat in grams)
- **Interactive BMI gauge chart**
""")
