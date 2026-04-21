import streamlit as st
from datetime import datetime

from src.ui_helpers import get_food_fact, get_food_image, safe_rerun
try:
    from streamlit_lottie import st_lottie
    LOTTIE_AVAILABLE = True
except Exception:
    LOTTIE_AVAILABLE = False


def render_home_page():
        st.header("🏡 Your AI Nutrition Dashboard")
        st.markdown("Welcome back! Here’s a summary of your nutrition goals and quick actions.")
        st.markdown("---")
        
        profile = st.session_state.get("user_profile", {})
        
        # 1. Profile and Daily Goal Summary (Top Card)
        st.subheader("📊 Your Daily Goal")
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
            
            with col1:
                st.markdown(f"#### Goal: **{profile.get('goal', 'Balanced Diet')}**")
                st.markdown(f"Activity: *{profile.get('activity', 'Moderate')}*")
            
            with col2:
                # Use a metric to highlight the Height
                st.metric(
                    label="Height", 
                    value=f"{profile.get('height', 'N/A')} cm", 
                    delta_color="off"
                )
            
            with col3:
                # Use a metric for Age/Weight
                st.metric(
                    label="Weight",
                    value=f"{profile.get('weight', 'N/A')} kg",
                    delta_color="off"
                )
            
            with col4:
                # Quick button to update profile
                if st.button("Update Profile ⚙️", use_container_width=True):
                    st.session_state["menu_selection"] = "Profile"
                    safe_rerun()
        
        st.markdown("---")
        
        # 2. Main Action Cards
        st.subheader("🚀 Quick Actions")
        
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            with st.container(border=True):
                st.markdown("#### Analyze a Meal 📸")
                st.write("Upload a food image for instant nutrition breakdown (Macros, Calories, Vitamins).")
                if st.button("Start Analysis", key="home_analyze", use_container_width=True):
                    st.session_state["menu_selection"] = "Analyze Meal"
                    safe_rerun()
                    
        with col_b:
            with st.container(border=True):
                st.markdown("#### Plan Your Next Meal 🥗")
                st.write("Generate a personalized meal plan based on your goal (Weight Loss, Muscle Gain, etc.).")
                if st.button("Get a Plan", key="home_plan", use_container_width=True):
                    st.session_state["menu_selection"] = "Plan Meal"
                    safe_rerun()
                    
        with col_c:
            with st.container(border=True):
                st.markdown("#### Ask the AI Assistant 💬")
                st.write("Get answers to specific nutrition questions or calculate daily needs instantly.")
                if st.button("Chat Now", key="home_chat", use_container_width=True):
                    st.session_state["menu_selection"] = "AI Assistant"
                    safe_rerun()
        
        st.markdown("---")
        
