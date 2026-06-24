"""
Nutrition Fusion AI — Main Streamlit Entry Point
A modern AI-powered nutrition analysis and recommendation platform
powered by IBM Granite and Streamlit.
"""

import streamlit as st

st.set_page_config(
    page_title="Nutrition Fusion AI",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

import os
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
    calculate_ideal_weight,
    ACTIVITY_MULTIPLIERS,
    GOAL_ADJUSTMENTS,
)
from utils.ibm_granite import IBMGraniteClient


# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------

def init_session_state():
    defaults = {
        "profile_saved": False,
        "user_profile": {},
        "food_analysis": None,
        "recommendations": None,
        "ibm_api_key": os.getenv("IBM_API_KEY", ""),
        "ibm_project_id": os.getenv("IBM_PROJECT_ID", ""),
        "ibm_region": os.getenv("IBM_REGION", "us-south"),
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()


# ---------------------------------------------------------------------------
# Sidebar — navigation and IBM credentials
# ---------------------------------------------------------------------------

with st.sidebar:
    st.title("🥗 Nutrition Fusion AI")
    st.caption("AI-powered nutrition analysis")
    st.divider()

    st.subheader("⚙️ IBM Granite Settings")
    with st.expander("Configure API Credentials", expanded=not st.session_state.ibm_api_key):
        api_key_input = st.text_input(
            "IBM Cloud API Key",
            value=st.session_state.ibm_api_key,
            type="password",
            help="Your IBM Cloud API key for watsonx.ai",
        )
        project_id_input = st.text_input(
            "watsonx.ai Project ID",
            value=st.session_state.ibm_project_id,
            help="Your IBM watsonx.ai project ID",
        )
        region_input = st.selectbox(
            "Region",
            ["us-south", "eu-gb", "eu-de", "jp-tok", "au-syd"],
            index=["us-south", "eu-gb", "eu-de", "jp-tok", "au-syd"].index(
                st.session_state.ibm_region
            ),
        )
        if st.button("Save Credentials", use_container_width=True):
            st.session_state.ibm_api_key = api_key_input
            st.session_state.ibm_project_id = project_id_input
            st.session_state.ibm_region = region_input
            st.success("Credentials saved!")

    if st.session_state.ibm_api_key and st.session_state.ibm_project_id:
        st.success("✅ IBM Granite connected")
    else:
        st.warning("⚠️ IBM credentials not set — AI features will use estimates")

    st.divider()

    st.subheader("📋 Navigation")
    st.markdown("""
- 🏠 **Home** *(this page)*
- 👤 **Health Profile** — enter your personal data
- 🔥 **Calorie Calculator** — compute your daily needs
- 🤖 **AI Food Analyzer** — analyse a food photo
- 💡 **Healthy Recommendations** — get AI-powered advice
""")

    st.divider()
    if st.session_state.profile_saved:
        profile = st.session_state.user_profile
        st.subheader("👤 Your Profile")
        st.metric("BMI", f"{profile.get('bmi', 0):.1f}", profile.get('bmi_category', ''))
        st.metric("Daily Target", f"{profile.get('target_calories', 0):.0f} kcal")
    else:
        st.info("Complete your Health Profile to unlock personalised insights.")


# ---------------------------------------------------------------------------
# Home page content
# ---------------------------------------------------------------------------

st.title("🥗 Nutrition Fusion AI")
st.subheader("AI-Powered Nutrition Analysis & Personalised Recommendations")

st.markdown("""
Welcome to **Nutrition Fusion AI** — your intelligent nutrition companion powered by **IBM Granite**.
Analyse food images, calculate your daily needs, and receive personalised dietary advice.
""")

# Feature cards
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.info("👤\n\n**Health Profile**\n\nSet up your personal health data including age, weight, height, and fitness goal.")

with col2:
    st.success("🔥\n\n**Calorie Calculator**\n\nGet your precise daily calorie needs and macro targets based on science.")

with col3:
    st.warning("🤖\n\n**AI Food Analyzer**\n\nUpload a food image and get instant nutritional breakdown powered by IBM Granite.")

with col4:
    st.error("💡\n\n**Healthy Recommendations**\n\nReceive personalised meal plans and smarter food alternatives from AI.")

st.divider()

# Quick stats — shown when profile is saved
if st.session_state.profile_saved:
    profile = st.session_state.user_profile
    st.subheader("📊 Your Health Dashboard")

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Daily Calories", f"{profile.get('target_calories', 0):.0f} kcal")
    m2.metric("BMI", f"{profile.get('bmi', 0):.1f}", profile.get("bmi_category", ""))
    m3.metric("Protein Target", f"{profile.get('protein_g', 0):.0f}g")
    m4.metric("Carbs Target", f"{profile.get('carbs_g', 0):.0f}g")
    m5.metric("Fat Target", f"{profile.get('fat_g', 0):.0f}g")

    st.divider()

    # Macro distribution donut chart
    col_chart, col_info = st.columns([1, 1])
    with col_chart:
        st.subheader("Macro Distribution")
        macros = {
            "Protein": profile.get("protein_g", 0) * 4,
            "Carbohydrates": profile.get("carbs_g", 0) * 4,
            "Fat": profile.get("fat_g", 0) * 9,
        }
        fig = go.Figure(data=[go.Pie(
            labels=list(macros.keys()),
            values=list(macros.values()),
            hole=0.5,
            marker_colors=["#22c55e", "#3b82f6", "#f59e0b"],
        )])
        fig.update_layout(
            showlegend=True,
            height=300,
            margin=dict(l=20, r=20, t=20, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#f8fafc",
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_info:
        st.subheader("Your Goal Summary")
        st.markdown(f"""
**Name:** {profile.get('name', 'User')}
**Goal:** {profile.get('goal', '—')}
**Activity:** {profile.get('activity_level', '—')}

| Metric | Value |
|--------|-------|
| BMR | {profile.get('bmr', 0):.0f} kcal/day |
| TDEE | {profile.get('tdee', 0):.0f} kcal/day |
| Target | {profile.get('target_calories', 0):.0f} kcal/day |
| Ideal Weight | {profile.get('ideal_weight', 0):.1f} kg |
""")

else:
    st.subheader("🚀 Get Started")
    st.markdown("""
1. Navigate to **👤 Health Profile** in the sidebar to enter your details
2. Visit **🔥 Calorie Calculator** to see your personalised targets
3. Use **🤖 AI Food Analyzer** to analyse any food photo
4. Explore **💡 Healthy Recommendations** for AI-powered advice

> **Tip:** Add your IBM Granite credentials in the sidebar to unlock full AI features.
""")

    # Demo macro chart
    st.subheader("Sample Nutrition Overview")
    demo_data = pd.DataFrame({
        "Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "Calories": [1850, 2100, 1950, 2200, 1800, 2300, 2000],
        "Protein (g)": [140, 160, 145, 175, 130, 180, 155],
        "Carbs (g)": [220, 260, 235, 280, 215, 295, 245],
    })

    fig = px.line(
        demo_data,
        x="Day",
        y="Calories",
        title="Sample Weekly Calorie Tracking",
        markers=True,
        color_discrete_sequence=["#22c55e"],
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#f8fafc",
        height=300,
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.1)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.1)")
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.caption("Nutrition Fusion AI — Powered by IBM Granite · Built with Streamlit")
