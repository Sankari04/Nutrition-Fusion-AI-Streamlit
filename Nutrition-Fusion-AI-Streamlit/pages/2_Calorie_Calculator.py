"""
Calorie Calculator Page
Displays detailed calorie needs, macro breakdown, and weekly projections.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from utils.calorie_calculator import (
    calculate_bmr,
    calculate_tdee,
    calculate_target_calories,
    calculate_bmi,
    get_bmi_category,
    calculate_macros,
    ACTIVITY_MULTIPLIERS,
    GOAL_ADJUSTMENTS,
)

st.set_page_config(page_title="Calorie Calculator — Nutrition Fusion AI", page_icon="🔥", layout="wide")

if "user_profile" not in st.session_state:
    st.session_state.user_profile = {}
if "profile_saved" not in st.session_state:
    st.session_state.profile_saved = False

st.title("🔥 Calorie Calculator")
st.caption("Your precise daily calorie requirements and macronutrient targets.")
st.divider()

# Use saved profile or allow inline entry
if st.session_state.profile_saved:
    profile = st.session_state.user_profile
    st.success(f"Using saved profile for **{profile.get('name', 'User')}**. Edit on the Health Profile page.")
    age = profile["age"]
    gender = profile["gender"]
    height_cm = profile["height_cm"]
    weight_kg = profile["weight_kg"]
    activity_level = profile["activity_level"]
    goal = profile["goal"]
    bmr = profile["bmr"]
    tdee = profile["tdee"]
    target_calories = profile["target_calories"]
    bmi = profile["bmi"]
    bmi_category = profile["bmi_category"]
    macros = {k: profile[k] for k in ("protein_g", "carbs_g", "fat_g")}
else:
    st.info("No saved profile found. Enter your details below for a quick calculation.")
    with st.expander("Quick Calculator", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            age = st.number_input("Age", 10, 100, 25)
            gender = st.selectbox("Gender", ["Male", "Female"])
        with c2:
            height_cm = st.number_input("Height (cm)", 100.0, 250.0, 170.0)
            weight_kg = st.number_input("Weight (kg)", 30.0, 300.0, 70.0)
        with c3:
            activity_level = st.selectbox("Activity Level", list(ACTIVITY_MULTIPLIERS.keys()), index=2)
            goal = st.selectbox("Goal", list(GOAL_ADJUSTMENTS.keys()), index=2)

    bmr = calculate_bmr(age, height_cm, weight_kg, gender)
    tdee = calculate_tdee(bmr, activity_level)
    target_calories = calculate_target_calories(tdee, goal)
    bmi = calculate_bmi(weight_kg, height_cm)
    bmi_category, _ = get_bmi_category(bmi)
    macros = calculate_macros(target_calories, goal)

st.divider()

# ---- Key metrics ----
st.subheader("📈 Your Daily Calorie Needs")
m1, m2, m3, m4 = st.columns(4)
m1.metric("🛌 BMR (at rest)", f"{bmr:.0f} kcal", help="Basal Metabolic Rate — calories burned doing nothing")
m2.metric("🏃 TDEE (with activity)", f"{tdee:.0f} kcal", help="Total Daily Energy Expenditure")
m3.metric("🎯 Target Calories", f"{target_calories:.0f} kcal", help="Adjusted for your goal")
m4.metric("⚖️ BMI", f"{bmi:.1f}", bmi_category)

st.divider()

col_macros, col_chart = st.columns([1, 1])

with col_macros:
    st.subheader("🥩 Macronutrient Targets")
    macro_rows = [
        {"Macro": "🥩 Protein", "Grams": macros["protein_g"], "Calories": round(macros["protein_g"] * 4), "% of Total": round(macros["protein_g"] * 4 / target_calories * 100, 1)},
        {"Macro": "🌾 Carbohydrates", "Grams": macros["carbs_g"], "Calories": round(macros["carbs_g"] * 4), "% of Total": round(macros["carbs_g"] * 4 / target_calories * 100, 1)},
        {"Macro": "🥑 Fat", "Grams": macros["fat_g"], "Calories": round(macros["fat_g"] * 9), "% of Total": round(macros["fat_g"] * 9 / target_calories * 100, 1)},
    ]
    st.dataframe(pd.DataFrame(macro_rows), use_container_width=True, hide_index=True)

    st.subheader("📋 Calorie Breakdown")
    breakdown_rows = [
        {"Category": "Maintenance (TDEE)", "Calories": f"{tdee:.0f} kcal"},
        {"Category": "Goal Adjustment", "Calories": f"{target_calories - tdee:+.0f} kcal"},
        {"Category": "Daily Target", "Calories": f"{target_calories:.0f} kcal"},
        {"Category": "Weekly Deficit/Surplus", "Calories": f"{(target_calories - tdee) * 7:+.0f} kcal"},
        {"Category": "Est. Weight Change/week", "Calories": f"{(target_calories - tdee) * 7 / 7700:.2f} kg"},
    ]
    st.dataframe(pd.DataFrame(breakdown_rows), use_container_width=True, hide_index=True)

with col_chart:
    st.subheader("Macro Distribution")
    fig_pie = go.Figure(data=[go.Pie(
        labels=["Protein", "Carbohydrates", "Fat"],
        values=[macros["protein_g"] * 4, macros["carbs_g"] * 4, macros["fat_g"] * 9],
        hole=0.55,
        marker_colors=["#22c55e", "#3b82f6", "#f59e0b"],
        textinfo="label+percent",
        hovertemplate="%{label}<br>%{value:.0f} kcal<extra></extra>",
    )])
    fig_pie.update_layout(
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f8fafc",
        showlegend=True,
        margin=dict(l=10, r=10, t=10, b=10),
    )
    st.plotly_chart(fig_pie, use_container_width=True)

    # Calorie surplus/deficit bar
    st.subheader("Goal vs Maintenance")
    delta = target_calories - tdee
    fig_bar = go.Figure(go.Bar(
        x=["BMR", "TDEE (maintenance)", "Your target"],
        y=[bmr, tdee, target_calories],
        marker_color=["#60a5fa", "#22c55e", "#f59e0b"],
        text=[f"{bmr:.0f}", f"{tdee:.0f}", f"{target_calories:.0f}"],
        textposition="outside",
    ))
    fig_bar.update_layout(
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#f8fafc",
        yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
        margin=dict(l=10, r=10, t=10, b=10),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

st.divider()

# ---- Weekly calorie plan ----
st.subheader("📅 Weekly Meal Calorie Distribution")
st.caption("A balanced approach — vary intake across the week to prevent metabolic adaptation.")

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
# Vary calories +/- 10% across the week for realistic planning
import random
random.seed(42)
weekly_calories = [round(target_calories * r) for r in [1.0, 0.95, 1.05, 0.92, 1.08, 1.10, 0.90]]

weekly_df = pd.DataFrame({"Day": days, "Calories": weekly_calories})
weekly_df["Protein (g)"] = [round(macros["protein_g"] * r) for r in [1.0, 0.95, 1.05, 0.92, 1.08, 1.10, 0.90]]
weekly_df["Carbs (g)"] = [round(macros["carbs_g"] * r) for r in [1.0, 0.95, 1.05, 0.92, 1.08, 1.10, 0.90]]
weekly_df["Fat (g)"] = [round(macros["fat_g"] * r) for r in [1.0, 0.95, 1.05, 0.92, 1.08, 1.10, 0.90]]

fig_week = px.bar(
    weekly_df, x="Day", y="Calories",
    color="Calories",
    color_continuous_scale=["#3b82f6", "#22c55e", "#f59e0b"],
    text="Calories",
)
fig_week.update_layout(
    height=320,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#f8fafc",
    coloraxis_showscale=False,
    xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
    margin=dict(l=10, r=10, t=10, b=10),
)
fig_week.update_traces(textposition="outside")
st.plotly_chart(fig_week, use_container_width=True)

st.dataframe(weekly_df, use_container_width=True, hide_index=True)

st.divider()
st.caption("Calorie estimates use the Mifflin-St Jeor equation for BMR. Individual results may vary.")
