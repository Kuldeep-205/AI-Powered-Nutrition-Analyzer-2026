# src/nutrition_ai.py

import os
import io
import base64
import random
from typing import Optional, Tuple, Dict, Any
import streamlit as st
from PIL import Image

# Optional: Groq client
try:
    from groq import Groq
except Exception:
    Groq = None

# Import constants
from .config import MODEL_NAME, MODEL_SETTINGS


# -------------------------
# AI CLIENT INITIALIZATION
# -------------------------

@st.cache_resource
def initialize_groq_client() -> Optional[Groq]:
    """Initializes and caches the Groq client if API key is present."""
    api_key = os.getenv("GROQ_API_KEY") # Uses Streamlit secrets or local .env
    if not api_key or Groq is None:
        return None
    try:
        return Groq(api_key=api_key)
    except Exception as e:
        st.warning(f"Groq client init failed: {e}")
        return None

groq_client = initialize_groq_client()


def call_groq_chat(client: Groq, messages: list) -> str:
    """Calls the Groq Chat Completions API with a list of messages."""
    try:
        resp = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            **MODEL_SETTINGS
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"API Error: {e}"


# -------------------------
# LOCAL FALLBACK AI GENERATORS
# -------------------------

def local_generate_single() -> str:
    """Placeholder function for single meal analysis (when Groq is unavailable)."""
    items = [
        ("Grilled Chicken (150g)", 250, 30, 0, 10, ["B6","B12","Iron"]),
        ("Brown Rice (1 cup)", 210, 4, 45, 2, ["B1","Magnesium"]),
        ("Mixed Salad (with dressing)", 120, 2, 6, 10, ["Vitamin C","Vitamin K"]),
        ("Paneer Curry (serving)", 300, 18, 8, 20, ["Calcium","B12"]),
        ("Oatmeal with Banana", 220, 6, 40, 5, ["B6","Magnesium"])
    ]
    choice = random.sample(items, 2)
    items_text = ", ".join(c[0] for c in choice)
    calories = sum(c[1] for c in choice)
    protein = sum(c[2] for c in choice)
    carbs = sum(c[3] for c in choice)
    fat = sum(c[4] for c in choice)
    vitamins = sorted({v for c in choice for v in c[5]})
    
    lines = []
    lines.append(f"Items: {items_text}")
    lines.append(f"Calories: {calories} kcal")
    lines.append(f"Protein: {protein}g | Carbs: {carbs}g | Fat: {fat}g")
    lines.append(f"Vitamins/Minerals: {', '.join(vitamins)}")
    lines.append("Recommendation: Good balance — try to minimize salad dressing and add a piece of fruit for fiber.")
    return "\n".join(lines)


def local_generate_plan(goal: str, meal_type: str, gender: str, activity: str, calories: Optional[int], diet_type: str) -> str:
    """Placeholder function for generating a single meal plan."""
    templates: Dict[str, list] = {
        "Breakfast": ["Oatmeal with nuts", "Greek yogurt & fruit", "Veggie omelette"],
        "Lunch": ["Grilled chicken + quinoa", "Tofu stir-fry + brown rice", "Mixed grain bowl"],
        "Dinner": ["Grilled fish + steamed veg", "Lentil soup + whole-wheat bread", "Turkey chili"],
        "Snack": ["Apple slices & peanut butter", "Roasted chickpeas", "Protein shake"]
    }
    
    # Simple logic to ensure the placeholder respects the diet type
    if diet_type.lower() == "vegetarian":
        chosen = random.sample(templates.get(meal_type, templates["Lunch"]), 2)
    elif diet_type.lower() == "vegan":
        # Ensure fallback for vegan is plant-based
        vegan_templates = ["Lentil soup", "Avocado toast", "Black bean burger"]
        chosen = random.sample(vegan_templates, 2)
    else: # Non-Vegetarian/Default
        chosen = random.sample(templates.get(meal_type, templates["Lunch"]), 2)
        
    
    # Calculate approx calories for this meal (e.g., 1/4 of daily target)
    approx = int((calories or 2000) / 4)
    
    text = (f"**{meal_type} Plan ({goal} goal - {diet_type})**\n\nItems: {', '.join(chosen)}\n"
            f"Approx calories for this meal: ~{approx} kcal\n\nNote: This plan assumes your activity level is {activity}. "
            f"Adjust portion sizes based on your actual calorie target of {calories} kcal.")
    return text
# -------------------------
# IMAGE HELPER (Needed for base64 preparation for AI models)
# -------------------------

def pil_image_to_b64_and_fmt(pil_image: Image.Image) -> Tuple[str, str]:
    """Converts a PIL Image object to a base64 string and detects its format."""
    buf = io.BytesIO()
    # Ensure format is detected or defaults to PNG
    fmt = pil_image.format or "PNG"
    pil_image.save(buf, format=fmt)
    # The format string must be lowercase for the image_url tag
    return base64.b64encode(buf.getvalue()).decode("utf-8"), fmt.lower()


# -------------------------
# PROMPT CONSTRUCTION (Crucial to keep AI prompts consistent)
# -------------------------

def prompt_for_single() -> str:
    """Prompt for single meal image analysis."""
    return ("Analyze the food in the image. Give a concise, structured output in plain text (use a maximum of 6 lines). Include: the name of the main food items, estimated total calories (kcal), a breakdown of macros (Protein, Carbs, Fat in grams), key vitamins/minerals detected, and one brief health recommendation.")

def prompt_for_compare(meal_a_analysis: str) -> str:
    """Prompt for comparing two meals."""
    return (f"The previous meal (Meal A) had this analysis:\n\n---\n{meal_a_analysis}\n---\n\nNow, analyze the food in the attached image (Meal B). Then, compare Meal B against Meal A focusing on calories, protein content, and overall nutritional value. State clearly which meal is healthier and why, in a maximum of 5 comparison points.")

def prompt_for_plan(goal: str, meal_type: str, gender: str, activity: str, cal_input: Optional[int], diet_type: str) -> str:
    """Prompt for generating a single meal plan."""
    # The prompt now includes the diet_type constraint
    return (f"Generate a detailed, single meal plan for {meal_type}. The user's goal is '{goal}'. "
            f"The diet type must be **{diet_type}**. The user is a {gender} with '{activity}' "
            f"activity level and a daily calorie target of {cal_input or '2000'} kcal. The plan should include "
            f"specific food items, approximate portion sizes, and estimated calories for *only* this single meal.")