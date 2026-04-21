import streamlit as st
from src.config import ALLOWED_FILE_TYPES
from PIL import Image 
from src.data_persistence import load_history
from src.nutrition_ai import groq_client, call_groq_chat, local_generate_single, prompt_for_compare
from src.nutrition_ai import pil_image_to_b64_and_fmt, groq_client, call_groq_chat, local_generate_single, prompt_for_compare
from src.config import ALLOWED_FILE_TYPES 
from datetime import datetime
from src.data_persistence import load_history, add_history, generate_pdf_from_entry

def render_compare_meal_page():
        st.header("⚖️ Compare Meals")
        st.write("First analyze Meal A on the 'Analyze Meal' tab. Then upload Meal B here for comparison.")
        
        if "last_analysis" not in st.session_state or not st.session_state["last_analysis"]:
            st.warning("No analyzed Meal A found. Please analyze Meal A first.")
        else:
            st.markdown("**Stored Meal A (Summary)**")
            st.code(st.session_state["last_analysis"], language="text")
            
            upload_b = st.file_uploader("Upload Meal B Image", type=ALLOWED_FILE_TYPES, key="compare_upload")
            if upload_b:
                pil_b = Image.open(upload_b)
                st.image(pil_b, caption="Meal B", use_container_width=True)
                if st.button("Compare Meals ⚖️", use_container_width=True):
                    with st.spinner("Comparing nutritional data..."):
                        b64b, fmtb = pil_image_to_b64_and_fmt(pil_b)
                        
                        if groq_client:
                            # Groq API Call for comparison
                            messages = [{"role":"user","content":[{"type":"text","text":prompt_for_compare(st.session_state["last_analysis"])},{"type":"image_url","image_url":{"url":f"data:image/{fmtb};base64,{b64b}"}}]}]
                            comparison = call_groq_chat(groq_client, messages)
                        else:
                            # Local Fallback
                            comparison = "🥗 Meal Comparison Summary\n\nMeal A was higher in protein. Meal B is lower in saturated fat. Recommendation: Meal A (if muscle gain is the goal)."

                        # Cleanup last_analysis to force user to analyze Meal A again next time
                        st.session_state.pop("last_analysis", None) 
                        st.session_state["last_comparison"] = comparison
                        
                        entry = {
                            "id": datetime.utcnow().isoformat(),
                            "type": "Meal Comparison",
                            "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                            "text": comparison,
                            "meals": [],
                            "calories": None
                        }
                        add_history(entry)
                        st.success("Comparison done — saved to history.")
                        st.info(comparison)
                        
                        pdf_buf = generate_pdf_from_entry("Meal Comparison", comparison)
                        st.download_button("📄 Download Comparison", data=pdf_buf, file_name="meal_comparison.pdf", mime="application/pdf")

