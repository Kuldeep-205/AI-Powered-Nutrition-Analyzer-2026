# # src/barcode_scanner.py

# src/barcode_scanner.py

import os
import requests
from typing import Optional, Dict, Any
import streamlit as st
from PIL import Image

# Optional barcode decode libraries
try:
    from pyzbar.pyzbar import decode as zbar_decode
    import numpy as np
    import cv2
    PYZBAR_AVAILABLE = True
except Exception:
    PYZBAR_AVAILABLE = False

# Import constants
from .config import OPENFOODFACTS_URL


# -------------------------
# BARCODE DECODING (Uses pyzbar)
# -------------------------

def decode_barcode_from_pil(pil_img: Image.Image) -> Optional[str]:
    """Decodes a barcode (UPC/EAN) from a PIL Image object."""
    if not PYZBAR_AVAILABLE:
        st.warning("pyzbar/opencv not available — install pyzbar and opencv-python for barcode decoding.")
        return None
    try:
        # Convert PIL to OpenCV array
        arr = np.array(pil_img.convert("RGB"))
        gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
        
        # FIX: Image Pre-processing (Increases detection rate for blurry images)
        # Apply slight sharpening/thresholding if initial decode fails
        decoded = zbar_decode(gray)
        if not decoded:
            # Try a sharpened version
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            sharpened = cv2.filter2D(gray, -1, kernel)
            decoded = zbar_decode(sharpened)
            
        if not decoded:
            decoded = zbar_decode(arr)

        if decoded:
            barcode_val = decoded[0].data.decode("utf-8")
            st.info(f"Barcode Detected: {barcode_val}") # Feedback for the user
            return barcode_val
        return None
    except Exception as e:
        st.error(f"Barcode decode error: {e}")
        return None

# -------------------------
# OPENFOODFACTS API LOOKUP
# -------------------------

def lookup_openfoodfacts(barcode: str) -> Optional[dict]:
    """Fetches product data from OpenFoodFacts API using the barcode."""
    try:
        url = OPENFOODFACTS_URL.format(barcode=barcode)
        
        # CRITICAL FIX: Add User-Agent and App Name
        # OpenFoodFacts REQUIRES you to identify your app or they may block the request.
        headers = {
            'User-Agent': 'AI-Nutrition-Analyzer-Project - Windows - Version 1.0 - (Contact: your_email@example.com)'
        }
        
        # We use a longer timeout and headers
        r = requests.get(url, headers=headers, timeout=10)
        
        if r.status_code != 200:
            st.error(f"API Server Error: Received Status {r.status_code}")
            return None
        
        data = r.json()
        
        # Debugging: Uncomment the line below to see exactly what the API is sending back
        # st.write(data) 

        if data.get("status") != 1:
            # status 0 means the barcode is valid but the product is not in their database
            st.warning(f"Product {barcode} not found in OpenFoodFacts database.")
            return None 
            
        return data.get("product")
        
    except requests.exceptions.Timeout:
        st.error("Request timed out. The OpenFoodFacts server is taking too long to respond.")
        return None
    except Exception as e:
        st.error(f"OpenFoodFacts request failed: {e}")
        return None

def pretty_nutrients(product: dict) -> dict:
    """Extracts and cleans essential nutrient values from the raw product data."""
    nutr = product.get("nutriments", {}) or {}
    fields = {
        "energy-kcal_100g":"Calories (kcal/100g)",
        "proteins_100g":"Protein (g/100g)",
        "fat_100g":"Fat (g/100g)",
        "carbohydrates_100g":"Carbs (g/100g)",
        "sugars_100g":"Sugars (g/100g)",
        "fiber_100g":"Fiber (g/100g)",
        "salt_100g":"Salt (g/100g)"
    }
    out = {}
    for k,label in fields.items():
        if k in nutr and nutr.get(k) is not None:
            out[label] = nutr.get(k)
            
    # Add product name and image if available
    out["Product Name"] = product.get("product_name", "Unknown")
    return out









