# src/ai_assistant.py

import re
from typing import Optional, Dict, Any, Tuple
import streamlit as st

# sklearn for AI Assistant retrieval
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Import calculation helpers
from .nutrition_calc import calculate_daily_calories 


# -------------------------
# KNOWLEDGE BASE (KB)
# -------------------------

_NUTRITION_KB = [
    {"q":"how much protein do i need daily","a":"Protein needs depend on body weight and activity. A general guide: sedentary: 0.8 g/kg, moderately active: 1.2–1.6 g/kg, muscle gain: 1.6–2.2 g/kg. Provide your weight for a precise number."},
    {"q":"suggest a 500 calorie breakfast","a":"Example 500 kcal breakfast: 1 cup cooked oats with 1 tbsp peanut butter and 1 medium banana (~500 kcal). For higher protein, add a scoop of whey or Greek yogurt."},
    {"q":"what foods are high in vitamin c","a":"High vitamin C foods: oranges, guava, strawberries, kiwi, bell peppers, broccoli."},
    {"q":"how to reduce sugar intake","a":"Reduce sugary drinks and packaged snacks, replace with whole fruits, check labels for added sugars."},
    {"q":"how to increase iron in diet","a":"Iron-rich foods: red meat, poultry, lentils, spinach, fortified cereals. Pair with vitamin C to improve absorption."},
    {"q":"what are macronutrients","a":"Macronutrients are protein, carbohydrates, and fats. Protein helps repair tissue, carbs provide energy, fats support hormones and cell function."},
]

# Build the TF-IDF vectorizer and matrix once on load
@st.cache_resource
def _build_kb_vectorizer() -> Tuple[TfidfVectorizer, Any]:
    corpus = [item["q"] for item in _NUTRITION_KB]
    # Use bigrams/unigrams
    vect = TfidfVectorizer(ngram_range=(1,2)).fit(corpus)
    mat = vect.transform(corpus)
    return vect, mat

_VECT, _KB_MAT = _build_kb_vectorizer()


def _retrieve_kb_answer(query: str, threshold: float = 0.35) -> Tuple[Optional[str], float]:
    """Retrieves best answer from local KB using cosine similarity."""
    vec_q = _VECT.transform([query])
    sims = cosine_similarity(vec_q, _KB_MAT).flatten()
    idx = sims.argmax()
    score = sims[idx]
    if score >= threshold:
        return _NUTRITION_KB[idx]["a"], float(score)
    return None, float(score)


# -------------------------
# INTENT DETECTORS & CALCULATORS
# -------------------------

def _extract_weight_from_text(text: str) -> Optional[float]:
    """Tries to extract weight (kg) from user query."""
    m = re.search(r"(\d{2,3}(\.\d{1,2})?)\s*(kg|kilograms)?", text, re.IGNORECASE)
    if m:
        try:
            return float(m.group(1))
        except:
            return None
    return None

def _is_protein_question(text: str) -> bool:
    return bool(re.search(r"\bprotein\b|\bhow much protein\b|\bneed protein\b", text, re.I))

def _is_calorie_question(text: str) -> bool:
    return bool(re.search(r"\bcalorie\b|\bcalories\b|\bdaily calorie\b|\bcalorie need\b", text, re.I))

def _is_500cal_breakfast(text: str) -> bool:
    return bool(re.search(r"500\s*calorie.*breakfast|suggest.*500.*breakfast", text, re.I))

def calc_protein_need(weight_kg: Optional[float], goal: str = "Moderate") -> Tuple[Optional[float], float]:
    """Calculates daily protein requirement based on weight and goal."""
    if weight_kg is None:
        return None, 0.0
    
    goal_lower = goal.lower()
    if goal_lower.startswith("sed"):
        factor = 0.8 # Sedentary/Weight Loss
    elif goal_lower.startswith("mus"):
        factor = 1.8 # Muscle Gain/Strength
    else:
        factor = 1.3 # Moderate
        
    grams = weight_kg * factor
    return round(grams, 1), factor


def assistant_answer(query: str, user_info: Optional[Dict[str, Any]] = None) -> Tuple[str, Dict[str, Any]]:
    """Main function to process query, check intents, use KB, and return answer."""
    q = query.strip().lower()
    
    # 1. Protein Intent Handler
    if _is_protein_question(q):
        # Prioritize weight from query, fallback to user profile
        w = _extract_weight_from_text(q) or (user_info.get("weight") if user_info else None)
        goal = "Moderate"
        if "muscle" in q or (user_info and user_info.get("goal","").lower().find("muscle")>=0):
            goal = "Muscle"
        elif "lose" in q or "weight loss" in q:
            goal = "Sedentary"
            
        if w:
            grams, factor = calc_protein_need(w, goal)
            txt = f"Approx protein need: **{grams} g/day** (≈ {factor} g/kg × {w} kg) for goal *{goal}*."
            return txt, {"source":"calculation","protein_g":grams}
        else:
            return ("To calculate protein needs I need your weight (kg). Provide it like: 'I weigh 70 kg' or fill your profile."), {"source":"clarify"}

    # 2. Calorie Intent Handler
    if _is_calorie_question(q):
        # Check if we have enough profile info
        if user_info and all(k in user_info for k in ("age","gender","activity")):
            cal = calculate_daily_calories(
                user_info["age"], user_info["gender"], user_info["activity"], 
                user_info.get("weight"), user_info.get("height")
            )
            return f"Estimated daily calories (Mifflin–St Jeor): **{cal} kcal/day** for your profile.", {"source":"calculation","calories":cal}
        else:
            return "I can calculate your daily calorie needs — please provide age, gender, activity, and (optional) weight/height in your profile.", {"source":"clarify"}

    # 3. Specific KB Template (500 Cal Breakfast)
    if _is_500cal_breakfast(q):
        ans = "Example ~500 kcal breakfast: **1 cup cooked oats (150g)** + **1 tbsp peanut butter** + **1 medium banana** (~500 kcal). For extra protein add Greek yogurt."
        return ans, {"source":"kb_template"}

    # 4. KB Retrieval (General Q&A)
    kb_ans, score = _retrieve_kb_answer(query)
    if kb_ans:
        return kb_ans, {"source":"kb","score":score}

    # 5. Fallback
    return ("I couldn't find a direct answer — try rephrasing or provide profile details for personalized calculations."), {"source":"fallback"}