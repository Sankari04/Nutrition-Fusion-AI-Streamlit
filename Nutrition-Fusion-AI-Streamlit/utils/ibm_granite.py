"""
IBM Granite API client for nutrition analysis and recommendations.
Supports IBM watsonx.ai Granite models via REST API.
"""

import os
import json
import requests
import base64
from typing import Optional


class IBMGraniteClient:
    """
    Client for IBM watsonx.ai Granite language models.

    Set the following environment variables (or pass directly):
        IBM_API_KEY        — IBM Cloud API key
        IBM_PROJECT_ID     — watsonx.ai project ID
        IBM_REGION         — Region slug, e.g. 'us-south' (default: us-south)
        GRANITE_MODEL_ID   — Model ID (default: ibm/granite-3-8b-instruct)
    """

    IAM_TOKEN_URL = "https://iam.cloud.ibm.com/identity/token"

    def __init__(
        self,
        api_key: Optional[str] = None,
        project_id: Optional[str] = None,
        region: Optional[str] = None,
        model_id: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("IBM_API_KEY", "")
        self.project_id = project_id or os.getenv("IBM_PROJECT_ID", "")
        self.region = region or os.getenv("IBM_REGION", "us-south")
        self.model_id = model_id or os.getenv("GRANITE_MODEL_ID", "ibm/granite-3-8b-instruct")
        self._iam_token: Optional[str] = None

        self.base_url = (
            f"https://{self.region}.ml.cloud.ibm.com/ml/v1/text/generation?version=2023-05-29"
        )

    def _is_configured(self) -> bool:
        return bool(self.api_key and self.project_id)

    def _get_iam_token(self) -> str:
        """Exchange IBM Cloud API key for an IAM bearer token."""
        if self._iam_token:
            return self._iam_token

        response = requests.post(
            self.IAM_TOKEN_URL,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                "apikey": self.api_key,
            },
            timeout=30,
        )
        response.raise_for_status()
        self._iam_token = response.json()["access_token"]
        return self._iam_token

    def generate(
        self,
        prompt: str,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> str:
        """
        Call the IBM Granite text generation endpoint.

        Args:
            prompt: Input prompt string
            max_new_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0–1.0)
            top_p: Nucleus sampling probability

        Returns:
            Generated text string

        Raises:
            RuntimeError: If credentials are missing or the API call fails
        """
        if not self._is_configured():
            raise RuntimeError(
                "IBM Granite credentials not configured. "
                "Set IBM_API_KEY and IBM_PROJECT_ID environment variables."
            )

        token = self._get_iam_token()

        payload = {
            "model_id": self.model_id,
            "input": prompt,
            "parameters": {
                "decoding_method": "sample",
                "max_new_tokens": max_new_tokens,
                "temperature": temperature,
                "top_p": top_p,
                "repetition_penalty": 1.1,
            },
            "project_id": self.project_id,
        }

        response = requests.post(
            self.base_url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        return data["results"][0]["generated_text"].strip()

    def analyze_food(self, food_description: str, user_profile: dict) -> dict:
        """
        Ask Granite to estimate nutritional content for a described food item.

        Args:
            food_description: Human-readable food description or detected label
            user_profile: Dict with age, gender, weight_kg, height_cm, goal, activity_level

        Returns:
            Dict with calories, protein_g, carbs_g, fat_g, fiber_g, health_score, notes
        """
        prompt = f"""You are a certified nutritionist and dietitian AI assistant.

Analyze the following food item and provide detailed nutritional information.

Food: {food_description}

User profile:
- Age: {user_profile.get('age', 'unknown')} years
- Gender: {user_profile.get('gender', 'unknown')}
- Weight: {user_profile.get('weight_kg', 'unknown')} kg
- Goal: {user_profile.get('goal', 'unknown')}

Respond ONLY with a valid JSON object using this exact format:
{{
  "food_name": "Name of the food",
  "serving_size": "Estimated serving size",
  "calories": 0,
  "protein_g": 0.0,
  "carbs_g": 0.0,
  "fat_g": 0.0,
  "fiber_g": 0.0,
  "sugar_g": 0.0,
  "sodium_mg": 0.0,
  "health_score": 0,
  "health_score_reason": "Brief explanation of the health score out of 10",
  "notes": "Brief nutritional insight for the user"
}}

health_score must be an integer from 1 (very unhealthy) to 10 (very healthy).
All numeric values must be realistic estimates for a typical serving.
Return only the JSON object, no other text."""

        raw = self.generate(prompt, max_new_tokens=400, temperature=0.3)

        try:
            start = raw.find("{")
            end = raw.rfind("}") + 1
            return json.loads(raw[start:end])
        except (json.JSONDecodeError, ValueError):
            return self._fallback_nutrition(food_description)

    def get_recommendations(self, food_analysis: dict, user_profile: dict) -> str:
        """
        Generate personalised healthy alternative suggestions and nutrition advice.

        Args:
            food_analysis: Dict from analyze_food()
            user_profile: Dict with user health data

        Returns:
            Markdown-formatted recommendation string
        """
        prompt = f"""You are a certified nutritionist providing personalised dietary advice.

The user just consumed or is considering:
- Food: {food_analysis.get('food_name', 'Unknown food')}
- Calories: {food_analysis.get('calories', 0)} kcal
- Protein: {food_analysis.get('protein_g', 0)}g
- Carbs: {food_analysis.get('carbs_g', 0)}g
- Fat: {food_analysis.get('fat_g', 0)}g
- Health Score: {food_analysis.get('health_score', 5)}/10

User profile:
- Age: {user_profile.get('age', 'unknown')} years
- Gender: {user_profile.get('gender', 'unknown')}
- Goal: {user_profile.get('goal', 'Maintain weight')}
- Activity: {user_profile.get('activity_level', 'Moderately active (3-5 days/week)')}
- Daily calorie target: {user_profile.get('target_calories', 2000)} kcal

Provide:
1. **Healthier Alternatives** — 3 specific food swaps that are tastier yet more nutritious
2. **Nutrition Tips** — 2-3 actionable tips tailored to the user's goal
3. **Meal Timing Advice** — When and how to best consume this type of food
4. **Weekly Suggestion** — One practical weekly meal-prep idea related to this food

Keep the tone encouraging, concise, and evidence-based. Use markdown formatting."""

        return self.generate(prompt, max_new_tokens=600, temperature=0.7)

    def get_daily_meal_plan(self, user_profile: dict) -> str:
        """
        Generate a personalised one-day meal plan.

        Args:
            user_profile: Dict with full user health data

        Returns:
            Markdown-formatted meal plan string
        """
        prompt = f"""You are a certified dietitian. Create a personalised one-day meal plan.

User profile:
- Age: {user_profile.get('age')} years
- Gender: {user_profile.get('gender')}
- Weight: {user_profile.get('weight_kg')} kg
- Height: {user_profile.get('height_cm')} cm
- Goal: {user_profile.get('goal')}
- Activity: {user_profile.get('activity_level')}
- Daily calorie target: {user_profile.get('target_calories', 2000)} kcal
- Protein target: {user_profile.get('protein_g', 150)}g
- Carbs target: {user_profile.get('carbs_g', 200)}g
- Fat target: {user_profile.get('fat_g', 65)}g

Create a complete one-day meal plan with:
- Breakfast, Morning Snack, Lunch, Afternoon Snack, Dinner
- Specify portion sizes and approximate calories for each meal
- Total macros should match the daily targets above
- Include practical, realistic foods

Format with clear markdown headers and a nutrition summary table at the end."""

        return self.generate(prompt, max_new_tokens=800, temperature=0.6)

    @staticmethod
    def _fallback_nutrition(food_description: str) -> dict:
        """Return a safe fallback when JSON parsing fails."""
        return {
            "food_name": food_description,
            "serving_size": "1 serving",
            "calories": 250,
            "protein_g": 10.0,
            "carbs_g": 30.0,
            "fat_g": 8.0,
            "fiber_g": 3.0,
            "sugar_g": 5.0,
            "sodium_mg": 300.0,
            "health_score": 5,
            "health_score_reason": "Estimate — IBM Granite credentials not configured",
            "notes": "Configure IBM_API_KEY and IBM_PROJECT_ID for real AI analysis.",
        }
