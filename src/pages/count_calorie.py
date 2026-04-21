import streamlit as st
from src.nutrition_calc import calculate_daily_calories

def render_count_calorie_page():
        st.header("🏃‍♂️ Daily Calorie Recommendation")
        st.write("Calculates your Total Daily Energy Expenditure (TDEE) using the Mifflin–St Jeor formula.")
        
        # Load profile data for defaults
        profile = st.session_state.get("user_profile", {})
        
        # Use st.form for grouping inputs and delaying calculation
        with st.form("calorie_calc_form"):
            col1, col2 = st.columns(2)
            with col1:
                age = st.number_input("Age", min_value=10, max_value=100, value=int(profile.get("age", 25)), key="calc_age")
                weight = st.number_input("Weight (kg)", min_value=1.0, max_value=300.0, value=float(profile.get("weight", 70.0)), step=0.5, key="calc_weight")
                gender = st.selectbox("Gender", ["Male","Female","Other"], index=["Male","Female","Other"].index(profile.get("gender","Male")) if profile.get("gender") in ["Male","Female","Other"] else 0, key="calc_gender")
            with col2:
                height = st.number_input("Height (cm)", min_value=50.0, max_value=250.0, value=float(profile.get("height", 170.0)), step=0.5, key="calc_height")
                activity = st.selectbox("Activity Level", ["Sedentary","Moderate","Active"], index=["Sedentary","Moderate","Active"].index(profile.get("activity","Moderate")) if profile.get("activity") in ["Sedentary","Moderate","Active"] else 1, key="calc_activity")
            
            submitted = st.form_submit_button("Calculate TDEE", type="primary")
        
        if submitted:
            # Calculate daily calories using the modular function
            tdee = calculate_daily_calories(age, gender, activity, weight, height)
            
            # Update user profile with the new TDEE (for display on Home page)
            if st.session_state["user_profile"].get("age") == age: # Only update if the user's age field hasn't changed
                st.session_state["user_profile"]["daily_calories"] = tdee
            
            st.success(f"Your estimated Total Daily Energy Expenditure (TDEE) is:")
            st.markdown(f"## **{tdee} kcal/day**")
            st.markdown(f"*(This is the amount of calories you need daily to maintain your current weight with a {activity.lower()} lifestyle.)*")

