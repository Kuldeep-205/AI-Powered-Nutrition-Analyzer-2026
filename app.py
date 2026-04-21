
# app.py (MODULARIZED VERSION)

import os
import io
from datetime import datetime
import streamlit as st
from streamlit_option_menu import option_menu
import base64
import json
from src.database import init_db


# Core Dependencies (Only necessary high-level imports remain)
from PIL import Image
try:
    from streamlit_lottie import st_lottie
    LOTTIE_AVAILABLE = True
except Exception:
    LOTTIE_AVAILABLE = False

# --- IMPORT MODULES ---
# Configuration
from src.config import ALLOWED_FILE_TYPES

# UI/Utilities
from src.ui_helpers import safe_rerun, render_styles, get_logo_b64, get_food_fact, get_food_image
# Authentication & Profile
from src.auth import show_login_signup, show_profile_setup

# Persistence (History & PDF)
from src.data_persistence import load_history, add_history, clear_history_file, generate_pdf_from_entry
# AI Logic
from src.nutrition_ai import (
    pil_image_to_b64_and_fmt, groq_client, call_groq_chat, 
    local_generate_single, local_generate_plan, 
    prompt_for_single, prompt_for_plan, prompt_for_compare
)
# Calculations
from src.nutrition_calc import extract_calories, calculate_daily_calories
# AI Assistant (KB/Chat)
from src.ai_assistant import assistant_answer
# Barcode Scanner
from src.barcode_scanner import decode_barcode_from_pil, lookup_openfoodfacts, pretty_nutrients


st.set_page_config(page_title="AI Nutrition Analyzer", page_icon="🍎", layout="wide")

# initialize session_state default keys (Crucial step kept in the main file)
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
# if "user_email" not in st.session_state:
#     st.session_state["user_email"] = None
if "user_id" not in st.session_state:
    st.session_state["user_id"] = None
if "user_profile" not in st.session_state:
    st.session_state["user_profile"] = {}
if "ai_chat" not in st.session_state:
    st.session_state["ai_chat"] = []



# --- IMPORT PAGE MODULES ---
from src.pages.home import render_home_page
from src.pages.analyze_meal import render_analyze_meal_page
from src.pages.compare_meal import render_compare_meal_page
from src.pages.plan_meal import render_plan_meal_page
from src.pages.count_calorie import render_count_calorie_page
from src.pages.ai_assistant import render_ai_assistant_page
from src.pages.food_fact import render_food_fact_page
from src.pages.report_history import render_report_history_page
from src.pages.profile import render_profile_page
from src.pages.scan_barcode import render_scan_barcode_page

# --- STREAMLIT UI COMPONENTS (Header/Sidebar/Routing) ---

def render_header_and_sidebar():
    logo_b64 = get_logo_b64()
    
    # Top Header (Logo + Title)
    col1, col2 = st.columns([1, 6])
    with col1:
        if logo_b64:
            st.image(base64.b64decode(logo_b64), width=64)
    with col2:
        st.markdown("<h2 style='margin:0; color:#2e7d32'>Smart Nutrition Analyzer</h2>", unsafe_allow_html=True)
        st.markdown("<div style='color:#FF6347; margin-top:-8px'>AI-Powered Nutrition Insights</div>", unsafe_allow_html=True)
    st.markdown("---")

    # Sidebar Menu
    with st.sidebar:
        # Display user name/email
        # st.write(f"👤 **{st.session_state.get('user_profile', {}).get('name', st.session_state.get('user_id'))}**")
        user = st.session_state.get("user_profile", {})
        name = user.get("name") or "User"
        st.write(f"👤 **{name}**")
        st.markdown("---")
        
        # Streamlit Option Menu for navigation
        selected = option_menu(
            "Menu",
            ["Home","Analyze Meal","Compare Meal","Plan Meal","Count Calorie","Scan Barcode","AI Assistant","Food Fact","Report History","Profile","Logout"],
            icons=["house","card-text","arrow-left-right","egg-fried","calculator","upc-scan","chat","lightbulb","clock-history","person","box-arrow-right"],
            menu_icon="menu-button",
            default_index=0,
            orientation="vertical",
        )
    return selected

def run_main_app(selected):
    """Handles the routing based on the selected menu item."""
    
    # --- ROUTING LOGIC ---
    if selected == "Home":
        render_home_page()
        
    elif selected == "Analyze Meal":
        render_analyze_meal_page()
        
    elif selected == "Compare Meal":
        render_compare_meal_page()
        
    elif selected == "Plan Meal":
        render_plan_meal_page()
        
    elif selected == "Count Calorie":
        render_count_calorie_page()
        
    elif selected == "Scan Barcode":
        render_scan_barcode_page()

    elif selected == "AI Assistant":
        render_ai_assistant_page()
        
    elif selected == "Food Fact":
        render_food_fact_page()
        
    elif selected == "Report History":
        render_report_history_page()
        
    elif selected == "Profile":
        render_profile_page()
    
    elif selected == "Logout":
        st.session_state["logged_in"] = False
        # st.session_state.pop("user_email")
        # st.session_state.pop("user_profile")
        st.session_state.pop("user_id", None)
        st.session_state.clear()
        st.session_state["ai_chat"] = [] # Clear chat history on logout
        st.success("You have been logged out.")
        safe_rerun()
        


# -------------------------
# MAIN EXECUTION ENTRY POINT
# -------------------------
if __name__ == "__main__":
    
    if "db_initialized" not in st.session_state:
        init_db()
        st.session_state["db_initialized"] = True
        
    # 1. Inject Styles
    render_styles() 
    
    # 2. Routing Logic
    if "temp_signup_email" in st.session_state and not st.session_state["logged_in"]:
        # Case: Just signed up, prompt for profile setup
        show_profile_setup()
    elif st.session_state["logged_in"]:
        # Case: Logged in, show main app
        selected = render_header_and_sidebar()
        
        # Handle explicit menu selection change from Home page quick actions
        if "menu_selection" in st.session_state:
            selected = st.session_state.pop("menu_selection")
        
        run_main_app(selected)
    else:
        # Case: Not logged in, show login/signup
        show_login_signup()


