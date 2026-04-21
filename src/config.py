# src/config.py

import os
from dotenv import load_dotenv

load_dotenv()

# --- FILE PATHS ---
USERS_FILE = "users.json"
HISTORY_FILE = "report_history.json"
LOGO_PATH = "src/logo.png" # Assuming you have a src/logo.png

# --- MODEL CONFIGURATION ---
# Note: These environment variables are loaded from the .env file.
MODEL_NAME = os.getenv("MODEL_NAME", "meta-llama/llama-4-scout-17b-16e-instruct")

MODEL_SETTINGS = {
    "temperature": float(os.getenv("MODEL_TEMPERATURE", 0.2)),
    "max_tokens": int(os.getenv("MODEL_MAX_TOKENS", 400)),
    "top_p": float(os.getenv("MODEL_TOP_P", 0.5)),
}

# --- APPLICATION CONSTANTS ---
ALLOWED_FILE_TYPES = ["png", "jpg", "jpeg"]
OPENFOODFACTS_URL = "https://world.openfoodfacts.org/api/v0/product/{barcode}.json"