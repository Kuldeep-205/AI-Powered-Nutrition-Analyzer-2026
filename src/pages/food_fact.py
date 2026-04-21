import streamlit as st
from src.ui_helpers import safe_rerun
from src.nutrition_ai import groq_client, call_groq_chat, local_generate_single
import time
import random

def generate_food_fact(last_fact=""):
    """
    Generates a unique food fact by shuffling categories and using 
    a high-randomness prompt to ensure variety.
    """
    
    # 1. CATEGORY SHUFFLING: Force the AI into different topics each time
    categories = [
        "Hydration & Water", "Spices & Herbs", "Ancient Grains", 
        "Tropical Fruits", "Metabolism & Energy", "Food History", 
        "Vitamin Science", "Vegetables", "Fermented Foods", "Superfoods"
    ]
    chosen_category = random.choice(categories)

    system_prompt = (
        "You are a fun and expert nutrition science communicator. "
        "Provide a single, surprising, and educational fact. "
        "Do NOT include greetings or 'Fact:' prefixes. Output ONLY the fact."
    )
    
    # 2. UNIQUE SEEDING: Use timestamp to break AI determinism
    unique_id = int(time.time() * 1000)
    user_prompt = f"Give me one unique fact about {chosen_category}. SeedID: {unique_id}."
    
    # Avoid repetition
    if last_fact:
        user_prompt += f" Ensure it is different from this fact: '{last_fact}'."
    
    try:
        # Note: Ensure call_groq_chat uses temperature=0.8 or 1.0 in nutrition_ai.py
        if groq_client:
            messages = [
                {"role": "system", "content": system_prompt}, 
                {"role": "user", "content": user_prompt}
            ]
            fact = call_groq_chat(groq_client, messages).strip()
        else:
            fact = local_generate_single(system_prompt, user_prompt).strip()
            
        return fact if fact else "Nature is full of surprises! Try generating again."

    except Exception:
        return "Could not connect to the nutrition database. Please check your internet."

def render_food_fact_page():
    st.header("🍎 Daily Nutrition Insights")
    st.write("Discover surprising facts about food and health, powered by AI.")

    # --- STATE MANAGEMENT ---
    # Initialize state if it's the first time visiting the page
    if "current_food_fact" not in st.session_state:
        with st.spinner("Fetching your first fact..."):
            st.session_state["current_food_fact"] = generate_food_fact()

    fact = st.session_state["current_food_fact"]

    # --- UI RENDERING ---
    # Custom CSS for the Fact Card
    st.markdown(
        f"""
        <style>
            .fact-card {{
                background: linear-gradient(135deg, #1e5631, #a4de02);
                padding: 40px;
                border-radius: 20px;
                box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
                margin: 25px 0;
                color: white;
                text-align: center;
                transition: all 0.3s ease;
            }}
            .fact-card:hover {{
                transform: scale(1.02);
            }}
            .fact-text {{
                font-size: 1.6rem;
                font-weight: 500;
                line-height: 1.4;
                font-family: 'sans-serif';
            }}
        </style>
        <div class="fact-card">
            <span class="fact-text">💡 {fact}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    # --- BUTTON LOGIC ---
    # Use a columns layout to center the button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Generate New Fact 🔄", use_container_width=True):
            # Generate the new fact directly on click
            with st.spinner("Consulting the experts..."):
                new_fact = generate_food_fact(fact)
                st.session_state["current_food_fact"] = new_fact
            # Trigger immediate UI refresh
            st.rerun()