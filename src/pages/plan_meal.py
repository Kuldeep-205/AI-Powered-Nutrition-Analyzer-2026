import streamlit as st
from src.nutrition_ai import groq_client, call_groq_chat, local_generate_plan, prompt_for_plan
from src.data_persistence import add_history
from datetime import datetime
from src.data_persistence import load_history, add_history, generate_pdf_from_entry

def render_plan_meal_page():
        st.header("🥗 Plan Meal (Goal-based, one meal)")
        st.write("AI generates a suggested meal based on your preferences and calorie goal.")
        
        # Inputs use profile defaults if available
        profile = st.session_state.get("user_profile", {})
        
        goal = st.selectbox("Goal", ["Weight Loss","Muscle Gain","Balanced Diet"], key="plan_goal")
        meal_type = st.selectbox("Meal Type", ["Breakfast","Lunch","Dinner","Snack"], key="plan_type")
        
        # --- NEW FIELD ADDED HERE ---
        diet_type = st.selectbox("Type of Diet", ["Vegetarian", "Non-Vegetarian", "Vegan"], key="plan_diet") 
        # -----------------------------
        
        col1, col2, col3 = st.columns(3)
        with col1:
             gender = st.selectbox("Gender", ["Male","Female","Other"], index=["Male","Female","Other"].index(profile.get("gender","Male")) if profile.get("gender") in ["Male","Female","Other"] else 0, key="plan_gender")
        with col2:
             activity = st.selectbox("Activity Level", ["Sedentary","Moderate","Active"], index=["Sedentary","Moderate","Active"].index(profile.get("activity","Moderate")) if profile.get("activity") in ["Sedentary","Moderate","Active"] else 1, key="plan_activity")
        with col3:
             # Use the calculated daily calorie target from profile if available, default to 2000
             default_cal = profile.get('daily_calories', 2000) if profile.get('daily_calories') else 2000
             cal_input = st.number_input("Daily calorie target", min_value=800, max_value=4000, value=default_cal, step=50, key="plan_calorie")

        if st.button("Generate Plan 🍽️", use_container_width=True):
            with st.spinner("AI is generating your custom meal plan..."):
                if groq_client:
                    # Groq API Call: PASS THE NEW diet_type
                    messages = [{"role":"user","content":prompt_for_plan(goal, meal_type, gender, activity, cal_input, diet_type)}]
                    plan_text = call_groq_chat(groq_client, messages)
                else:
                    # Local Fallback: PASS THE NEW diet_type
                    plan_text = local_generate_plan(goal, meal_type, gender, activity, cal_input, diet_type)
                    
            st.session_state["last_plan"] = plan_text

            
            entry = {
                "id": datetime.utcnow().isoformat(),
                "type": "Meal Plan",
                "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                "text": plan_text,
                "meals": [meal_type],
                "calories": None
            }
            add_history(entry)
            st.success("Meal Plan Generated — saved to history.")
            st.info(plan_text)
            
            pdf_buf = generate_pdf_from_entry(f"{goal} - {meal_type} Plan", plan_text)
            st.download_button("📄 Download Meal Plan", data=pdf_buf, file_name=f"{goal}_{meal_type}_plan.pdf", mime="application/pdf")

 