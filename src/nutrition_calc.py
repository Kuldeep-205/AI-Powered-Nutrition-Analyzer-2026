# src/nutrition_calc.py

import re
from typing import Optional

# -------------------------
# CALORIE EXTRACTION
# -------------------------

def extract_calories(text: str) -> Optional[int]:
    """
    Extracts calorie count (kcal) from a string of AI analysis text.
    Uses regex to find a number followed by 'kcal' (e.g., '1200 kcal').
    """
    m = re.search(r"(\d{2,5})\s*kcal", text, re.IGNORECASE)
    if m:
        try:
            return int(m.group(1))
        except:
            return None
    return None

# -------------------------
# DAILY CALORIE CALCULATION (Mifflin–St Jeor)
# -------------------------

def calculate_daily_calories(age: int, gender: str, activity: str, weight: Optional[float]=None, height: Optional[float]=None) -> int:
    """
    Calculates estimated daily calorie needs (TDEE) using the Mifflin–St Jeor Equation.
    Uses default values if weight/height are missing or invalid (as in the original code).
    """
    
    # 1. Provide sensible defaults if profile data is missing/zero
    if weight is None or weight <= 0:
        weight = 70.0 if gender.lower() == "male" else 60.0 # Default weight in kg
    if height is None or height <= 0:
        height = 170.0 if gender.lower() == "male" else 160.0 # Default height in cm

    # 2. Calculate Basal Metabolic Rate (BMR)
    if gender.lower() == "male":
        # Male BMR: 10*W + 6.25*H - 5*A + 5
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        # Female BMR: 10*W + 6.25*H - 5*A - 161
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    
    # 3. Apply Activity Factor (TDEE = BMR * Factor)
    factors = {
        "Sedentary": 1.2,       # Little or no exercise
        "Moderate": 1.55,       # Moderate exercise (3-5 days/week)
        "Active": 1.725         # Heavy exercise (6-7 days/week) - Adjusted to standard 1.725 value
    }
    
    # Use default 1.55 if activity level is missing or invalid
    activity_factor = factors.get(activity, factors["Moderate"])
    
    return int(bmr * activity_factor)
def pretty_nutrients(product_data: dict) -> dict:
    """Formats raw product data (usually from OpenFoodFacts) into a dictionary of key nutrients for display."""
    
    # Critical Check: Return empty dict if no data (prevents crashes)
    if not product_data:
        return {}
        
    nutrients = product_data.get('nutriments', {})
    
    # Define the key nutrients, their display label, and unit logic
    # This list defines the order and keys for the output dictionary
    key_nutrients_map = [
        ('energy-kcal_100g', 'Energy (kcal/100g)', 'kcal'),
        ('proteins_100g', 'Protein (g)', 'g'),
        ('fat_100g', 'Fat (g)', 'g'),
        ('carbohydrates_100g', 'Carbohydrates (g)', 'g'),
        ('sugars_100g', 'Sugars (g)', 'g'),
        ('saturated-fat_100g', 'Saturated Fat (g)', 'g'),
        ('fiber_100g', 'Fiber (g)', 'g'),
        ('sodium_100g', 'Sodium (mg)', 'mg')
    ]
    
    output_dict = {}
    
    for key_raw, label_full, unit in key_nutrients_map:
        value = nutrients.get(key_raw)
        
        if value is not None:
            # Format the value to one decimal place if it's a number
            if isinstance(value, (int, float)):
                # Store the formatted string value in the dictionary
                display_value = f"{value:.1f} {unit}" 
            else:
                display_value = f"{value} {unit}"
                
            output_dict[label_full] = display_value
            
    # Return the dictionary expected by your display code
    return output_dict