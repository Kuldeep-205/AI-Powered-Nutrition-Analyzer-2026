import streamlit as st
import io
from PIL import Image
from datetime import datetime
from src.config import ALLOWED_FILE_TYPES
from src.ui_helpers import safe_rerun
from src.data_persistence import add_history
from src.nutrition_ai import pil_image_to_b64_and_fmt, groq_client, call_groq_chat, local_generate_single, prompt_for_single
from src.nutrition_calc import extract_calories
from src.data_persistence import add_history, generate_pdf_from_entry 

def render_analyze_meal_page():
        st.header("🍽️ Analyze Meal")
        
        # Initialize camera state
        if "camera_mode" not in st.session_state:
            st.session_state["camera_mode"] = False
        if "analyzed_image" not in st.session_state:
            st.session_state["analyzed_image"] = None # Holds the PIL image data for consistency

        st.write("Upload a clear image of your meal for AI analysis.")
        st.markdown("---")
        
        image_data = None
        
        # --- 1. MODE SELECTION/SWITCHING ---
        if st.session_state["camera_mode"]:
            # Camera Mode is ON
            st.subheader("Real-time Camera Capture 📸")
            if st.button("Switch to File Upload 📂"):
                st.session_state["camera_mode"] = False
                st.session_state["analyzed_image"] = None
                safe_rerun()
                
            camera_file = st.camera_input("Take a Photo of Your Meal", key="camera_capture")
            
            if camera_file is not None:
                # Image captured from camera, set it for analysis and switch off camera mode
                image_data = camera_file
                st.session_state["camera_mode"] = False 
                st.session_state["analyzed_image"] = Image.open(image_data)
                safe_rerun()
                
        else:
            # File Upload Mode is ON (Default)
            st.subheader("Upload Meal Image from a File 📂")
            if st.button("Switch to Camera 📸"):
                st.session_state["camera_mode"] = True
                st.session_state["analyzed_image"] = None
                safe_rerun()
                
            upload_file = st.file_uploader("Select Meal Image", type=ALLOWED_FILE_TYPES, key="analyze_upload")
            
            if upload_file is not None:
                # Image uploaded from file, set it for analysis
                st.session_state["analyzed_image"] = Image.open(upload_file)
                
        # --- 2. IMAGE DISPLAY AND ANALYSIS ---
        
        # Use the stored or newly uploaded/captured image
        pil = st.session_state.get("analyzed_image")

        if pil is not None:
            st.markdown("---")
            st.subheader("Image Ready for Analysis")
            st.image(pil, caption="Image for Analysis", use_container_width=True)
            
            if st.button("Analyze Meal 🍎", use_container_width=True):
                with st.spinner("AI is crunching the nutrition data..."):
                    # Use the PIL object directly from session state
                    b64, fmt = pil_image_to_b64_and_fmt(pil) 
                    
                    # --- AI CALL LOGIC ---
                    if groq_client:
                        messages = [{"role":"user","content":[{"type":"text","text":prompt_for_single()},{"type":"image_url","image_url":{"url":f"data:image/{fmt};base64,{b64}"}}]}]
                        analysis = call_groq_chat(groq_client, messages)
                    else:
                        analysis = local_generate_single()
                        
                st.session_state["last_analysis"] = analysis
                
                # --- HISTORY AND REPORT GENERATION (Unchanged) ---
                entry = {
                    "id": datetime.utcnow().isoformat(),
                    "type": "Single Analysis",
                    "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                    "text": analysis,
                    "meals": [],
                    "calories": extract_calories(analysis),
                }
                add_history(entry)
                st.success("Analysis Complete — saved to history.")
                st.info(analysis)
                
                pdf_buf = generate_pdf_from_entry("Meal Analysis", analysis)
                st.download_button("📄 Download Report", data=pdf_buf, file_name="meal_analysis.pdf", mime="application/pdf")
                
                # Clear the analyzed image after analysis to prepare for the next one
                st.session_state["analyzed_image"] = None 

        else:
            if not st.session_state["camera_mode"]:
                st.info("Select an image file or switch to camera mode to begin.")


   