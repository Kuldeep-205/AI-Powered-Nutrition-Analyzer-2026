import streamlit as st
from src.nutrition_calc import calculate_daily_calories
from src.database import save_profile, get_profile
from src.ui_helpers import safe_rerun


def render_profile_page():
    st.header("👤 User Profile")
    st.write("View and update your personal and goal data.")

    user_id = st.session_state.get("user_id")

    if not user_id:
        st.error("User not logged in.")
        return

    # ✅ Load from DB
    profile = get_profile(user_id) or {}

    # ---------------------------
    # SAFE DEFAULTS
    # ---------------------------
    name_default = profile.get("name", "")
    gender_default = profile.get("gender", "Male")

    age_default = int(profile.get("age", 25))
    weight_default = float(profile.get("weight", 70.0))
    height_default = float(profile.get("height", 170.0))
    goal_default = profile.get("goal", "Maintain")

    # Safe options
    gender_options = ["Male", "Female", "Other"]
    goal_options = ["Weight Loss", "Maintain", "Gain"]

    if gender_default not in gender_options:
        gender_default = "Male"

    if goal_default not in goal_options:
        goal_default = "Maintain"

    # ---------------------------
    # FORM
    # ---------------------------
    with st.form("profile_edit_form"):
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Full Name", value=name_default)

            age = st.number_input(
                "Age", min_value=10, max_value=100, value=age_default
            )

            gender = st.selectbox(
                "Gender",
                gender_options,
                index=gender_options.index(gender_default)
            )

        with col2:
            weight = st.number_input(
                "Weight (kg)", min_value=1.0, max_value=300.0, value=weight_default
            )

            height = st.number_input(
                "Height (cm)", min_value=50.0, max_value=250.0, value=height_default
            )

            goal = st.selectbox(
                "Goal",
                goal_options,
                index=goal_options.index(goal_default)
            )

        submitted = st.form_submit_button("Update Profile", type="primary")

    # ---------------------------
    # SAVE LOGIC
    # ---------------------------
    if submitted:
        try:
            save_profile(
                user_id,
                name,
                int(age),
                gender,
                float(weight),
                float(height),
                goal
            )

            # ✅ Calculate calories
            tdee = calculate_daily_calories(
                int(age), gender, float(weight), float(height)
            )

            # ✅ Update session properly
            st.session_state["user_profile"] = {
                "name": name,
                "age": int(age),
                "gender": gender,
                "weight": float(weight),
                "height": float(height),
                "goal": goal,
                "daily_calories": tdee
            }

            st.success("✅ Profile updated successfully!")

            safe_rerun()

        except Exception as e:
            st.error(f"❌ Error saving profile: {e}")