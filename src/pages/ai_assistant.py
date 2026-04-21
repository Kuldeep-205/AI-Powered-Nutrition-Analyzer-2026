import streamlit as st
from src.nutrition_ai import groq_client, call_groq_chat, local_generate_single


def render_ai_assistant_page():
    st.header("💬 AI Nutrition Assistant")
    st.write("Ask any questions related to health, diet, nutrition, or meal planning.")

    # --- Initialization of Chat History ---
    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    # --- System Message Setup (Instructs the AI's persona) ---
    system_message = {
        "role": "system",
        "content": (
            "You are the AI Nutrition Assistant for a health and diet web application. "
            "Your name is Nutri-AI. You are an expert in diet, nutrition, meal planning, and health facts. "
            "Keep your answers concise, informative, and encouraging. Always maintain a professional, "
            "helpful, and friendly tone."
        )
    }
    
    # Add system message to the beginning of the list if it's a new chat
    if not st.session_state["messages"] or st.session_state["messages"][0].get("role") != "system":
         st.session_state["messages"].insert(0, system_message)
         # Add a friendly initial greeting message if the list only contains the system message
         if len(st.session_state["messages"]) == 1:
             st.session_state["messages"].append({"role": "assistant", "content": "Hello! I'm Nutri-AI. How can I help with your health and nutrition questions today?"})

    # --- Display Chat History ---
    # Display all previous messages (skipping the hidden system message)
    for message in st.session_state["messages"][1:]:
        avatar = "🤖" if message["role"] == "assistant" else "👤"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    # --- User Input and Response Generation ---
    if prompt := st.chat_input("Ask a nutrition question..."):
        
        # 1. Add User Message to History and Display
        user_message = {"role": "user", "content": prompt}
        st.session_state["messages"].append(user_message)
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        # 2. Generate Assistant Response
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Nutri-AI is thinking..."):
                
                # Call the Groq chat function (assumes it takes the messages list)
                if groq_client:
                    # Pass the entire conversation history (including the system message)
                    full_messages = st.session_state["messages"]
                    assistant_response = call_groq_chat(groq_client, full_messages)
                else:
                    # Local fallback for AI logic
                    # Note: We don't have a local_generate_chat, so we use single-turn for fallback
                    assistant_response = local_generate_single(system_message["content"], prompt)
                
                # Display the response stream or full text
                st.markdown(assistant_response)

        # 3. Add Assistant Response to History
        st.session_state["messages"].append({"role": "assistant", "content": assistant_response})

    # --- Reset Button (Optional but useful) ---
    if len(st.session_state["messages"]) > 2 and st.button("Start New Conversation 🔄", use_container_width=True):
        st.session_state["messages"] = []
        # Rerun the app to restart the chat with the initial greeting
        st.rerun()