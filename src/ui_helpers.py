# src/ui_helpers.py

import streamlit as st
import base64
import requests
from typing import Optional, Tuple

# Import constants
from .config import LOGO_PATH 

# -------------------------
# UI STYLING & ASSETS
# -------------------------

@st.cache_data
def get_logo_b64() -> Optional[str]:
    """Reads the logo file and converts it to a base64 string for display."""
    try:
        with open(LOGO_PATH, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    except FileNotFoundError:
        st.warning(f"Logo file not found at {LOGO_PATH}. Check your src folder.")
        return None
    except Exception:
        return None

def render_styles():
    """Injects the custom CSS for buttons and the file uploader dropzone."""
    st.markdown(
        """
        <style>
        /* General stylish buttons across app */
        div.stButton > button:first-child {
            background-color: #E53935;  /* red background */
            color: white;               /* white text */
            font-size: 16px;
            font-weight: 600;
            border-radius: 10px;
            padding: 10px 24px;
            box-shadow: 0px 4px 12px rgba(229,57,53,0.3);
            transition: all 0.3s ease-in-out;
        }

        div.stButton > button:first-child:hover {
            background-color: #FF5252;  /* lighter red */
            transform: scale(1.05);
        }

        /* File uploader “Browse files” button */
        section[data-testid="stFileUploader"] label div[data-testid="stFileUploaderDropzone"] {
            border: 2px dashed #E53935;
            background-color: rgba(255, 0, 0, 0.05);
            color: #E53935;
            border-radius: 12px;
            transition: all 0.3s ease;
        }

        section[data-testid="stFileUploader"] label div[data-testid="stFileUploaderDropzone"]:hover {
            background-color: rgba(255, 0, 0, 0.1);
            border-color: #FF5252;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

# -------------------------
# GENERAL UTILITIES
# -------------------------

def safe_rerun():
    """Reruns the Streamlit app session for state transitions."""
    if hasattr(st, "rerun"):
        st.rerun()
    elif hasattr(st, "experimental_rerun"):
        st.experimental_rerun()

def get_food_fact() -> str:
    """Fetches a random food/useless fact from an external API."""
    try:
        # Use a lightweight facts API as a placeholder
        response = requests.get("https://uselessfacts.jsph.pl/random.json?language=en", timeout=6)
        if response.status_code == 200:
            data = response.json()
            return data.get("text", "Eat healthy — tip: include more vegetables.")
        else:
            return "Could not fetch fact right now. Try again."
    except Exception:
        return "Error fetching fact. Please check your connection."

def get_food_image() -> Optional[str]:
    """Fetches a URL for a random food image from an external API."""
    try:
        response = requests.get("https://foodish-api.herokuapp.com/api/", timeout=6)
        if response.status_code == 200:
            data = response.json()
            return data.get("image")
        else:
            return None
    except Exception:
        return None