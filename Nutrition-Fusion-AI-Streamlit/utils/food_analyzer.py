"""
Food image analysis utilities.
Uses Pillow for image processing and IBM Granite for nutritional inference.
"""

import io
import base64
from PIL import Image, ImageStat
import numpy as np


# Heuristic food label map based on dominant image colour
_COLOUR_FOOD_MAP = [
    ((200, 150, 80), "Bread / grain dish"),
    ((220, 100, 50), "Grilled / roasted meat"),
    ((80, 160, 80), "Green salad or vegetables"),
    ((230, 200, 50), "Pasta or rice dish"),
    ((180, 60, 60), "Red meat or tomato-based dish"),
    ((240, 220, 180), "Dairy / creamy dish"),
    ((60, 120, 60), "Leafy greens"),
    ((200, 140, 100), "Baked goods or dessert"),
]


def _dominant_color(img: Image.Image) -> tuple[int, int, int]:
    """Return the approximate dominant RGB colour of an image."""
    img_small = img.resize((50, 50)).convert("RGB")
    pixels = np.array(img_small).reshape(-1, 3)
    avg = pixels.mean(axis=0)
    return int(avg[0]), int(avg[1]), int(avg[2])


def _colour_distance(c1: tuple, c2: tuple) -> float:
    """Euclidean distance between two RGB tuples."""
    return sum((a - b) ** 2 for a, b in zip(c1, c2)) ** 0.5


def guess_food_from_image(img: Image.Image) -> str:
    """
    Heuristically guess a food label from image colour profile.
    Used as a fallback when the IBM Vision API is not available.

    Args:
        img: PIL Image object

    Returns:
        Human-readable food description string
    """
    dominant = _dominant_color(img)
    best_label = "Mixed dish / unknown food"
    best_dist = float("inf")
    for colour, label in _COLOUR_FOOD_MAP:
        dist = _colour_distance(dominant, colour)
        if dist < best_dist:
            best_dist = dist
            best_label = label
    return best_label


def preprocess_image(img: Image.Image, max_size: int = 800) -> Image.Image:
    """
    Resize and normalise an uploaded image for analysis.

    Args:
        img: PIL Image object
        max_size: Maximum dimension in pixels

    Returns:
        Processed PIL Image
    """
    img = img.convert("RGB")
    w, h = img.size
    if max(w, h) > max_size:
        ratio = max_size / max(w, h)
        img = img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)
    return img


def image_to_base64(img: Image.Image) -> str:
    """
    Encode a PIL Image as a base64 string (JPEG).

    Args:
        img: PIL Image object

    Returns:
        Base64-encoded string
    """
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def get_image_stats(img: Image.Image) -> dict:
    """
    Extract basic image statistics for display.

    Args:
        img: PIL Image object

    Returns:
        Dict with width, height, mode, and dominant colour info
    """
    stat = ImageStat.Stat(img)
    dominant = _dominant_color(img)
    return {
        "width": img.width,
        "height": img.height,
        "mode": img.mode,
        "dominant_rgb": dominant,
        "mean_brightness": round(sum(stat.mean[:3]) / 3, 1),
    }


def analyze_food_image(img: Image.Image, granite_client, user_profile: dict) -> dict:
    """
    Full pipeline: preprocess image → detect food → get nutritional data via Granite.

    Args:
        img: PIL Image object from file uploader
        granite_client: IBMGraniteClient instance
        user_profile: Dict with user health data

    Returns:
        Nutritional analysis dict from IBM Granite
    """
    processed = preprocess_image(img)
    food_label = guess_food_from_image(processed)
    return granite_client.analyze_food(food_label, user_profile)


def get_health_score_colour(score: int) -> str:
    """
    Return a hex colour based on the health score.

    Args:
        score: Integer 1–10

    Returns:
        Hex colour string
    """
    if score >= 8:
        return "#22c55e"
    elif score >= 6:
        return "#84cc16"
    elif score >= 4:
        return "#f59e0b"
    elif score >= 2:
        return "#f97316"
    else:
        return "#ef4444"


def get_health_score(score: int) -> tuple[str, str]:
    """
    Return label and colour for a health score.

    Args:
        score: Integer 1–10

    Returns:
        Tuple of (label, hex_colour)
    """
    if score >= 8:
        return "Excellent", "#22c55e"
    elif score >= 6:
        return "Good", "#84cc16"
    elif score >= 4:
        return "Fair", "#f59e0b"
    elif score >= 2:
        return "Poor", "#f97316"
    else:
        return "Very Poor", "#ef4444"
