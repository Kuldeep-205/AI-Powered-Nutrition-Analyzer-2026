# src/auth.py

import streamlit as st
import bcrypt
from src.database import create_user, login_user, save_profile, get_profile, get_user_by_email, update_user_password


# -------------------------
# PASSWORD FUNCTIONS
# -------------------------
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# -------------------------
# SAFE RERUN
# -------------------------
def safe_rerun():
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


# --------------------
# Functions
# ---------------------


# Forget Password Functionality------     
        
def show_forgot_password():
    st.subheader("Reset Password")
    email = st.text_input("Enter your registered email", key="forgot_email")
    new_password = st.text_input("New Password", type="password", key="new_pass")
    confirm_password = st.text_input("Confirm New Password", type="password", key="confirm_new_pass")

    if st.button("Update Password"):
        if not email or not new_password:
            st.error("Please fill all fields.")
        elif new_password != confirm_password:
            st.error("Passwords do not match.")
        else:
            # Check if user exists first
            user_id = get_user_by_email(email)
            if user_id:
                hashed = hash_password(new_password)
                if update_user_password(email, hashed):
                    st.success("Password updated successfully! You can now login.")
                else:
                    st.error("Error updating password.")
            else:
                st.error("No account found with that email.")



# -------------------------
# LOGIN + SIGNUP
# -------------------------
def show_login_signup():

    st.title("Welcome to Smart Nutrition Analyzer 🥗")

    tabs = st.tabs(["Login", "Sign up", "Forgot Password"])

    # ---------- LOGIN ----------
    with tabs[0]:
        st.subheader("Login")

        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_pass")

        if st.button("Login"):
            if not email or not password:
               st.error("Enter email and password.")
            else:
                # Step 1: Pass only the email to the updated database function
                user_data = login_user(email) 
                if user_data:
                    # user_data is now a tuple: (id, stored_hashed_password)
                    user_id, stored_hash = user_data
        
                    #  Step 2: Use bcrypt to compare the plain text with the hash
                    if check_password(password, stored_hash):
                        st.success("Logged in successfully.")
                        st.session_state["logged_in"] = True
                        st.session_state["user_id"] = user_id

                        profile = get_profile(user_id)
                        if profile:
                            st.session_state["user_profile"] = profile
                        safe_rerun()
                    else:
                        # If bcrypt check fails
                        st.error("Invalid email or password.")
                else:
                    # If email is not found in the database
                    st.error("Invalid email or password.")

    # ---------- SIGNUP ----------
    with tabs[1]:
        st.subheader("Create Account")

        email = st.text_input("Email", key="signup_email")
        password = st.text_input("Password", type="password", key="signup_pass")
        confirm = st.text_input("Confirm Password", type="password", key="signup_confirm")

        if st.button("Create Account"):
            if not email or not password or not confirm:
                st.error("Fill all fields.")
            elif password != confirm:
                st.error("Passwords do not match.")
            else:
                hashed_password = hash_password(password)

                success = create_user(email, hashed_password)

                if success:
                    st.success("Account created! Complete your profile.")
                    st.session_state["temp_signup_email"] = email
                    safe_rerun()
                else:
                    st.error("User already exists.")

    # ----------Forget Password ----------
    with tabs[2]:
        show_forgot_password()
        
        
        
# -------------------------
# PROFILE SETUP
# -------------------------
def show_profile_setup():
    st.header("Complete your profile")

    email = st.session_state.get("temp_signup_email")
    if not email:
        st.error("Signup again.")
        return

    name = st.text_input("Name")
    age = st.number_input("Age", 10, 100)
    gender = st.selectbox("Gender", ["Male", "Female", "Other"])
    weight = st.number_input("Weight (kg)")
    height = st.number_input("Height (cm)")
    goal = st.selectbox("Goal", ["Weight Loss", "Maintain", "Gain"])

    if st.button("Save Profile"):
        user_id = get_user_by_email(email)

        if not user_id:
            st.error("User not found. Please signup again.")
            return

        save_profile(
            user_id,
            name,
            age,
            gender,
            weight,
            height,
            goal
        )

        st.session_state["logged_in"] = True
        st.session_state["user_id"] = user_id

        st.session_state["user_profile"] = {
            "name": name,
            "age": age,
            "gender": gender,
            "weight": weight,
            "height": height,
            "goal": goal
        }

        st.session_state.pop("temp_signup_email", None)

        st.success("Profile saved!")
        safe_rerun()

