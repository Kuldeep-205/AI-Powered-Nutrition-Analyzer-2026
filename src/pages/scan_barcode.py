import streamlit as st
from PIL import Image
from datetime import datetime
import json

# Internal imports
from src.config import ALLOWED_FILE_TYPES
from src.ui_helpers import safe_rerun
from src.barcode_scanner import decode_barcode_from_pil, lookup_openfoodfacts, pretty_nutrients
from src.data_persistence import add_history
from src.nutrition_calc import extract_calories


def init_barcode_session():
    """Initialize session state variables for barcode page."""
    defaults = {
        "barcode_camera_mode": False,
        "scanned_image": None,
        "current_barcode_result": None
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def render_scan_barcode_page():
    """Main function to render barcode scanning page."""
    
    init_barcode_session()

    st.header("📲 Scan Barcode")
    st.write("Upload an image containing a clear product barcode or use your device camera for real-time analysis.")

    st.markdown("---")

    # -------------------------
    # 1. MODE SWITCH (Camera / Upload)
    # -------------------------
    if st.session_state["barcode_camera_mode"]:
        st.subheader("Real-time Camera Capture 📸")

        if st.button("Switch to File Upload 📂", key="barcode_switch_upload"):
            st.session_state["barcode_camera_mode"] = False
            st.session_state["scanned_image"] = None
            st.session_state["current_barcode_result"] = None
            safe_rerun()

        camera_file = st.camera_input("Take a Photo of the Barcode", key="barcode_camera_capture")

        if camera_file is not None:
            st.session_state["scanned_image"] = Image.open(camera_file)
            st.session_state["barcode_camera_mode"] = False
            safe_rerun()

    else:
        st.subheader("Upload Barcode Image from a File 📂")

        if st.button("Switch to Camera 📸", key="barcode_switch_camera"):
            st.session_state["barcode_camera_mode"] = True
            st.session_state["scanned_image"] = None
            st.session_state["current_barcode_result"] = None
            safe_rerun()

        upload_file = st.file_uploader(
            "Select Barcode Image",
            type=ALLOWED_FILE_TYPES,
            key="barcode_upload"
        )

        if upload_file is not None:
            st.session_state["scanned_image"] = Image.open(upload_file)

    # -------------------------
    # 2. IMAGE DISPLAY + SCAN
    # -------------------------
    pil = st.session_state.get("scanned_image")

    if pil is not None:
        st.markdown("---")
        st.subheader("Barcode Image Ready for Scanning")

        st.image(pil, caption="Barcode Image", use_container_width=True)

        if st.button("Scan Product 🏷️", use_container_width=True):
            st.session_state["current_barcode_result"] = None

            with st.spinner("Decoding and fetching product details..."):
                try:
                    barcode_data = decode_barcode_from_pil(pil)

                    if barcode_data:
                        product = lookup_openfoodfacts(barcode_data)

                        if product:
                            nutr = pretty_nutrients(product)

                            st.session_state["current_barcode_result"] = {
                                "name": product.get('product_name', 'N/A'),
                                "barcode": barcode_data,
                                "nutr": nutr,
                                "ingredients": product.get('ingredients_text', 'Ingredients not listed.'),
                                "image_url": product.get('image_front_url') or product.get('image_small_url')
                            }

                            # Clear input image
                            st.session_state["scanned_image"] = None

                            # Save to history
                            history_text = (
                                f"Product: {st.session_state['current_barcode_result']['name']}\n"
                                f"Barcode: {barcode_data}\n\nNutrients:\n"
                                f"{json.dumps(nutr, indent=2)}\n\n"
                                f"Ingredients: {st.session_state['current_barcode_result']['ingredients']}"
                            )

                            entry = {
                                "id": datetime.utcnow().isoformat(),
                                "type": "Barcode Scan",
                                "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                                "text": history_text,
                                "meals": [],
                                "calories": extract_calories(history_text),
                            }

                            add_history(entry)

                            st.success("✅ Product scanned and saved successfully!")
                            st.toast("Scan completed 🎉")

                        else:
                            st.warning("⚠️ Product not found on OpenFoodFacts.")

                    else:
                        st.error("❌ No valid barcode detected.")

                except Exception as e:
                    st.error("Something went wrong during scanning.")
                    st.exception(e)

    # -------------------------
    # 3. RESULTS DISPLAY
    # -------------------------
    result = st.session_state.get("current_barcode_result")

    if result:
        st.markdown("---")
        st.subheader(f"Nutrition Facts for: {result['name']}")

        col_img, col_info = st.columns([1, 2])

        with col_img:
            if result['image_url']:
                st.image(result['image_url'], caption="Product Image", use_container_width=True)
            else:
                st.info("No product image available.")

        with col_info:
            st.markdown("##### Quick Overview (per 100g)")

            key_metrics = {
                "Calories (kcal/100g)": "🔥",
                "Protein (g/100g)": "💪",
                "Fat (g/100g)": "🧈",
            }

            cols = st.columns(3)
            for i, (label, emoji) in enumerate(key_metrics.items()):
                value = result['nutr'].get(label, "N/A")
                cols[i].metric(label=label.split('(')[0], value=value)

        st.markdown("---")

        with st.expander("Detailed Nutritional Breakdown", expanded=True):
            for key, val in result['nutr'].items():
                st.markdown(f"**{key}:** {val}")

        with st.expander("Ingredients"):
            st.info(result['ingredients'])

        if st.button("Scan Another Product 🔁", use_container_width=True):
            st.session_state["current_barcode_result"] = None
            safe_rerun()

    elif pil is None and not st.session_state["barcode_camera_mode"]:
        st.info("Upload an image or switch to camera mode to begin.")        
        
        
        
        
        
        
        
        
        
        
        
        
 