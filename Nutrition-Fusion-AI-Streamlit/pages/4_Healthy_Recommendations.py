"""
Healthy Recommendations Page
AI-powered food alternatives, nutrition tips, and personalised meal plans from IBM Granite.
"""

import streamlit as st

from utils.ibm_granite import IBMGraniteClient
from utils.nutrition_advisor import get_recommendations, get_daily_meal_plan, get_static_tips

st.set_page_config(
    page_title="Healthy Recommendations — Nutrition Fusion AI",
    page_icon="💡",
    layout="wide",
)

# Session state defaults
for key, default in [
    ("user_profile", {}),
    ("profile_saved", False),
    ("food_analysis", None),
    ("recommendations", None),
    ("meal_plan", None),
    ("ibm_api_key", ""),
    ("ibm_project_id", ""),
    ("ibm_region", "us-south"),
]:
    if key not in st.session_state:
        st.session_state[key] = default

st.title("💡 Healthy Recommendations")
st.caption("Personalised nutrition advice and smarter food alternatives, powered by IBM Granite.")
st.divider()

granite = IBMGraniteClient(
    api_key=st.session_state.ibm_api_key,
    project_id=st.session_state.ibm_project_id,
    region=st.session_state.ibm_region,
)

# ---- Static tips (always shown) ----
if st.session_state.profile_saved:
    goal = st.session_state.user_profile.get("goal", "Maintain weight")
    tips = get_static_tips(goal)
    if tips:
        st.subheader(f"💡 Nutrition Tips for: {goal}")
        cols = st.columns(min(len(tips), 2))
        for i, tip in enumerate(tips):
            cols[i % 2].info(tip)
        st.divider()

# ---- Food-specific recommendations ----
st.subheader("🍽️ Food Recommendations")

if st.session_state.food_analysis:
    fa = st.session_state.food_analysis
    col_info, col_btn = st.columns([3, 1])
    with col_info:
        st.markdown(f"**Last analysed food:** {fa.get('food_name', 'Unknown')} "
                    f"— {fa.get('calories', 0)} kcal · Health score {fa.get('health_score', '?')}/10")
    with col_btn:
        if st.button("🤖 Get AI Recommendations", use_container_width=True, type="primary"):
            with st.spinner("IBM Granite is crafting your recommendations..."):
                try:
                    profile = st.session_state.user_profile if st.session_state.profile_saved else {}
                    recs = get_recommendations(fa, profile, granite)
                    st.session_state.recommendations = recs
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not generate recommendations: {e}")
                    st.info("Make sure your IBM Granite credentials are set in the sidebar.")

    if st.session_state.recommendations:
        st.markdown(st.session_state.recommendations)
        if st.button("🗑️ Clear Recommendations"):
            st.session_state.recommendations = None
            st.rerun()

else:
    st.info("Analyse a food item first on the **🤖 AI Food Analyzer** page to get food-specific recommendations.")
    st.markdown("""
**What food recommendations include:**
- 🔄 **Healthier alternatives** — 3 food swaps that are tastier yet more nutritious
- 📌 **Nutrition tips** — actionable advice tailored to your goal
- ⏰ **Meal timing guidance** — when and how to eat this type of food
- 🥗 **Weekly prep suggestion** — a practical meal-prep idea
""")

st.divider()

# ---- Personalised meal plan ----
st.subheader("📅 AI-Generated Meal Plan")

if st.session_state.profile_saved:
    profile = st.session_state.user_profile

    col_plan, col_actions = st.columns([3, 1])
    with col_plan:
        st.markdown(f"""
**Profile:** {profile.get('name', 'User')} · {profile.get('goal', '—')} · {profile.get('target_calories', 0):.0f} kcal/day
""")
    with col_actions:
        gen_plan = st.button("🍽️ Generate Meal Plan", use_container_width=True, type="primary")

    if gen_plan:
        with st.spinner("IBM Granite is creating your personalised meal plan..."):
            try:
                plan = get_daily_meal_plan(profile, granite)
                st.session_state.meal_plan = plan
                st.rerun()
            except Exception as e:
                st.error(f"Could not generate meal plan: {e}")
                st.info("Make sure your IBM Granite credentials are set in the sidebar.")

    if st.session_state.meal_plan:
        st.markdown(st.session_state.meal_plan)
        if st.button("🗑️ Clear Meal Plan"):
            st.session_state.meal_plan = None
            st.rerun()
    else:
        st.info("Click **Generate Meal Plan** to receive a personalised one-day meal plan from IBM Granite.")

else:
    st.warning("Complete your **👤 Health Profile** first to unlock personalised meal plan generation.")
    st.markdown("""
**Your personalised meal plan will include:**
- Breakfast, Morning Snack, Lunch, Afternoon Snack, and Dinner
- Portion sizes and per-meal calorie estimates
- Macros totalled to match your daily targets
- Practical, realistic foods — no obscure ingredients
""")

st.divider()

# ---- General advice section ----
st.subheader("🌿 General Nutrition Guidelines")

tab1, tab2, tab3 = st.tabs(["🥗 Balanced Diet", "💧 Hydration", "🏋️ Nutrient Timing"])

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("""
**Plate Method (MyPlate)**
- **½ plate** — non-starchy vegetables (broccoli, spinach, peppers)
- **¼ plate** — lean protein (chicken, fish, legumes, tofu)
- **¼ plate** — complex carbs (brown rice, quinoa, sweet potato)
- **Small amount** — healthy fat (olive oil, avocado, nuts)

**Key principles:**
- Eat a wide variety of colourful vegetables and fruits
- Choose whole grains over refined grains
- Limit added sugars, saturated fat, and sodium
- Cook at home more often — restaurant meals average 60% more calories
""")
    with col_b:
        st.markdown("""
**Micronutrient priorities:**

| Nutrient | Best Sources |
|----------|-------------|
| Vitamin D | Fatty fish, eggs, fortified milk |
| Iron | Red meat, spinach, lentils |
| Calcium | Dairy, almonds, leafy greens |
| Omega-3 | Salmon, sardines, walnuts, flaxseed |
| Magnesium | Nuts, seeds, dark chocolate, legumes |
| Zinc | Oysters, beef, pumpkin seeds |

**Fibre target:** 25–38g per day for adults.
""")

with tab2:
    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown("""
**Daily water intake guidelines:**
- **General:** 8 cups (2 litres) per day minimum
- **Active individuals:** add 500 ml for every 30–60 min of exercise
- **Hot climates:** increase by 500 ml–1 litre

**Best hydration sources:**
- Plain water (best)
- Herbal teas (zero calories)
- Water-rich foods: cucumber, watermelon, celery, lettuce

**Signs of dehydration:**
- Dark urine, headaches, fatigue, poor concentration
- Even mild dehydration (1-2%) impairs performance
""")
    with col_d:
        st.markdown("""
**Hydration myths busted:**
- ❌ "Coffee dehydrates you" — moderate coffee has a net neutral hydration effect
- ❌ "Drink 8 glasses exactly" — needs vary by body size, climate, activity
- ✅ Drink when thirsty — it's a reliable signal for most healthy adults
- ✅ Light yellow urine = well hydrated

**Electrolytes matter during exercise:**
- Sodium, potassium, magnesium lost in sweat
- Sports drinks useful only for exercise >60 min at high intensity
- Coconut water is a natural lower-sugar alternative
""")

with tab3:
    col_e, col_f = st.columns(2)
    with col_e:
        st.markdown("""
**Pre-workout nutrition (1–3 hours before):**
- Moderate carbs + moderate protein
- Low fat, low fibre (avoid GI distress)
- Example: banana + yoghurt, oats + egg whites

**Intra-workout (60+ min sessions):**
- 30–60g carbs/hour for endurance
- Water or electrolyte drink

**Post-workout (within 30–60 min):**
- 20–40g high-quality protein (whey, chicken, eggs)
- Fast-digesting carbs to replenish glycogen
- Example: protein shake + banana, chicken + rice
""")
    with col_f:
        st.markdown("""
**Meal timing strategies:**

| Strategy | Best for |
|----------|---------|
| 3 meals / day | General maintenance |
| 5-6 small meals | Appetite control, bulking |
| Intermittent Fasting | Weight loss, insulin sensitivity |
| Carb cycling | Athletes, advanced body recomp |

**Key insight:** Total daily intake matters more than exact timing for most people.
Timing becomes more important as training intensity and goals become more demanding.
""")

st.divider()
st.caption("Information is educational only and is not a substitute for advice from a registered dietitian or physician.")
