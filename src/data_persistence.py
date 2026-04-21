# src/data_persistence.py

import os
import json
import io
import streamlit as st
from datetime import datetime

# PDF generation imports
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Import constants
from .config import HISTORY_FILE


# -------------------------
# HISTORY PERSISTENCE
# -------------------------

def load_history():
    """Loads the analysis report history from the JSON file."""
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        # File corrupt or empty
        return []

def save_history(history):
    """Saves the current history list to the JSON file."""
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        st.error(f"Could not save history: {e}")

def add_history(entry: dict):
    """Adds a new entry (meal analysis, plan, or comparison) to the history."""
    h = load_history()
    h.insert(0, entry) # Insert at the front for chronological display
    save_history(h)

def clear_history_file():
    """Removes the history file."""
    try:
        if os.path.exists(HISTORY_FILE):
            os.remove(HISTORY_FILE)
            st.session_state["ai_chat"] = [] # Also clear chat history on clear
            st.success("History cleared successfully.")
    except Exception as e:
        st.error(f"Could not clear history: {e}")


# -------------------------
# PDF GENERATION
# -------------------------

def generate_pdf_from_entry(title: str, text: str) -> io.BytesIO:
    """Generates a PDF report from the analysis/plan text."""
    buf = io.BytesIO()
    # Margins adjusted from original app.py
    doc = SimpleDocTemplate(buf, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = []

    # Custom Header Style (Green/White)
    header = ParagraphStyle("Header", parent=styles["Title"], alignment=1, fontSize=16, textColor=colors.white)
    hdr_tbl = Table([[Paragraph(f"<b>{title}</b>", header)]], colWidths=[522])
    hdr_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#2e7d32")),
        ("ALIGN",(0,0),(-1,-1),"CENTER"),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("TOPPADDING",(0,0),(-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1), 8),
    ]))
    story.append(hdr_tbl)
    story.append(Spacer(1,16))

    # Add timestamp
    story.append(Paragraph(f"Report Generated: <b>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</b>", styles["Normal"]))
    story.append(Spacer(1,12))

    # Add content
    for line in str(text).splitlines():
        # Handle markdown-like bold/list items
        processed_line = line.replace('**', '').replace('-', '&bull;').replace('*', '&bull;')
        story.append(Paragraph(processed_line, styles["BodyText"]))
        story.append(Spacer(1,6))

    try:
        doc.build(story)
    except Exception as e:
        # In a real app, this should log, but for Streamlit, we raise an error
        st.error(f"PDF generation failed internally: {e}")
    
    buf.seek(0)
    return buf