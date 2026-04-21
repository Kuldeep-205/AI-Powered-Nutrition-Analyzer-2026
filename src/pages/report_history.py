import streamlit as st
from src.data_persistence import load_history, clear_history_file, generate_pdf_from_entry
from datetime import datetime
from src.ui_helpers import safe_rerun

def render_report_history_page():
        st.header("⏲️ Report History")
        st.write("A record of all your meal analyses, comparisons, plans, and barcode scans.")
        
        history = load_history()
        
        if not history:
            st.info("No reports found yet. Start by analyzing a meal!")
        else:
            if st.button("Clear All History", type="secondary"):
                clear_history_file()
                safe_rerun()
                
            st.markdown("---")
            
            for entry in history:
                with st.expander(f"**[{entry['type']}]** {entry['timestamp']}", expanded=False):
                    st.code(entry["text"], language="text")
                    
                    # Provide PDF download link for each entry
                    pdf_title = f"{entry['type']} - {entry['timestamp'].split(' ')[0]}"
                    pdf_buf = generate_pdf_from_entry(pdf_title, entry["text"])
                    st.download_button(
                        f"Download {entry['type']} PDF", 
                        data=pdf_buf, 
                        file_name=f"{entry['id']}_{entry['type'].replace(' ','_')}.pdf", 
                        mime="application/pdf"
                    )


    # st.header("🕰️ Report History")
    # st.write("View and manage your past analyses, meal plans, and barcode scans.")
    
    # user_email = st.session_state.get("user_email")
    # if not user_email:
    #     st.warning("Please log in to view your history.")
    #     return

    # # Load history
    # history_entries = load_history(user_email)
    
    # if not history_entries:
    #     st.info("Your history is currently empty. Analyze a meal, scan a barcode, or plan a meal to start tracking!")
    #     return
        
    # st.info(f"You have **{len(history_entries)}** entries in your history.")
    
    # # Clear History Button
    # if st.button("Clear All History", type="secondary", help="This action cannot be undone.", key="clear_history_btn"):
    #     if st.session_state.get("confirm_clear"):
    #         clear_history_file(user_email)
    #         st.session_state.pop("confirm_clear")
    #         st.success("All history cleared!")
    #         st.experimental_rerun()
    #     else:
    #         st.session_state["confirm_clear"] = True
    #         st.warning("Are you sure you want to clear ALL your history? Click again to confirm.")
    #         st.experimental_rerun()
    
    # if st.session_state.get("confirm_clear") and not st.button("I understand, keep my history.", key="cancel_clear_btn"):
    #     # Display confirmation prompt while waiting for second click
    #     return

    # st.markdown("---")

    # # Display history items
    # for entry in reversed(history_entries): # Show newest first
    #     entry_id = entry.get('id', 'N/A')
    #     timestamp_str = entry.get('timestamp', 'N/A')
    #     entry_type = entry.get('entryType', 'REPORT')
    #     calories = entry.get('calories', 'N/A')
    #     text = entry.get('text', 'No details available.')
        
    #     # Determine icon and color based on type
    #     icon_map = {
    #         'ANALYSIS': '🥗', 
    #         'PLAN': '🍳', 
    #         'BARCODE': '📦',
    #         'FACT': '💡',
    #         'REPORT': '📝'
    #     }
    #     icon = icon_map.get(entry_type, '📝')

    #     with st.expander(f"**{icon} {entry_type}** - {timestamp_str} | **{calories} kcal**"):
            
    #         st.caption(f"Entry ID: {entry_id}")
            
    #         # Display truncated text
    #         st.markdown("**Details:**")
    #         st.markdown(text[:500] + ('...' if len(text) > 500 else ''))

    #         # Full text area for review
    #         st.text_area("Full Report Content", text, height=150, key=f"history_text_{entry_id}")
            
    #         # Download PDF button for this specific entry
    #         pdf_output = generate_pdf_from_entry(f"{entry_type} Report", text, calories)
                
    #         st.download_button(
    #             label="Download as PDF",
    #             data=pdf_output,
    #             file_name=f"{entry_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
    #             mime="application/pdf",
    #             key=f"download_{entry_id}"
    #         )