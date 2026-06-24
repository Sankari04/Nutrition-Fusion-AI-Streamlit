"""
AI Food Analyzer Page
Upload a food image, analyse it with IBM Granite, and display the nutritional breakdown.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from PIL import Image

from utils.ibm_granite import IBMGraniteClient
from utils.food_analyzer import analyze_food_image, get_health_score, get_image_stats, preprocess_image

st.set_page_config(page_title="AI Food Analyzer — Nutrition Fusion AI", page_icon="🤖", layout="wide")

# Session state defaults
for key, default in [
    ("user_profile", {}),
    ("profile_saved", False),
    ("food_analysis", None),
    ("ibm_api_key", ""),
    ("ibm_project_id", ""),
    ("ibm_region", "us-south"),
]:
    if key not in st.session_state:
        st.session_state[key] = default

st.title("🤖 AI Food Analyzer")
st.caption("Upload a food photo and receive an instant AI-powered nutritional breakdown from IBM Granite.")
st.divider()

# Build the Granite client
granite = IBMGraniteClient(
    api_key=st.session_state.ibm_api_key,
    project_id=st.session_state.ibm_project_id,
    region=st.session_state.ibm_region,
)

col_upload, col_result = st.columns([1, 1])

with col_upload:
    st.subheader("📸 Upload Food Image")
    uploaded_file = st.file_uploader(
        "Choose a food image",
        type=["jpg", "jpeg", "png", "webp"],
        help="Upload a clear photo of your food for best results.",
    )

    food_override = st.text_input(
        "Or describe the food manually",
        placeholder="e.g. Grilled chicken with rice and salad",
        help="Type a description instead of — or in addition to — an image upload.",
    )

    use_profile = st.checkbox(
        "Include my health profile for personalised analysis",
        value=st.session_state.profile_saved,
        disabled=not st.session_state.profile_saved,
    )

    analyze_btn = st.button(
        "🔍 Analyse Food",
        use_container_width=True,
        type="primary",
        disabled=(uploaded_file is None and not food_override.strip()),
    )

    if uploaded_file:
        img = Image.open(uploaded_file)
        processed = preprocess_image(img)
        st.image(processed, caption="Uploaded food image", use_column_width=True)
        stats = get_image_stats(processed)
        with st.expander("Image details"):
            st.write(f"**Size:** {stats['width']} × {stats['height']} px")
            r, g, b = stats["dominant_rgb"]
            st.write(f"**Dominant colour (RGB):** ({r}, {g}, {b})")
            st.write(f"**Mean brightness:** {stats['mean_brightness']}")

    if analyze_btn:
        user_profile = st.session_state.user_profile if use_profile else {}

        with st.spinner("🤖 IBM Granite is analysing your food..."):
            try:
                if food_override.strip():
                    result = granite.analyze_food(food_override.strip(), user_profile)
                elif uploaded_file:
                    img = Image.open(uploaded_file)
                    result = analyze_food_image(img, granite, user_profile)
                else:
                    result = None

                if result:
                    st.session_state.food_analysis = result
                    st.success("✅ Analysis complete!")
                    st.rerun()
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.info("Make sure your IBM Granite credentials are configured in the sidebar.")

with col_result:
    st.subheader("📊 Nutritional Analysis")

    if st.session_state.food_analysis:
        fa = st.session_state.food_analysis
        score = fa.get("health_score", 5)
        score_label, score_colour = get_health_score(score)

        # Food name + serving
        st.markdown(f"### {fa.get('food_name', 'Analysed Food')}")
        st.caption(f"Serving: {fa.get('serving_size', '1 serving')}")

        # Health score gauge
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            title={"text": f"Health Score — {score_label}", "font": {"color": "#f8fafc", "size": 16}},
            gauge={
                "axis": {"range": [0, 10], "tickcolor": "#f8fafc"},
                "bar": {"color": score_colour},
                "steps": [
                    {"range": [0, 3], "color": "#fee2e2"},
                    {"range": [3, 6], "color": "#fef9c3"},
                    {"range": [6, 10], "color": "#dcfce7"},
                ],
            },
            number={"suffix": "/10", "font": {"color": "#f8fafc"}},
        ))
        fig_gauge.update_layout(
            height=240,
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f8fafc",
            margin=dict(l=20, r=20, t=40, b=10),
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

        st.caption(f"_{fa.get('health_score_reason', '')}_")

        # Core macros
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("🔥 Calories", f"{fa.get('calories', 0)} kcal")
        m2.metric("🥩 Protein", f"{fa.get('protein_g', 0)}g")
        m3.metric("🌾 Carbs", f"{fa.get('carbs_g', 0)}g")
        m4.metric("🥑 Fat", f"{fa.get('fat_g', 0)}g")

        # Additional nutrients
        st.divider()
        n1, n2, n3 = st.columns(3)
        n1.metric("🌿 Fiber", f"{fa.get('fiber_g', 0)}g")
        n2.metric("🍬 Sugar", f"{fa.get('sugar_g', 0)}g")
        n3.metric("🧂 Sodium", f"{fa.get('sodium_mg', 0)}mg")

        # Macro distribution chart
        macro_vals = {
            "Protein": fa.get("protein_g", 0) * 4,
            "Carbs": fa.get("carbs_g", 0) * 4,
            "Fat": fa.get("fat_g", 0) * 9,
        }
        total_macro_cals = sum(macro_vals.values()) or 1
        fig_donut = go.Figure(data=[go.Pie(
            labels=list(macro_vals.keys()),
            values=list(macro_vals.values()),
            hole=0.5,
            marker_colors=["#22c55e", "#3b82f6", "#f59e0b"],
            hovertemplate="%{label}: %{value:.0f} kcal (%{percent})<extra></extra>",
        )])
        fig_donut.update_layout(
            title="Calories by Macro",
            height=280,
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f8fafc",
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

        # Comparison to daily target (if profile saved)
        if st.session_state.profile_saved:
            profile = st.session_state.user_profile
            target = profile.get("target_calories", 2000)
            pct = fa.get("calories", 0) / target * 100
            st.progress(min(pct / 100, 1.0), text=f"This meal = {pct:.1f}% of your daily {target:.0f} kcal target")

        # Notes
        if fa.get("notes"):
            st.info(f"💡 **Nutritionist Note:** {fa['notes']}")

        # Clear button
        if st.button("🗑️ Clear Analysis", use_container_width=True):
            st.session_state.food_analysis = None
            st.rerun()

    else:
        st.info("👈 Upload a food image or enter a food description and click **Analyse Food** to see results here.")
        st.markdown("""
**What you'll see after analysis:**
- Health score (1–10) powered by IBM Granite
- Calories, protein, carbs, fat, fiber, sugar, sodium
- Macro distribution chart
- How this meal fits into your daily calorie target
- Personalised nutritionist notes
""")

st.divider()
st.caption("Nutritional values are AI estimates and should not replace professional dietary advice.")
