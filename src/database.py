import sqlite3
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_NAME = os.path.join(BASE_DIR, "nutrition.db")


def get_connection():
    print("Using DB at:", DB_NAME)  # debug
    return sqlite3.connect(DB_NAME)


# ---------------------------
# INIT DB
# ---------------------------
def init_db():
    create_tables()
    fix_profiles_table()


# ---------------------------
# CREATE TABLES
# ---------------------------
def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # USERS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    # PROFILES TABLE (basic structure first)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS profiles (
        user_id INTEGER UNIQUE,
        name TEXT,
        age INTEGER,
        gender TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


# ---------------------------
# AUTO FIX PROFILE TABLE
# ---------------------------
def fix_profiles_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(profiles)")
    columns = [col[1] for col in cursor.fetchall()]

    if "weight" not in columns:
        cursor.execute("ALTER TABLE profiles ADD COLUMN weight REAL")

    if "height" not in columns:
        cursor.execute("ALTER TABLE profiles ADD COLUMN height REAL")

    if "goal" not in columns:
        cursor.execute("ALTER TABLE profiles ADD COLUMN goal TEXT")

    conn.commit()
    conn.close()


# ---------------------------
# USER FUNCTIONS
# ---------------------------
def create_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (email, password) VALUES (?, ?)",
            (email, password)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def login_user(email):
    conn = get_connection()
    cursor = conn.cursor()

    # Only query by email to get the stored hash
    cursor.execute(
        "SELECT id, password FROM users WHERE email=?",
        (email,)
    )
    user = cursor.fetchone()

    conn.close()
    # Returns (id, hashed_password) or None
    return user if user else None


def get_user_by_email(email):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE email=?", (email,))
    user = cursor.fetchone()

    conn.close()
    return user[0] if user else None


# ---------------------------
# PROFILE FUNCTIONS
# ---------------------------
def save_profile(user_id, name, age, gender, weight, height, goal):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO profiles 
        (user_id, name, age, gender, weight, height, goal)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, name, age, gender, weight, height, goal))

    conn.commit()
    conn.close()


def get_profile(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name, age, gender, weight, height, goal FROM profiles WHERE user_id=?",
        (user_id,)
    )
    data = cursor.fetchone()
    conn.close()

    if data:
        return {
            "name": data[0],
            "age": data[1],
            "gender": data[2],
            "weight": data[3],
            "height": data[4],
            "goal": data[5]
        }
    return None



def update_user_password(email, hashed_password):
    conn = get_connection()
    cursor = conn.cursor()
    
    # Update the password column for the user with the matching email
    cursor.execute(
        "UPDATE users SET password = ? WHERE email = ?",
        (hashed_password, email)
    )
    
    conn.commit()
    changes = conn.total_changes
    conn.close()
    
    # Return True if a row was actually updated
    return changes > 0


