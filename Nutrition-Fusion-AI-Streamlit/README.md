# Nutrition Fusion AI — Streamlit

An AI-powered nutrition analysis and recommendation platform built with **Python**, **Streamlit**, and **IBM Granite**.

## Features

| Page | Description |
|------|-------------|
| 🏠 Home | Dashboard with health metrics overview and macro charts |
| 👤 Health Profile | Enter age, height, weight, activity level, and health goal |
| 🔥 Calorie Calculator | BMR, TDEE, daily calorie target, and weekly macro plan |
| 🤖 AI Food Analyzer | Upload a food image → IBM Granite nutritional breakdown |
| 💡 Healthy Recommendations | AI-generated alternatives, meal plans, and nutrition tips |

## Tech Stack

- **Python 3.10+**
- **Streamlit** — UI framework
- **Pandas** — data tables and manipulation
- **Plotly** — interactive charts (pie, bar, gauge, line)
- **Pillow** — image preprocessing
- **IBM Granite (watsonx.ai)** — AI food analysis and recommendations

## Project Structure

```
Nutrition-Fusion-AI-Streamlit/
├── app.py                        # Main entry point (Home page)
├── requirements.txt              # Python dependencies
├── .streamlit/
│   └── config.toml               # Streamlit theme + server settings
├── pages/
│   ├── 1_Health_Profile.py       # User profile form and BMI gauge
│   ├── 2_Calorie_Calculator.py   # Calorie needs and macro targets
│   ├── 3_AI_Food_Analyzer.py     # Image upload + Granite analysis
│   └── 4_Healthy_Recommendations.py  # AI advice and meal plans
├── utils/
│   ├── __init__.py
│   ├── calorie_calculator.py     # BMR / TDEE / macro calculations
│   ├── ibm_granite.py            # IBM watsonx.ai Granite API client
│   ├── food_analyzer.py          # Image processing + food detection
│   └── nutrition_advisor.py      # Recommendation wrappers
└── assets/                       # Static assets (images, icons)
```

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure IBM Granite credentials

Set environment variables before running:

```bash
export IBM_API_KEY="your-ibm-cloud-api-key"
export IBM_PROJECT_ID="your-watsonx-project-id"
export IBM_REGION="us-south"          # or eu-gb, eu-de, jp-tok, au-syd
export GRANITE_MODEL_ID="ibm/granite-3-8b-instruct"   # optional override
```

Or enter them directly in the **⚙️ IBM Granite Settings** sidebar panel when the app is running.

> **Without credentials:** the app still works — calorie calculators, BMI gauge, charts, and static tips all function normally. AI food analysis returns placeholder estimates.

### 3. Run the app

```bash
streamlit run app.py --server.port 5000
```

Open your browser at `http://localhost:5000`.

## IBM Granite API

The app uses IBM **watsonx.ai** via the REST API:

- **Endpoint:** `https://<region>.ml.cloud.ibm.com/ml/v1/text/generation`
- **Auth:** IBM IAM bearer token (exchanged from your API key automatically)
- **Model:** `ibm/granite-3-8b-instruct` (configurable)

See [`utils/ibm_granite.py`](utils/ibm_granite.py) for the full client implementation.

## How It Works

1. **Health Profile** — enter your stats; the app computes BMR, TDEE, BMI, and macro targets using the Mifflin-St Jeor equation.
2. **Calorie Calculator** — displays your energy needs in interactive charts; projects a 7-day calorie distribution.
3. **AI Food Analyzer** — upload a photo or type a food name; `utils/food_analyzer.py` preprocesses the image and calls IBM Granite for a nutritional breakdown (calories, protein, carbs, fat, fiber, sugar, sodium, health score 1–10).
4. **Healthy Recommendations** — Granite generates personalised healthier alternatives, meal timing advice, and a full one-day meal plan calibrated to your calorie and macro targets.

## Notes

- Nutritional values from the AI are **estimates** — not a substitute for professional dietary advice.
- The image analysis pipeline uses colour-based heuristics to detect the food type, then passes it to Granite as a text prompt.
- All user data is stored only in Streamlit session state (cleared on browser refresh).
