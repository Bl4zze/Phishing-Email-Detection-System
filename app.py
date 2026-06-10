# =============================================
# MAIL SHIELD - PHISHING EMAIL DETECTION SYSTEM
# Streamlit Web Application
# With Image Upload + Free AI Chatbot (Groq)
# + URL Scanner + Smart 3-Tier Verdict System
# =============================================

import streamlit as st
import pickle
import re
import sqlite3
import bcrypt
from datetime import datetime
import nltk
import numpy as np
import os
import socket
import urllib.parse
import requests as req
import random
from groq import Groq
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from PIL import Image
import pytesseract
import cv2
import platform

# ── Tesseract path (Windows only) ──────────────────────────────
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

# ── API key ─────────────────────────────────────────────────────


def get_groq_key():
    return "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"


# Download required NLTK data
nltk.download('stopwords', quiet=True)
nltk.download('punkt',     quiet=True)
nltk.download('wordnet',   quiet=True)
nltk.download('punkt_tab', quiet=True)

# =============================================
# PAGE CONFIGURATION
# =============================================
st.set_page_config(
    page_title="MailShield — Email Safety Checker",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================
# CUSTOM CSS
# =============================================
st.markdown("""
<style>
    @keyframes gradientShift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes fadeSlideDown {
        from { opacity: 0; transform: translateY(-20px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(20px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to   { opacity: 1; }
    }
    @keyframes pulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(99,179,237,0.4); }
        50%       { box-shadow: 0 0 0 12px rgba(99,179,237,0); }
    }
    @keyframes pulseRed {
        0%, 100% { box-shadow: 0 0 0 0 rgba(229,62,62,0.5); }
        50%       { box-shadow: 0 0 0 16px rgba(229,62,62,0); }
    }
    @keyframes pulseGreen {
        0%, 100% { box-shadow: 0 0 0 0 rgba(72,187,120,0.5); }
        50%       { box-shadow: 0 0 0 16px rgba(72,187,120,0); }
    }
    @keyframes pulseOrange {
        0%, 100% { box-shadow: 0 0 0 0 rgba(237,137,54,0.5); }
        50%       { box-shadow: 0 0 0 16px rgba(237,137,54,0); }
    }
    @keyframes shimmer {
        0%   { background-position: -200% center; }
        100% { background-position: 200% center; }
    }
    @keyframes floatUp {
        0%   { transform: translateY(0px); }
        50%  { transform: translateY(-6px); }
        100% { transform: translateY(0px); }
    }
    @keyframes scanLine {
        0%   { top: 0%; opacity: 1; }
        100% { top: 100%; opacity: 0; }
    }
    @keyframes spin {
        from { transform: rotate(0deg); }
        to   { transform: rotate(360deg); }
    }
    @keyframes blink {
        0%, 100% { opacity: 1; }
        50%       { opacity: 0.3; }
    }
    @keyframes barFill {
        from { width: 0%; }
        to   { width: var(--bar-target); }
    }
    @keyframes popIn {
        0%   { opacity: 0; transform: scale(0.7); }
        70%  { transform: scale(1.08); }
        100% { opacity: 1; transform: scale(1); }
    }
    @keyframes ripple {
        0%   { transform: scale(1);   opacity: 0.6; }
        100% { transform: scale(2.5); opacity: 0; }
    }
    @keyframes glowPulse {
        0%, 100% { text-shadow: 0 0 8px rgba(99,179,237,0.5); }
        50%       { text-shadow: 0 0 24px rgba(183,148,244,0.9), 0 0 40px rgba(99,179,237,0.4); }
    }
    @keyframes checkSlide {
        from { opacity: 0; transform: translateX(-16px); }
        to   { opacity: 1; transform: translateX(0); }
    }
    @keyframes radarPing {
        0%   { transform: scale(0.8); opacity: 1; }
        100% { transform: scale(2.2); opacity: 0; }
    }

    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e, #1a1a2e);
        background-size: 400% 400%;
        animation: gradientShift 12s ease infinite;
    }

    .hero-card {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        border: 1px solid rgba(99, 179, 237, 0.3);
        border-radius: 16px;
        padding: 32px;
        text-align: center;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.4);
        animation: fadeSlideDown 0.8s ease forwards, floatUp 4s ease-in-out 1s infinite;
        position: relative;
        overflow: hidden;
    }
    .hero-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        background: linear-gradient(90deg,
            transparent 0%,
            rgba(99,179,237,0.07) 40%,
            rgba(183,148,244,0.1) 50%,
            rgba(99,179,237,0.07) 60%,
            transparent 100%);
        background-size: 200% 100%;
        animation: shimmer 3s linear infinite;
        border-radius: 16px;
        pointer-events: none;
    }
    .hero-card h1 {
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(90deg, #63b3ed, #b794f4, #63b3ed);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: shimmer 3s linear infinite, glowPulse 3s ease-in-out infinite;
        margin: 0 0 8px 0;
    }
    .hero-card p {
        color: #a0aec0;
        font-size: 1.05rem;
        margin: 0;
    }

    .stat-badge {
        background: rgba(99,179,237,0.1);
        border: 1px solid rgba(99,179,237,0.3);
        border-radius: 12px;
        padding: 12px 16px;
        text-align: center;
        animation: fadeSlideUp 0.6s ease forwards;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .stat-badge:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 20px rgba(99,179,237,0.2);
    }

    /* ── Result cards ── */
    .result-danger {
        background: linear-gradient(135deg, rgba(229,62,62,0.15), rgba(197,48,48,0.1));
        border: 2px solid rgba(229,62,62,0.5);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        animation: popIn 0.6s cubic-bezier(0.34,1.56,0.64,1) forwards,
                   pulseRed 2.5s ease-in-out 0.6s infinite;
    }
    .result-safe {
        background: linear-gradient(135deg, rgba(72,187,120,0.15), rgba(47,133,90,0.1));
        border: 2px solid rgba(72,187,120,0.5);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        animation: popIn 0.6s cubic-bezier(0.34,1.56,0.64,1) forwards,
                   pulseGreen 2.5s ease-in-out 0.6s infinite;
    }
    .result-warning {
        background: linear-gradient(135deg, rgba(237,137,54,0.15), rgba(221,107,32,0.1));
        border: 2px solid rgba(237,137,54,0.5);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        animation: popIn 0.6s cubic-bezier(0.34,1.56,0.64,1) forwards,
                   pulseOrange 2.5s ease-in-out 0.6s infinite;
    }

    /* ── Caution checklist box ── */
    .caution-box {
        background: rgba(237,137,54,0.08);
        border: 1px solid rgba(237,137,54,0.3);
        border-radius: 12px;
        padding: 18px 22px;
        margin-top: 16px;
        animation: fadeSlideUp 0.5s ease both;
    }
    .caution-box h4 {
        color: #f6ad55;
        margin: 0 0 12px 0;
        font-size: 0.95rem;
    }
    .caution-box ul {
        margin: 0;
        padding-left: 20px;
        color: #e2e8f0;
        font-size: 0.88rem;
        line-height: 1.9;
    }

    /* ── Trusted badge ── */
    .trusted-badge {
        display: inline-block;
        background: rgba(72,187,120,0.12);
        color: #68d391;
        border: 1px solid rgba(72,187,120,0.3);
        border-radius: 20px;
        padding: 4px 14px;
        font-size: 0.82rem;
        margin-top: 10px;
        animation: fadeIn 0.5s ease;
    }

    .prob-bar-fill {
        height: 100%;
        border-radius: 8px;
        animation: barFill 1.2s cubic-bezier(0.25,0.46,0.45,0.94) forwards;
    }

    .keyword-pill {
        display: inline-block;
        background: rgba(237,137,54,0.2);
        border: 1px solid rgba(237,137,54,0.5);
        color: #ed8936;
        border-radius: 20px;
        padding: 3px 10px;
        font-size: 0.8rem;
        margin: 2px;
        animation: popIn 0.4s ease forwards;
        transition: transform 0.2s ease, background 0.2s ease;
    }
    .keyword-pill:hover {
        transform: scale(1.12);
        background: rgba(237,137,54,0.35);
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255,255,255,0.05);
        border-radius: 12px;
        padding: 6px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: 600;
        transition: background 0.25s ease, transform 0.15s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        transform: translateY(-1px);
    }

    .sidebar-stat {
        background: rgba(255,255,255,0.05);
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 8px;
        font-size: 0.9rem;
        transition: background 0.2s ease, transform 0.2s ease;
        animation: fadeSlideUp 0.5s ease forwards;
    }
    .sidebar-stat:hover {
        background: rgba(99,179,237,0.1);
        transform: translateX(4px);
    }

    .status-dot {
        display: inline-block;
        width: 10px;
        height: 10px;
        background: #48bb78;
        border-radius: 50%;
        animation: blink 1.8s ease-in-out infinite;
        margin-right: 6px;
        box-shadow: 0 0 6px #48bb78;
    }

    .tip-box {
        background: rgba(99,179,237,0.08);
        border-left: 4px solid #63b3ed;
        border-radius: 0 8px 8px 0;
        padding: 12px 16px;
        margin: 8px 0;
        font-size: 0.9rem;
        transition: background 0.2s ease, transform 0.2s ease;
        animation: fadeSlideUp 0.5s ease forwards;
    }
    .tip-box:hover {
        background: rgba(99,179,237,0.15);
        transform: translateX(4px);
    }

    .scan-container {
        position: relative;
        background: rgba(99,179,237,0.05);
        border: 1px solid rgba(99,179,237,0.2);
        border-radius: 12px;
        padding: 16px;
        overflow: hidden;
    }
    .scan-container::after {
        content: '';
        position: absolute;
        left: 0; right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, #63b3ed, transparent);
        animation: scanLine 2s ease-in-out infinite;
    }

    .online-badge {
        display: inline-flex;
        align-items: center;
        background: rgba(72,187,120,0.15);
        border: 1px solid rgba(72,187,120,0.4);
        border-radius: 20px;
        padding: 4px 12px;
        font-size: 0.8rem;
        color: #68d391;
        animation: pulse 2s ease-in-out infinite;
    }

    .step-card {
        flex: 1;
        min-width: 160px;
        background: rgba(99,179,237,0.08);
        border-left: 4px solid #63b3ed;
        border-radius: 0 8px 8px 0;
        padding: 12px 16px;
        transition: background 0.2s ease, transform 0.2s ease;
    }
    .step-card:hover {
        background: rgba(99,179,237,0.18);
        transform: translateY(-3px) scale(1.02);
    }
    .step-card:nth-child(1) { animation: fadeSlideUp 0.4s 0.1s ease both; }
    .step-card:nth-child(2) { animation: fadeSlideUp 0.4s 0.2s ease both; }
    .step-card:nth-child(3) { animation: fadeSlideUp 0.4s 0.3s ease both; }
    .step-card:nth-child(4) { animation: fadeSlideUp 0.4s 0.4s ease both; }

    [data-testid="metric-container"] {
        transition: transform 0.2s ease;
    }
    [data-testid="metric-container"]:hover {
        transform: translateY(-3px);
    }

    .stButton > button {
        transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(99,179,237,0.3) !important;
    }
    .stButton > button[kind="primary"]:hover {
        box-shadow: 0 6px 20px rgba(183,148,244,0.4) !important;
    }

    .check-row {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 14px;
        border-radius: 10px;
        margin-bottom: 8px;
        transition: transform 0.2s ease, background 0.2s ease;
        animation: checkSlide 0.4s ease both;
    }
    .check-row:hover { transform: translateX(4px); }
    .check-row.safe    { background: rgba(72,187,120,0.1);  border-left: 3px solid #48bb78; }
    .check-row.warning { background: rgba(237,137,54,0.1);  border-left: 3px solid #ed8936; }
    .check-row.danger  { background: rgba(229,62,62,0.12);  border-left: 3px solid #e53e3e; }
    .check-row.info    { background: rgba(99,179,237,0.08); border-left: 3px solid #63b3ed; }
    .check-icon   { font-size: 1.2rem; flex-shrink: 0; }
    .check-name   { font-weight: 600; font-size: 0.9rem; color: #e2e8f0; min-width: 160px; }
    .check-detail { font-size: 0.85rem; color: #a0aec0; }

    .url-input-card {
        background: linear-gradient(135deg, rgba(26,26,46,0.9), rgba(22,33,62,0.9));
        border: 1px solid rgba(99,179,237,0.25);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        animation: fadeSlideDown 0.6s ease forwards;
        transition: border-color 0.3s ease, box-shadow 0.3s ease;
    }
    .url-input-card:hover {
        border-color: rgba(99,179,237,0.45);
        box-shadow: 0 4px 24px rgba(99,179,237,0.1);
    }

    .footer-bar {
        text-align: center;
        color: #4a5568;
        font-size: 0.85rem;
        padding: 8px 0;
        animation: fadeSlideUp 1s ease forwards;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    /* ── Auth card ── */
    .auth-card {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        border: 1px solid rgba(99,179,237,0.3);
        border-radius: 20px;
        padding: 36px 32px;
        max-width: 480px;
        margin: 24px auto 0;
        box-shadow: 0 16px 48px rgba(0,0,0,0.5);
        animation: fadeSlideDown 0.7s ease forwards;
        position: relative;
        overflow: hidden;
    }
    .auth-card::before {
        content: '';
        position: absolute; top:0; left:0; right:0; bottom:0;
        background: linear-gradient(90deg,
            transparent 0%, rgba(99,179,237,0.05) 50%, transparent 100%);
        background-size: 200% 100%;
        animation: shimmer 4s linear infinite;
        pointer-events: none;
    }
    .auth-logo {
        text-align: center;
        padding: 28px 0 6px;
    }
    .auth-logo-icon {
        font-size: 3.4rem;
        animation: floatUp 3s ease-in-out infinite;
        display: block;
        margin-bottom: 6px;
    }
    .auth-logo-title {
        font-size: 2.2rem; font-weight: 800;
        background: linear-gradient(90deg,#63b3ed,#b794f4,#63b3ed);
        background-size: 200% auto;
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        animation: shimmer 3s linear infinite, glowPulse 3s ease-in-out infinite;
        margin: 0;
    }
    .auth-logo-sub {
        color: #a0aec0; font-size: 0.9rem; margin: 4px 0 0;
    }
    .auth-section-title {
        font-size: 1.3rem; font-weight: 700;
        color: #e2e8f0; margin: 0 0 4px;
    }
    .auth-section-sub {
        color: #718096; font-size: 0.85rem; margin: 0 0 22px;
    }
    .strength-wrap {
        margin: -6px 0 10px;
    }
    .strength-label {
        font-size: 0.78rem; color: #a0aec0; margin-bottom: 3px;
    }
    .strength-bar-bg {
        background: rgba(255,255,255,0.08);
        border-radius: 4px; height: 5px; overflow: hidden;
    }
    .profile-card {
        background: rgba(99,179,237,0.06);
        border: 1px solid rgba(99,179,237,0.18);
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
        animation: fadeSlideUp 0.4s ease both;
        transition: transform 0.2s ease;
    }
    .profile-card:hover { transform: translateY(-2px); }
    .profile-label {
        font-size: 0.75rem; text-transform: uppercase;
        letter-spacing: 0.8px; color: #63b3ed; margin-bottom: 4px;
    }
    .profile-value {
        font-size: 1rem; font-weight: 600; color: #e2e8f0;
    }


</style>
""", unsafe_allow_html=True)


# =============================================
# DATABASE — USER ACCOUNTS (SQLite + bcrypt)
# =============================================
import sqlite3
import bcrypt
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'mailshield_users.db')

def init_db():
    """Create users table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            email       TEXT    UNIQUE NOT NULL,
            password    TEXT    NOT NULL,
            name        TEXT    NOT NULL,
            created     TEXT    NOT NULL,
            last_login  TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def db_register(email, password, name):
    """
    Register a new user with a bcrypt-hashed password.
    Returns (True, 'OK') on success or (False, reason) on failure.
    """
    if not re.match(r'^[\w\.\+\-]+@[\w\-]+\.[a-z]{2,}$', email.lower()):
        return False, "Please enter a valid email address."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number."

    hashed = bcrypt.hashpw(password.encode('utf-8'),
                           bcrypt.gensalt()).decode('utf-8')
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO users (email, password, name, created) VALUES (?,?,?,?)",
            (email.lower().strip(), hashed, name.strip(),
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        )
        conn.commit()
        conn.close()
        return True, "Account created successfully!"
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."
    except Exception as e:
        return False, f"Registration error: {e}"

def db_login(email, password):
    """
    Verify credentials. Updates last_login timestamp on success.
    Returns (True, name) or (False, None).
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        row  = conn.execute(
            "SELECT password, name FROM users WHERE email = ?",
            (email.lower().strip(),)
        ).fetchone()
        if row and bcrypt.checkpw(password.encode('utf-8'),
                                  row[0].encode('utf-8')):
            conn.execute(
                "UPDATE users SET last_login = ? WHERE email = ?",
                (datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 email.lower().strip())
            )
            conn.commit()
            conn.close()
            return True, row[1]
        conn.close()
        return False, None
    except Exception:
        return False, None

def db_get_user(email):
    """Return (email, name, created, last_login) for the profile page."""
    try:
        conn = sqlite3.connect(DB_PATH)
        row  = conn.execute(
            "SELECT email, name, created, last_login FROM users WHERE email = ?",
            (email.lower().strip(),)
        ).fetchone()
        conn.close()
        return row
    except Exception:
        return None

def db_change_password(email, new_password):
    """Hash and save a new password for an existing user."""
    hashed = bcrypt.hashpw(new_password.encode('utf-8'),
                           bcrypt.gensalt()).decode('utf-8')
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("UPDATE users SET password = ? WHERE email = ?",
                     (hashed, email.lower().strip()))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False

# =============================================
# SESSION STATE INITIALISATION
# =============================================
if 'logged_in'  not in st.session_state:
    st.session_state['logged_in']  = False
if 'user_email' not in st.session_state:
    st.session_state['user_email'] = ''
if 'user_name'  not in st.session_state:
    st.session_state['user_name']  = ''
if 'auth_page'  not in st.session_state:
    st.session_state['auth_page']  = 'login'   # 'login' | 'register'

# =============================================
# AUTH HELPER — PASSWORD STRENGTH
# =============================================
def password_strength(pw):
    score = 0
    if len(pw) >= 8:                           score += 1
    if len(pw) >= 12:                          score += 1
    if re.search(r'[A-Z]', pw):               score += 1
    if re.search(r'[0-9]', pw):               score += 1
    if re.search(r'[^a-zA-Z0-9]', pw):        score += 1
    labels = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong']
    colors = ['#e53e3e', '#ed8936', '#ecc94b', '#68d391', '#38a169']
    return score, labels[min(score, 4)], colors[min(score, 4)]


# =============================================
# LOAD MODEL AND VECTORIZER
# =============================================


@st.cache_resource
def load_model():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(base_dir, 'best_model.pkl')
    vec_path = os.path.join(base_dir, 'tfidf_vectorizer.pkl')
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    with open(vec_path, 'rb') as f:
        vectorizer = pickle.load(f)
    return model, vectorizer


model, vectorizer = load_model()

# =============================================
# TEXT CLEANING
# =============================================
lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))


def clean_email(text):
    if not text or text.strip() == '':
        return ''
    text = text.lower()
    text = re.sub(r'<.*?>',          ' ', text)
    text = re.sub(r'http\S+|www\S+', ' ', text)
    text = re.sub(r'\S+@\S+',        ' ', text)
    text = re.sub(r'[^a-z\s]',       ' ', text)
    tokens = word_tokenize(text)
    tokens = [w for w in tokens if w not in stop_words and len(w) > 2]
    tokens = [lemmatizer.lemmatize(w) for w in tokens]
    return ' '.join(tokens)


# =============================================
# KEYWORD HIGHLIGHTER
# =============================================
PHISHING_KEYWORDS = [
    'verify', 'account', 'password', 'click', 'urgent',
    'suspended', 'confirm', 'login', 'update', 'bank',
    'credit', 'security', 'alert', 'winner', 'prize',
    'free', 'offer', 'limited', 'expire', 'immediately',
    'action', 'required', 'unusual', 'activity', 'risk'
]


def highlight_keywords(text):
    words = text.split()
    highlighted, found = [], []
    for word in words:
        cw = re.sub(r'[^a-z]', '', word.lower())
        if cw in PHISHING_KEYWORDS:
            highlighted.append(f'**:red[{word}]**')
            if cw not in found:
                found.append(cw)
        else:
            highlighted.append(word)
    return ' '.join(highlighted), found

# =============================================
# SMART 3-TIER VERDICT SYSTEM
# =============================================


# ── Trusted sender domains ────────────────────────────────────
TRUSTED_DOMAINS = [
    # Streaming
    'netflix.com', 'spotify.com', 'youtube.com',
    'disneyplus.com', 'hulu.com', 'primevideo.com',
    # Payments
    'paypal.com', 'stripe.com', 'payoneer.com',
    'wise.com', 'mpesa.com', 'visa.com', 'mastercard.com',
    # Banks (Kenya)
    'safaricom.co.ke', 'kcbgroup.com', 'equity.co.ke',
    'cooperative-bank.co.ke', 'ncba.co.ke', 'dtbbank.com',
    # Banks (International)
    'chase.com', 'wellsfargo.com', 'bankofamerica.com',
    'barclays.com', 'hsbc.com', 'standardchartered.com',
    'citibank.com', 'absa.co.za',
    # Big Tech
    'google.com', 'gmail.com', 'microsoft.com', 'outlook.com',
    'apple.com', 'amazon.com', 'yahoo.com', 'dropbox.com',
    'zoom.us', 'slack.com', 'adobe.com', 'salesforce.com',
    # Social Media
    'facebook.com', 'instagram.com', 'linkedin.com',
    'twitter.com', 'x.com', 'tiktok.com', 'snapchat.com',
    # E-commerce
    'ebay.com', 'jumia.co.ke', 'alibaba.com', 'aliexpress.com',
    # Telecoms (Kenya)
    'airtel.co.ke', 'telkom.co.ke',
    # Universities (Kenya)
    'karatina.ac.ke', 'uonbi.ac.ke', 'ku.ac.ke',
    'strathmore.edu', 'mku.ac.ke', 'jkuat.ac.ke',
    # Dev / cloud tools
    'github.com', 'gitlab.com', 'atlassian.com',
    'aws.amazon.com', 'azure.com', 'cloud.google.com',
]

# ── Language typical of real security / billing emails ────────
SECURITY_PHRASES = [
    'if this was you', 'if you did not', 'no further action',
    'through our official', 'official website', 'official app',
    'we noticed', 'unusual sign', 'new device', 'new location',
    'billing information', 'payment method', 'update your billing',
    'trouble processing', 'payment failed', 'service interruption',
    'account page', 'visit your account', 'log into your account',
    'account settings', 'manage your account', 'review your account',
    'security team', 'keep your account secure', 'protect your account',
    'recent activity', 'sign-in activity', 'login activity',
    'subscription', 'renewal', 'invoice', 'receipt',
]

# ── Language that is a strong red flag even from trusted senders
RED_FLAG_PHRASES = [
    'click here immediately', 'act now', 'verify immediately',
    'suspended immediately', 'permanently closed', 'account terminated',
    'provide your password', 'confirm your password',
    'update your password', 'enter your details below',
    'limited time offer', 'expires in 24 hours', 'last warning',
    'you have been selected', 'you are a winner',
    'claim your prize', 'free gift', 'wire transfer',
    'send money now', 'western union', 'gift card',
]


def extract_sender_domain(email_text):
    """Pull sender domain from From: header or any email in text."""
    m = re.search(
        r'from[:\s]+[\w\.\+\-]+@([\w\.\-]+)',
        email_text, re.IGNORECASE
    )
    if m:
        return m.group(1).lower().strip()
    all_emails = re.findall(r'[\w\.\+\-]+@([\w\.\-]+)', email_text)
    return all_emails[0].lower().strip() if all_emails else None


def is_trusted_domain(domain):
    """True if domain or any parent domain is in the trusted list."""
    if not domain:
        return False
    domain = domain.lower().strip()
    return any(domain == t or domain.endswith('.' + t) for t in TRUSTED_DOMAINS)


def count_security_phrases(email_text):
    t = email_text.lower()
    return sum(1 for p in SECURITY_PHRASES if p in t)


def count_red_flags(email_text):
    t = email_text.lower()
    return sum(1 for p in RED_FLAG_PHRASES if p in t)


def get_smart_verdict(prediction, phishing_prob, email_text):
    """
    Returns one of three verdicts:
      'legitimate' — model says safe
      'caution'    — model flagged it but trusted signals found
      'phishing'   — model flagged it, no trusted override

    Also returns (domain, trusted) for display.
    """
    domain = extract_sender_domain(email_text)
    trusted = is_trusted_domain(domain)
    security_count = count_security_phrases(email_text)
    red_flag_count = count_red_flags(email_text)

    # Model says legitimate → always legitimate
    if prediction == 0:
        return 'legitimate', domain, trusted

    # Model says phishing — check for overrides
    # Strong red flags override trusted domain
    if red_flag_count >= 2:
        return 'phishing', domain, trusted

    # Trusted sender + security notification language → CAUTION
    if trusted and security_count >= 1:
        return 'caution', domain, trusted

    # Trusted sender alone with relatively low phishing prob → CAUTION
    if trusted and phishing_prob < 75:
        return 'caution', domain, trusted

    return 'phishing', domain, trusted

# =============================================
# IMAGE / OCR
# =============================================


def preprocess_image_for_ocr(pil_image):
    img = np.array(pil_image)
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY) if len(
        img.shape) == 3 else img
    h, w = gray.shape
    if w < 1000:
        scale = 1000 / w
        gray = cv2.resize(gray, (int(w * scale), int(h * scale)),
                          interpolation=cv2.INTER_CUBIC)
    denoised = cv2.fastNlMeansDenoising(gray, h=10)
    processed = cv2.adaptiveThreshold(denoised, 255,
                                      cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                      cv2.THRESH_BINARY, 11, 2)
    return Image.fromarray(processed)


def extract_text_from_image(pil_image):
    try:
        processed = preprocess_image_for_ocr(pil_image)
        text = pytesseract.image_to_string(
            processed, config=r'--oem 3 --psm 6')
        return re.sub(r'\n{3,}', '\n\n', text).strip(), None
    except Exception as e:
        return None, str(e)

# =============================================
# PREDICTION
# =============================================


def run_prediction(email_text):
    cleaned = clean_email(email_text)
    if not cleaned.strip():
        return None
    vectorized = vectorizer.transform([cleaned])
    prediction = model.predict(vectorized)[0]
    try:
        probs = model.predict_proba(vectorized)[0]
        confidence = max(probs) * 100
        phishing_prob = probs[1] * 100
        legit_prob = probs[0] * 100
    except AttributeError:
        score = model.decision_function(vectorized)[0]
        confidence = min(abs(score) * 20 + 70, 99)
        phishing_prob = confidence if prediction == 1 else 100 - confidence
        legit_prob = 100 - phishing_prob
    return {
        'prediction': prediction,
        'confidence': confidence,
        'phishing_prob': phishing_prob,
        'legit_prob': legit_prob,
        'cleaned_text': cleaned
    }

# =============================================
# URL SCANNER
# =============================================


def scan_url(url):
    url = url.strip()
    url_for_parse = url if url.startswith(
        ('http://', 'https://')) else 'http://' + url
    result = {
        'url': url, 'risk_level': 'unknown',
        'risk_score': 0, 'checks': [], 'domain': '', 'urlhaus': None,
    }
    try:
        parsed = urllib.parse.urlparse(url_for_parse)
        domain = parsed.netloc.lower()
        if ':' in domain:
            domain = domain.split(':')[0]
        result['domain'] = domain
        path = parsed.path
    except Exception:
        result['risk_level'] = 'error'
        return result

    score, checks = 0, []

    # 1. HTTPS
    if url.startswith('https://'):
        checks.append({'name': 'HTTPS Protocol', 'status': 'safe',
                       'detail': 'Site uses encrypted HTTPS — good sign ✅'})
    elif url.startswith('http://'):
        score += 20
        checks.append({'name': 'HTTPS Protocol', 'status': 'warning',
                       'detail': 'Site uses unencrypted HTTP — data may not be safe'})
    else:
        score += 10
        checks.append({'name': 'HTTPS Protocol', 'status': 'warning',
                       'detail': 'No protocol specified — defaulted to HTTP for analysis'})

    # 2. IP address
    if re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', domain):
        score += 35
        checks.append({'name': 'IP Address URL', 'status': 'danger',
                       'detail': 'URL uses a raw IP address — strong phishing signal'})
    else:
        checks.append({'name': 'IP Address URL', 'status': 'safe',
                       'detail': 'URL uses a proper domain name ✅'})

    # 3. URL length
    url_len = len(url)
    if url_len > 100:
        score += 15
        checks.append({'name': 'URL Length', 'status': 'warning',
                       'detail': f'Very long URL ({url_len} chars) — phishing URLs are often unusually long'})
    elif url_len > 75:
        score += 7
        checks.append({'name': 'URL Length', 'status': 'warning',
                       'detail': f'Moderately long URL ({url_len} chars) — worth double-checking'})
    else:
        checks.append({'name': 'URL Length', 'status': 'safe',
                       'detail': f'URL length looks normal ({url_len} chars) ✅'})

    # 4. @ symbol
    if '@' in url:
        score += 30
        checks.append({'name': '@ Symbol in URL', 'status': 'danger',
                       'detail': '@ in URL tricks browsers — everything before it is ignored'})
    else:
        checks.append({'name': '@ Symbol in URL', 'status': 'safe',
                       'detail': 'No @ symbol found in URL ✅'})

    # 5. Double slash
    if '//' in path:
        score += 15
        checks.append({'name': 'Double Slash', 'status': 'warning',
                       'detail': 'Double // in path — used to trick redirect-detection systems'})
    else:
        checks.append({'name': 'Double Slash', 'status': 'safe',
                       'detail': 'No suspicious double slash in path ✅'})

    # 6. Hyphens
    base_domain = domain.split('.')
    domain_name = base_domain[0] if base_domain else domain
    hyphen_count = domain_name.count('-')
    if hyphen_count >= 4:
        score += 20
        checks.append({'name': 'Hyphens in Domain', 'status': 'danger',
                       'detail': f'{hyphen_count} hyphens — attackers use hyphens to mimic trusted brands'})
    elif hyphen_count >= 2:
        score += 8
        checks.append({'name': 'Hyphens in Domain', 'status': 'warning',
                       'detail': f'{hyphen_count} hyphens in domain — slightly unusual'})
    else:
        checks.append({'name': 'Hyphens in Domain', 'status': 'safe',
                       'detail': 'Hyphen usage in domain looks normal ✅'})

    # 7. Subdomain depth
    parts = domain.split('.')
    sub_count = max(0, len(parts) - 2)
    if sub_count >= 3:
        score += 25
        checks.append({'name': 'Subdomain Depth', 'status': 'danger',
                       'detail': f'{sub_count} subdomains — attackers hide real domain at the end'})
    elif sub_count == 2:
        score += 8
        checks.append({'name': 'Subdomain Depth', 'status': 'warning',
                       'detail': 'Multiple subdomains — double-check you trust the root domain'})
    else:
        checks.append({'name': 'Subdomain Depth', 'status': 'safe',
                       'detail': 'Normal subdomain structure ✅'})

    # 8. Suspicious TLD
    SUSPICIOUS_TLDS = {
        '.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top',
        '.work', '.click', '.link', '.online', '.site',
        '.website', '.space', '.pw', '.cc', '.icu', '.buzz',
    }
    tld = '.' + parts[-1] if len(parts) >= 2 else ''
    if tld.lower() in SUSPICIOUS_TLDS:
        score += 20
        checks.append({'name': 'Suspicious TLD', 'status': 'danger',
                       'detail': f'TLD "{tld}" is heavily used in phishing campaigns'})
    else:
        checks.append({'name': 'Suspicious TLD', 'status': 'safe',
                       'detail': f'TLD "{tld}" appears legitimate ✅'})

    # 9. Brand keywords
    BRAND_KEYWORDS = [
        'paypal', 'amazon', 'ebay', 'microsoft', 'apple',
        'google', 'facebook', 'instagram', 'netflix', 'bank',
        'account', 'secure', 'login', 'signin', 'verify',
        'update', 'confirm', 'password', 'auth', 'wallet',
    ]
    full_url_lower = url.lower()
    found_kw = [kw for kw in BRAND_KEYWORDS if kw in full_url_lower]
    if len(found_kw) >= 3:
        score += 25
        checks.append({'name': 'Phishing Keywords', 'status': 'danger',
                       'detail': f'Multiple suspicious keywords: {", ".join(found_kw[:6])}'})
    elif len(found_kw) >= 1:
        score += 10
        checks.append({'name': 'Phishing Keywords', 'status': 'warning',
                       'detail': f'Suspicious keyword(s) in URL: {", ".join(found_kw)}'})
    else:
        checks.append({'name': 'Phishing Keywords', 'status': 'safe',
                       'detail': 'No suspicious phishing keywords in URL ✅'})

    # 10. URL shorteners
    SHORTENERS = [
        'bit.ly', 'tinyurl.com', 'goo.gl', 't.co', 'ow.ly',
        'is.gd', 'buff.ly', 'adf.ly', 'bit.do', 'rb.gy', 'cutt.ly',
    ]
    if any(s in domain for s in SHORTENERS):
        score += 20
        checks.append({'name': 'URL Shortener', 'status': 'warning',
                       'detail': 'Shortened URL — real destination is hidden'})
    else:
        checks.append({'name': 'URL Shortener', 'status': 'safe',
                       'detail': 'No URL shortener detected ✅'})

    # 11. Digit ratio
    if domain:
        digits = sum(c.isdigit() for c in domain_name)
        if digits / max(len(domain_name), 1) > 0.4:
            score += 15
            checks.append({'name': 'Digit Ratio', 'status': 'warning',
                           'detail': f'High digit proportion in domain ({digits}/{len(domain_name)} chars)'})
        else:
            checks.append({'name': 'Digit Ratio', 'status': 'safe',
                           'detail': 'Digit usage in domain looks normal ✅'})

    # 12. DNS resolution
    try:
        socket.setdefaulttimeout(3)
        socket.gethostbyname(domain)
        checks.append({'name': 'Domain Resolution', 'status': 'safe',
                       'detail': f'"{domain}" resolves successfully ✅'})
    except socket.gaierror:
        score += 20
        checks.append({'name': 'Domain Resolution', 'status': 'danger',
                       'detail': f'"{domain}" does not resolve — may be fake or typo-squatted'})
    except Exception:
        checks.append({'name': 'Domain Resolution', 'status': 'info',
                       'detail': 'Could not verify domain resolution (timeout)'})

    # 13. URLhaus lookup
    try:
        lookup_url = url if url.startswith(
            ('http://', 'https://')) else 'http://' + url
        resp = req.post('https://urlhaus-api.abuse.ch/v1/url/',
                        data={'url': lookup_url}, timeout=6)
        uh_data = resp.json()
        query_status = uh_data.get('query_status', '')
        if query_status == 'is_available':
            score += 60
            threat = uh_data.get('threat', 'malware')
            url_status = uh_data.get('url_status', 'unknown')
            result['urlhaus'] = {'listed': True,
                                 'threat': threat, 'url_status': url_status}
            checks.append({'name': 'URLhaus DB', 'status': 'danger',
                           'detail': f'🚨 LISTED in URLhaus! Threat: {threat} | Status: {url_status}'})
        elif query_status == 'no_results':
            result['urlhaus'] = {'listed': False}
            checks.append({'name': 'URLhaus DB', 'status': 'safe',
                           'detail': 'Not found in URLhaus malware database ✅'})
        else:
            result['urlhaus'] = None
            checks.append({'name': 'URLhaus DB', 'status': 'info',
                           'detail': f'URLhaus returned: {query_status}'})
    except req.exceptions.Timeout:
        result['urlhaus'] = None
        checks.append({'name': 'URLhaus DB', 'status': 'info',
                       'detail': 'URLhaus lookup timed out'})
    except Exception as e:
        result['urlhaus'] = None
        checks.append({'name': 'URLhaus DB', 'status': 'info',
                       'detail': f'Could not reach URLhaus ({type(e).__name__})'})

    result['risk_score'] = min(score, 100)
    result['checks'] = checks
    result['risk_level'] = 'high' if score >= 60 else (
        'medium' if score >= 25 else 'low')
    return result

# =============================================
# RESULTS DISPLAY — 3-TIER VERDICT
# =============================================


def display_results(result, original_text):

    # ── Determine smart verdict ───────────────────────────────
    verdict, sender_domain, trusted = get_smart_verdict(
        result['prediction'],
        result['phishing_prob'],
        original_text
    )

    # ── Verdict card ──────────────────────────────────────────
    if verdict == 'phishing':
        st.markdown("""
        <div class='result-danger'>
            <div style='font-size:3.5rem; animation: floatUp 2s ease-in-out infinite'>🚨</div>
            <h2 style='color:#fc8181; margin:8px 0; letter-spacing:2px'>PHISHING DETECTED</h2>
            <p style='color:#feb2b2'>
                This email shows strong signs of a phishing attempt.<br>
                <strong>Do NOT click any links or share personal information.</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)

    elif verdict == 'caution':
        domain_display = sender_domain if sender_domain else "the sender's website"
        st.markdown(f"""
        <div class='result-warning'>
            <div style='font-size:3.5rem; animation: floatUp 2s ease-in-out infinite'>⚠️</div>
            <h2 style='color:#f6ad55; margin:8px 0; letter-spacing:2px'>LOOKS LEGITIMATE — STAY CAUTIOUS</h2>
            <p style='color:#fbd38d'>
                This email appears to come from a <strong>recognised sender</strong>
                and uses language typical of real security or billing notifications.<br>
                However, please <strong>verify independently</strong> before taking any action.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Trusted domain badge
        if trusted and sender_domain:
            st.markdown(
                f'<div style="margin-top:10px">'
                f'<span class="trusted-badge">✅ Recognised sender domain: {sender_domain}</span>'
                f'</div>',
                unsafe_allow_html=True
            )

        # Verification checklist
        st.markdown(f"""
        <div class='caution-box'>
            <h4>✅ How to verify this email is genuine:</h4>
            <ul>
                <li>Do <strong>NOT</strong> click any links inside this email</li>
                <li>Open your browser and go directly to
                    <strong>{domain_display}</strong> by typing it yourself</li>
                <li>Log into your account there and check if the
                    notification matches what you received</li>
                <li>Check the sender's email address carefully — make sure it is exactly
                    <strong>{domain_display}</strong> and not a lookalike
                    such as <em>{domain_display.replace('.', '1.') if sender_domain else 'fake-domain.com'}</em></li>
                <li>If in doubt, call the company's official support number
                    found on their official website</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    else:  # legitimate
        st.markdown("""
        <div class='result-safe'>
            <div style='font-size:3.5rem; animation: floatUp 2s ease-in-out infinite'>✅</div>
            <h2 style='color:#68d391; margin:8px 0; letter-spacing:2px'>LOOKS LEGITIMATE</h2>
            <p style='color:#9ae6b4'>
                No phishing patterns were detected in this email.<br>
                <strong>Always stay cautious — no system is 100% perfect.</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    # ── Confidence breakdown ──────────────────────────────────
    st.markdown("#### 📊 Confidence Breakdown")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🔴 Phishing Risk",    f"{result['phishing_prob']:.1f}%")
    with col2:
        st.metric("🟢 Legit Score",      f"{result['legit_prob']:.1f}%")
    with col3:
        st.metric("🎯 Model Confidence", f"{result['confidence']:.1f}%")

    # Animated probability bar
    ph = result['phishing_prob'] / 100
    bar_color = "#fc8181" if ph > 0.5 else "#68d391"
    bar_pct = f"{result['phishing_prob']:.0f}%"
    st.markdown(f"""
    <div style='margin:10px 0 4px 0; font-size:0.85rem; color:#a0aec0'>
        Phishing probability meter
    </div>
    <div style='background:rgba(255,255,255,0.1); border-radius:8px; height:14px;
                overflow:hidden; position:relative'>
        <div style='
            width:{bar_pct};
            background:linear-gradient(90deg, {bar_color}88, {bar_color});
            height:100%;
            border-radius:8px;
            --bar-target:{bar_pct};
            position:relative;
            overflow:hidden;
        '>
            <div style='
                position:absolute; inset:0;
                background:linear-gradient(90deg,
                    transparent 0%, rgba(255,255,255,0.25) 50%, transparent 100%);
                background-size:200% 100%;
                animation: shimmer 1.8s linear infinite;
            '></div>
        </div>
    </div>
    <div style='display:flex; justify-content:space-between; font-size:0.78rem;
                color:#718096; margin-top:4px'>
        <span>Safe 🟢</span><span>Risky 🔴</span>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    # ── Keyword scan ──────────────────────────────────────────
    st.markdown("#### 🔑 Suspicious Keyword Scan")
    highlighted_text, found_keywords = highlight_keywords(original_text)
    if found_keywords:
        pills_html = " ".join(
            [f"<span class='keyword-pill' style='animation-delay:{i*0.06}s'>⚠️ {k}</span>"
             for i, k in enumerate(found_keywords)]
        )
        st.markdown(
            f"<div style='margin-bottom:10px'>Found <strong>{len(found_keywords)}"
            f"</strong> suspicious keyword(s):</div>{pills_html}",
            unsafe_allow_html=True
        )
        with st.expander("📄 View Email with Highlighted Keywords"):
            st.markdown(highlighted_text)
    else:
        st.success("✅ No suspicious keywords detected in this email.")

    st.write("")

    # ── Email statistics ──────────────────────────────────────
    st.markdown("#### 📈 Email Statistics")
    words = original_text.split()
    unique_words = len(set(w.lower() for w in words))
    urls = len(re.findall(r'http\S+|www\S+', original_text))
    emails_found = len(re.findall(r'\S+@\S+', original_text))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📝 Words",        len(words))
    c2.metric("🔤 Unique Words", unique_words)
    c3.metric("🔗 URLs Found",   urls)
    c4.metric("📧 Emails Found", emails_found)

    with st.expander("🔍 View Preprocessed Text (what the model sees)"):
        st.code(result['cleaned_text'], language=None)
        st.caption(
            "HTML, URLs, stop-words and punctuation are stripped before analysis.")

    # ── Safety tips ───────────────────────────────────────────
    st.write("")
    if verdict == 'phishing':
        st.markdown("#### 🛡️ What should you do?")
        tips = [
            "🚫 **Do not click** any links or buttons in this email.",
            "🔐 **Do not enter** your password, credit card, or personal details.",
            "📤 **Report** the email to your IT team or email provider.",
            "🗑️ **Delete** the email and empty your trash folder.",
            "🔔 If you already clicked — **change your passwords immediately**.",
        ]
        for i, tip in enumerate(tips):
            st.markdown(
                f"<div class='tip-box' style='animation-delay:{i*0.1}s'>{tip}</div>",
                unsafe_allow_html=True
            )
    elif verdict == 'caution':
        st.markdown("#### 🛡️ Stay Safe")
        tips = [
            "🔍 **Do not click links** in the email — go to the website directly instead.",
            "🌐 **Type the website address** yourself in your browser rather than clicking.",
            "📞 **Call the company** using a phone number from their official website if unsure.",
            "🔒 **Check the sender** email address very carefully for any subtle differences.",
        ]
        for i, tip in enumerate(tips):
            st.markdown(
                f"<div class='tip-box' style='animation-delay:{i*0.1}s'>{tip}</div>",
                unsafe_allow_html=True
            )

# =============================================
# GROQ AI CHATBOT
# =============================================


def get_groq_response(user_message, chat_history):
    try:
        client = Groq(api_key=get_groq_key())
        messages = [
            {
                "role": "system",
                "content": """You are MailShield AI — a friendly, expert cybersecurity
assistant built into a Phishing Email Detection System.

Your role:
1. Help users understand phishing emails and how to identify them
2. Educate users about cybersecurity best practices
3. Explain how this phishing detection system works
4. Guide users on what to do if they clicked a phishing link
5. Answer questions about NLP and machine learning in simple terms
6. Help users understand URL safety and malicious links

About this system:
- Uses TF-IDF + ML models (Naïve Bayes, Logistic Regression, SVM, Random Forest)
- Smart 3-tier verdict: ✅ Legitimate | ⚠️ Caution | 🚨 Phishing
- The CAUTION verdict means the sender is a known organisation but the
  user should verify the email independently before taking action
- Four modules: paste text, screenshot OCR, URL scanner, AI chatbot
- URL Scanner uses heuristic analysis + URLhaus malware database

Tone: Friendly, clear, and helpful. Use bullet points and emojis.
Keep answers concise (3–6 lines) unless more detail is needed."""
            }
        ]
        for msg in chat_history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": user_message})

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            max_tokens=1024,
            temperature=0.7
        )
        return response.choices[0].message.content, None

    except Exception as e:
        err = str(e)
        if "401" in err or "invalid_api_key" in err.lower():
            return None, ("❌ **Invalid API Key.** Check the key in the code.\n\n"
                          "Get a free key at 👉 https://console.groq.com")
        elif "429" in err or "rate_limit" in err.lower():
            return None, "⚠️ **Rate limit reached.** Wait a few seconds and try again."
        else:
            return None, f"⚠️ **Unexpected error:** {err}"



# =============================================
# AUTH PAGE  (Login + Register)
# =============================================
def show_auth_page():
    """Renders login / register UI. Calls st.rerun() when authenticated."""

    # ── Centred logo ──────────────────────────────────────────
    st.markdown("""
    <div class='auth-logo'>
        <span class='auth-logo-icon'>🛡️</span>
        <h1 class='auth-logo-title'>MailShield</h1>
        <p class='auth-logo-sub'>AI-powered phishing email detection</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    # ── Login / Register toggle ───────────────────────────────
    ta, tb = st.columns(2)
    with ta:
        if st.button(
            "🔑 Login",
            use_container_width=True,
            type="primary" if st.session_state['auth_page'] == 'login' else "secondary",
            key="toggle_login"
        ):
            st.session_state['auth_page'] = 'login'
            st.rerun()
    with tb:
        if st.button(
            "📝 Create Account",
            use_container_width=True,
            type="primary" if st.session_state['auth_page'] == 'register' else "secondary",
            key="toggle_register"
        ):
            st.session_state['auth_page'] = 'register'
            st.rerun()

    # ── LOGIN ─────────────────────────────────────────────────
    if st.session_state['auth_page'] == 'login':
        st.markdown("""
        <div class='auth-card'>
            <div class='auth-section-title'>Welcome back 👋</div>
            <div class='auth-section-sub'>Sign in to your MailShield account</div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):
            login_email = st.text_input(
                "📧 Email Address",
                placeholder="you@example.com"
            )
            login_pw = st.text_input(
                "🔒 Password",
                type="password",
                placeholder="Your password"
            )
            login_submit = st.form_submit_button(
                "🔑 Sign In",
                use_container_width=True,
                type="primary"
            )

        if login_submit:
            if not login_email or not login_pw:
                st.warning("⚠️ Please enter both your email and password.")
            else:
                with st.spinner("Verifying your credentials…"):
                    ok, name = db_login(login_email, login_pw)
                if ok:
                    st.session_state['logged_in']  = True
                    st.session_state['user_email'] = login_email.lower().strip()
                    st.session_state['user_name']  = name
                    st.success(f"✅ Welcome back, **{name}**! Loading your dashboard…")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ Incorrect email or password. "
                             "Please check your details and try again.")

        st.markdown("""
        <div style='text-align:center; color:#718096; font-size:0.85rem; margin-top:14px'>
            Don't have an account yet?
            Click <strong style='color:#63b3ed'>Create Account</strong> above — it's free!
        </div>
        """, unsafe_allow_html=True)

    # ── REGISTER ──────────────────────────────────────────────
    else:
        st.markdown("""
        <div class='auth-card'>
            <div class='auth-section-title'>Create your account 🚀</div>
            <div class='auth-section-sub'>Join MailShield and stay protected</div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("register_form", clear_on_submit=False):
            reg_name  = st.text_input("👤 Full Name",     placeholder="John Doe")
            reg_email = st.text_input("📧 Email Address", placeholder="you@example.com")
            reg_pw    = st.text_input(
                "🔒 Password",
                type="password",
                placeholder="Min 8 chars · 1 uppercase · 1 number"
            )

            # Password strength indicator
            if reg_pw:
                sc, lbl, col = password_strength(reg_pw)
                pct = (sc / 5) * 100
                st.markdown(f"""
                <div class='strength-wrap'>
                    <div class='strength-label'>
                        Strength: <strong style='color:{col}'>{lbl}</strong>
                    </div>
                    <div class='strength-bar-bg'>
                        <div style='width:{pct:.0f}%; background:{col};
                                    height:100%; border-radius:4px;
                                    transition:width .4s ease'></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            reg_confirm = st.text_input(
                "🔒 Confirm Password",
                type="password",
                placeholder="Repeat your password"
            )
            reg_agree = st.checkbox(
                "I agree to use MailShield responsibly and acknowledge that "
                "it is provided for personal and educational use only."
            )
            reg_submit = st.form_submit_button(
                "🚀 Create Account",
                use_container_width=True,
                type="primary"
            )

        if reg_submit:
            if not all([reg_name, reg_email, reg_pw, reg_confirm]):
                st.warning("⚠️ Please fill in all fields.")
            elif reg_pw != reg_confirm:
                st.error("❌ Passwords do not match. Please try again.")
            elif not reg_agree:
                st.warning("⚠️ Please tick the agreement checkbox to continue.")
            else:
                with st.spinner("Creating your account…"):
                    ok, msg = db_register(reg_email, reg_pw, reg_name)
                if ok:
                    st.success(f"🎉 {msg} "
                               "You can now sign in using the **Login** tab.")
                    st.session_state['auth_page'] = 'login'
                    st.balloons()
                    st.rerun()
                else:
                    st.error(f"❌ {msg}")

        st.markdown("""
        <div style='text-align:center; color:#718096; font-size:0.85rem; margin-top:14px'>
            Already have an account?
            Click <strong style='color:#63b3ed'>Login</strong> above to sign in.
        </div>
        """, unsafe_allow_html=True)

    # ── Footer on auth page ───────────────────────────────────
    st.markdown("""
    <div style='text-align:center; color:#4a5568; font-size:0.78rem;
                margin-top:40px; padding-bottom:20px'>
        🛡️ MailShield &nbsp;·&nbsp; Built with Python, NLP &amp; Machine Learning
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# PROFILE TAB  (injected as tab5 inside show_main_app)
# ─────────────────────────────────────────────
def render_profile_tab():
    st.markdown("### 👤 My Profile")
    user = db_get_user(st.session_state['user_email'])

    if not user:
        st.error("Could not load profile. Please log out and sign back in.")
        return

    email, name, created, last_login = user

    # Avatar banner
    st.markdown(f"""
    <div style='text-align:center; padding:20px 0 10px'>
        <div style='font-size:4rem; animation:floatUp 3s ease-in-out infinite'>👤</div>
        <h2 style='margin:8px 0 2px; color:#e2e8f0'>{name}</h2>
        <p style='color:#a0aec0; margin:0; font-size:0.9rem'>{email}</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Info cards
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        <div class='profile-card'>
            <div class='profile-label'>📧 Email Address</div>
            <div class='profile-value'>{email}</div>
        </div>
        <div class='profile-card'>
            <div class='profile-label'>📅 Member Since</div>
            <div class='profile-value'>{created.split(' ')[0] if created else '—'}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class='profile-card'>
            <div class='profile-label'>👤 Full Name</div>
            <div class='profile-value'>{name}</div>
        </div>
        <div class='profile-card'>
            <div class='profile-label'>🕐 Last Login</div>
            <div class='profile-value'>{last_login if last_login else 'First login'}</div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Change password
    st.markdown("#### 🔐 Change Password")
    with st.form("change_pw_form"):
        old_pw   = st.text_input("Current Password",    type="password")
        new_pw   = st.text_input("New Password",         type="password",
                                 placeholder="Min 8 chars · 1 uppercase · 1 number")

        # strength bar
        if new_pw:
            sc, lbl, col = password_strength(new_pw)
            pct = (sc / 5) * 100
            st.markdown(f"""
            <div class='strength-wrap'>
                <div class='strength-label'>
                    Strength: <strong style='color:{col}'>{lbl}</strong>
                </div>
                <div class='strength-bar-bg'>
                    <div style='width:{pct:.0f}%; background:{col};
                                height:100%; border-radius:4px;
                                transition:width .4s ease'></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        conf_pw  = st.text_input("Confirm New Password", type="password")
        save_btn = st.form_submit_button("💾 Update Password",
                                         use_container_width=True)

    if save_btn:
        if not all([old_pw, new_pw, conf_pw]):
            st.warning("⚠️ Please fill in all password fields.")
        elif new_pw != conf_pw:
            st.error("❌ New passwords do not match.")
        else:
            # Verify current password
            ok, _ = db_login(email, old_pw)
            if not ok:
                st.error("❌ Your current password is incorrect.")
            else:
                sc, _, _ = password_strength(new_pw)
                if sc < 2:
                    st.error("❌ New password is too weak. "
                             "Add uppercase letters and numbers.")
                else:
                    if db_change_password(email, new_pw):
                        st.success("✅ Password updated successfully!")
                    else:
                        st.error("❌ Something went wrong. Please try again.")


# =============================================
# ENTRY POINT — LOGIN GUARD
# =============================================
if not st.session_state['logged_in']:
    show_auth_page()
    st.stop()

# ── Authenticated from here down ──────────────────────────────

# =============================================
# HEADER
# =============================================
st.markdown("""
<div class='hero-card'>
    <h1>🛡️ MailShield</h1>
    <p>AI-powered phishing detection — analyse emails, scan URLs,
       upload screenshots, or ask our security assistant</p>
    <div style='margin-top:14px'>
        <span class='online-badge'>
            <span class='status-dot'></span> System Online &amp; Ready
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

# =============================================
# SIDEBAR
# =============================================
with st.sidebar:
    st.markdown("## 🛡️ MailShield")
    st.markdown("---")
    # ── Logged-in user card + logout ─────────────────────────
    if st.session_state.get('logged_in'):
        st.markdown(f"""
    <div style='background:rgba(99,179,237,0.08);border:1px solid rgba(99,179,237,0.2);
                border-radius:10px;padding:12px 14px;margin-bottom:8px'>
        <div style='font-size:0.75rem;color:#63b3ed;text-transform:uppercase;
                    letter-spacing:0.6px;margin-bottom:2px'>Signed in as</div>
        <div style='color:#e2e8f0;font-weight:600'>{st.session_state['user_name']}</div>
        <div style='color:#a0aec0;font-size:0.8rem'>{st.session_state['user_email']}</div>
    </div>
    """, unsafe_allow_html=True)
        if st.button("🚪 Log Out", use_container_width=True, key="logout_btn"):
            for k in ['logged_in','user_email','user_name',
                      'chat_history','tip_index','url_scan_result',
                      'text_input','url_input','pending_question']:
                st.session_state.pop(k, None)
            st.session_state['auth_page'] = 'login'
            st.rerun()
        st.markdown("---")

    st.markdown("### 🚀 How to Use")
    st.markdown("""
    <div class='tip-box' style='animation-delay:0.1s'>📋 <strong>Tab 1:</strong> Paste email text and click Analyze</div>
    <div class='tip-box' style='animation-delay:0.2s'>🖼️ <strong>Tab 2:</strong> Upload a screenshot of any email</div>
    <div class='tip-box' style='animation-delay:0.3s'>🔗 <strong>Tab 3:</strong> Scan any URL for safety</div>
    <div class='tip-box' style='animation-delay:0.4s'>🤖 <strong>Tab 4:</strong> Ask the AI security assistant</div>
    <div class='tip-box' style='animation-delay:0.5s'>👤 <strong>Tab 5:</strong> View your profile &amp; change password</div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 🎯 Verdict Guide")
    st.error("🚨 **Phishing** — Delete immediately")
    st.warning("⚠️ **Caution** — Verify before acting")
    st.success("✅ **Legitimate** — Appears safe")

    st.markdown("---")
    st.markdown("### ⚙️ System Status")
    status_items = [
        ("🤖", "Model",      type(model).__name__),
        ("📐", "Vectorizer", "TF-IDF · 5,000 features"),
        ("👁️", "OCR Engine", "Tesseract"),
        ("🔗", "URL Scanner", "Heuristic + URLhaus"),
        ("💬", "Chatbot",    "Llama 3 via Groq"),
        ("🟢", "Status",     "Online &amp; Ready"),
    ]
    for i, (icon, label, value) in enumerate(status_items):
        st.markdown(
            f"<div class='sidebar-stat' style='animation-delay:{i*0.08}s'>"
            f"{icon} <strong>{label}:</strong> {value}</div>",
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.markdown("### 🧠 Did You Know?")
    tips_pool = [
        "Over **3.4 billion** phishing emails are sent every day worldwide.",
        "94% of malware is delivered via email.",
        "Phishing attacks account for **36%** of all data breaches.",
        "Legitimate companies **never** ask for your password via email.",
        "**Typosquatting** — fake domains like 'paypa1.com' — tricks millions yearly.",
        "A URL with an IP address instead of a domain is almost always suspicious.",
        "Always hover over links before clicking to see where they actually go.",
    ]
    if 'tip_index' not in st.session_state:
        st.session_state['tip_index'] = random.randint(0, len(tips_pool) - 1)
    st.info(tips_pool[st.session_state['tip_index']])
    if st.button("💡 New Tip", use_container_width=True):
        st.session_state['tip_index'] = random.randint(0, len(tips_pool) - 1)
        st.rerun()

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center; color:#4a5568; font-size:0.8rem'>"
        "Built with Python · NLP · Machine Learning</div>",
        unsafe_allow_html=True
    )

# =============================================
# FOUR TABS
# =============================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋  Paste Email Text",
    "🖼️  Upload Screenshot",
    "🔗  URL Scanner",
    "🤖  AI Assistant",
    "👤  My Profile"
])

# ─────────────────────────────────────────────
# TAB 1 — PASTE TEXT
# ─────────────────────────────────────────────
with tab1:
    st.markdown("### 📋 Paste an Email to Analyse")
    st.markdown(
        "Not sure where to start? Load one of the sample emails below. "
        "**Tip:** Include the Subject and From fields for the most accurate verdict."
    )

    sample_phishing = """Subject: URGENT: Your Account Has Been Suspended
From: support@paypa1-secure-login.net
Dear Customer,
We have detected unusual activity on your account.
Your account has been temporarily suspended.
Please click here immediately to verify your identity
and confirm your password to avoid permanent suspension.
This is urgent. Failure to act within 24 hours will
result in your account being permanently closed.
Click the link below to update your banking details now.
"""
    sample_legit = """Subject: Action Needed: Update Your Account Info
From: support@netflix.com
Hi there,
We're having trouble processing your latest payment.
Please update your billing information to avoid service interruption.
You can do so by visiting your account page.
Thanks, Netflix Support
"""
    sample_caution = """Subject: Unusual Sign-in Activity Detected
From: security@paypal.com
Dear Customer,
We noticed a recent sign-in to your account from a new device in Nairobi.
If this was you, no further action is required.
If you don't recognize this activity, please review it by logging
into your account through our official website.
Thank you for helping keep your account secure.
Best regards, PayPal Security Team
"""

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🎣 Load Phishing Sample",
                     use_container_width=True, key="phish_btn"):
            st.session_state['text_input'] = sample_phishing
    with col2:
        if st.button("⚠️ Load Caution Sample",
                     use_container_width=True, key="caution_btn"):
            st.session_state['text_input'] = sample_caution
    with col3:
        if st.button("📩 Load Legitimate Sample",
                     use_container_width=True, key="legit_btn"):
            st.session_state['text_input'] = sample_legit

    st.write("")
    email_text = st.text_area(
        label="Email Content",
        value=st.session_state.get('text_input', ''),
        height=220,
        placeholder="✉️  Paste the full email here — include Subject and From fields for best results...",
        label_visibility='collapsed'
    )

    if email_text.strip():
        st.caption(
            f"📝 {len(email_text.split())} words · {len(email_text)} characters")

    st.write("")
    if st.button("🔍 Analyse This Email", type="primary",
                 use_container_width=True, key="text_analyze"):
        if not email_text.strip():
            st.warning(
                "⚠️ Please paste some email content before running the analysis.")
        else:
            with st.spinner("🧠 Analysing email patterns..."):
                result = run_prediction(email_text)
            if result is None:
                st.error("❌ Could not extract meaningful content. "
                         "Try pasting a longer or more complete email.")
            else:
                st.divider()
                display_results(result, email_text)

# ─────────────────────────────────────────────
# TAB 2 — IMAGE UPLOAD
# ─────────────────────────────────────────────
with tab2:
    st.markdown("### 🖼️ Upload an Email Screenshot")
    st.markdown("""
    <div style='display:flex; gap:12px; margin-bottom:16px; flex-wrap:wrap'>
        <div class='step-card'><strong>Step 1</strong><br>📸 Take a screenshot of any email</div>
        <div class='step-card'><strong>Step 2</strong><br>⬆️ Upload it below (JPG / PNG / WEBP)</div>
        <div class='step-card'><strong>Step 3</strong><br>🔎 We extract text with OCR</div>
        <div class='step-card'><strong>Step 4</strong><br>🤖 The model scans for phishing</div>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Drop your screenshot here",
        type=["jpg", "jpeg", "png", "webp"],
        label_visibility='visible'
    )

    if uploaded_file is not None:
        pil_image = Image.open(uploaded_file)
        col1, col2 = st.columns([1, 1])
        with col1:
            st.image(pil_image, caption="📷 Uploaded Screenshot",
                     use_container_width=True)
        with col2:
            st.markdown("#### 📋 Image Details")
            details = {
                "📁 Filename": uploaded_file.name,
                "📐 Dimensions": f"{pil_image.size[0]} × {pil_image.size[1]} px",
                "🎨 Colour Mode": pil_image.mode,
                "💾 File Size": f"{uploaded_file.size / 1024:.1f} KB",
            }
            for i, (k, v) in enumerate(details.items()):
                st.markdown(
                    f"<div class='sidebar-stat' style='animation-delay:{i*0.1}s'>"
                    f"{k}: <strong>{v}</strong></div>",
                    unsafe_allow_html=True
                )
            st.write("")
            st.info("💡 **Tip:** Include the sender (From:) field in "
                    "your screenshot for the most accurate verdict.")

        st.write("")
        if st.button("🔍 Analyse Screenshot", type="primary",
                     use_container_width=True, key="image_analyze"):
            with st.spinner("👁️ Extracting text with OCR..."):
                extracted_text, error = extract_text_from_image(pil_image)

            if error:
                st.error(f"❌ **OCR Error:** {error}\n\n"
                         "Install Tesseract → https://github.com/UB-Mannheim/tesseract/wiki")
            elif not extracted_text or len(extracted_text.strip()) < 20:
                st.error("❌ Not enough text extracted. "
                         "Try a higher-resolution screenshot.")
            else:
                st.success(
                    f"✅ Extracted **{len(extracted_text.split())} words** from screenshot.")
                with st.expander("📄 View Extracted Text"):
                    st.text(extracted_text)
                with st.spinner("🧠 Running phishing detection..."):
                    result = run_prediction(extracted_text)
                if result is None:
                    st.error(
                        "Extracted text too short. Try a clearer screenshot.")
                else:
                    st.divider()
                    display_results(result, extracted_text)

# ─────────────────────────────────────────────
# TAB 3 — URL SCANNER
# ─────────────────────────────────────────────
with tab3:
    st.markdown("### 🔗 URL Safety Scanner")
    st.markdown(
        "Paste any link below and MailShield will analyse it using **13 security checks** "
        "plus a live lookup against the **URLhaus malware database**."
    )

    st.markdown("#### 🧪 Quick Examples — click to load:")
    ex_col1, ex_col2, ex_col3 = st.columns(3)
    with ex_col1:
        if st.button("✅ Safe Example", use_container_width=True, key="safe_ex"):
            st.session_state['url_input'] = "https://www.google.com"
    with ex_col2:
        if st.button("⚠️ Suspicious Example", use_container_width=True, key="warn_ex"):
            st.session_state['url_input'] = "http://paypal-secure-login.verify-account.tk/update"
    with ex_col3:
        if st.button("🗑️ Clear", use_container_width=True, key="clear_url"):
            st.session_state['url_input'] = ""
            if 'url_scan_result' in st.session_state:
                del st.session_state['url_scan_result']

    st.write("")
    st.markdown("<div class='url-input-card'>", unsafe_allow_html=True)
    url_input = st.text_input(
        label="URL to scan",
        value=st.session_state.get('url_input', ''),
        placeholder="🔗  https://example.com/some/path?query=value",
        label_visibility='collapsed'
    )

    if url_input.strip():
        try:
            preview_url = url_input if url_input.startswith(
                ('http://', 'https://')) else 'http://' + url_input
            parsed_prev = urllib.parse.urlparse(preview_url)
            st.caption(
                f"🌐 Domain: `{parsed_prev.netloc}` · Path: `{parsed_prev.path or '/'}` · Params: `{parsed_prev.query or 'none'}`")
        except Exception:
            pass

    scan_clicked = st.button("🔍 Scan This URL", type="primary",
                             use_container_width=True, key="url_scan_btn")
    st.markdown("</div>", unsafe_allow_html=True)

    if scan_clicked:
        if not url_input.strip():
            st.warning("⚠️ Please enter a URL to scan.")
        else:
            st.session_state['url_input'] = url_input
            with st.spinner("🛡️ Running security checks..."):
                scan_res = scan_url(url_input)
            st.session_state['url_scan_result'] = scan_res

    if 'url_scan_result' in st.session_state:
        scan_res = st.session_state['url_scan_result']
        risk = scan_res['risk_level']
        score = scan_res['risk_score']

        st.write("")
        st.divider()

        if risk == 'high':
            st.markdown(f"""
            <div class='result-danger'>
                <div style='font-size:3rem; animation: floatUp 2s ease-in-out infinite'>🚨</div>
                <h2 style='color:#fc8181; margin:8px 0; letter-spacing:2px'>HIGH RISK URL</h2>
                <p style='color:#feb2b2'>Multiple danger signals detected.<br>
                <strong>Do NOT open this link.</strong></p>
                <div style='margin-top:10px; font-size:1.3rem; color:#fc8181; font-weight:700'>
                    Risk Score: {score}/100</div>
            </div>
            """, unsafe_allow_html=True)
        elif risk == 'medium':
            st.markdown(f"""
            <div class='result-warning'>
                <div style='font-size:3rem; animation: floatUp 2s ease-in-out infinite'>⚠️</div>
                <h2 style='color:#f6ad55; margin:8px 0; letter-spacing:2px'>SUSPICIOUS URL</h2>
                <p style='color:#fbd38d'>Some concerning characteristics found.<br>
                <strong>Proceed with caution — verify before clicking.</strong></p>
                <div style='margin-top:10px; font-size:1.3rem; color:#f6ad55; font-weight:700'>
                    Risk Score: {score}/100</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class='result-safe'>
                <div style='font-size:3rem; animation: floatUp 2s ease-in-out infinite'>✅</div>
                <h2 style='color:#68d391; margin:8px 0; letter-spacing:2px'>URL APPEARS SAFE</h2>
                <p style='color:#9ae6b4'>No major red flags detected.<br>
                <strong>Always stay vigilant — no scanner is 100% foolproof.</strong></p>
                <div style='margin-top:10px; font-size:1.3rem; color:#68d391; font-weight:700'>
                    Risk Score: {score}/100</div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        st.markdown("#### 📊 Risk Score Meter")
        bar_color = "#fc8181" if score >= 60 else (
            "#f6ad55" if score >= 25 else "#68d391")
        st.markdown(f"""
        <div style='margin:6px 0 4px 0; font-size:0.85rem; color:#a0aec0'>
            Overall risk score: <strong style='color:{bar_color}'>{score} / 100</strong>
        </div>
        <div style='background:rgba(255,255,255,0.1); border-radius:8px; height:18px;
                    overflow:hidden; position:relative'>
            <div style='
                width:{score}%;
                background:linear-gradient(90deg, {bar_color}88, {bar_color});
                height:100%;
                border-radius:8px;
                --bar-target:{score}%;
                position:relative;
                overflow:hidden;
                animation: barFill 1.4s cubic-bezier(0.25,0.46,0.45,0.94) forwards;
            '>
                <div style='
                    position:absolute; inset:0;
                    background:linear-gradient(90deg,
                        transparent 0%, rgba(255,255,255,0.3) 50%, transparent 100%);
                    background-size:200% 100%;
                    animation: shimmer 1.8s linear infinite;
                '></div>
            </div>
        </div>
        <div style='display:flex; justify-content:space-between; font-size:0.78rem;
                    color:#718096; margin-top:4px'>
            <span>🟢 Safe (0)</span><span>🟡 Suspicious (25)</span><span>🔴 Dangerous (60+)</span>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        checks = scan_res['checks']
        safe_count = sum(1 for c in checks if c['status'] == 'safe')
        warn_count = sum(1 for c in checks if c['status'] == 'warning')
        danger_count = sum(1 for c in checks if c['status'] == 'danger')
        info_count = sum(1 for c in checks if c['status'] == 'info')

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("✅ Passed",   safe_count)
        m2.metric("⚠️ Warnings", warn_count)
        m3.metric("🚨 Dangers",  danger_count)
        m4.metric("ℹ️ Info",     info_count)

        st.write("")
        st.markdown("#### 🔬 Detailed Security Checks")
        STATUS_ICON = {'safe': '✅', 'warning': '⚠️',
                       'danger': '🚨', 'info': 'ℹ️'}
        for i, chk in enumerate(checks):
            icon = STATUS_ICON.get(chk['status'], 'ℹ️')
            delay = i * 0.05
            st.markdown(f"""
            <div class='check-row {chk["status"]}' style='animation-delay:{delay}s'>
                <span class='check-icon'>{icon}</span>
                <span class='check-name'>{chk['name']}</span>
                <span class='check-detail'>{chk['detail']}</span>
            </div>
            """, unsafe_allow_html=True)

        if scan_res.get('urlhaus') and scan_res['urlhaus'].get('listed'):
            uh = scan_res['urlhaus']
            st.error(
                f"🚨 **URLhaus Malware Alert**\n\n"
                f"This URL is listed in the **URLhaus** database.\n\n"
                f"- **Threat type:** {uh.get('threat', 'unknown')}\n"
                f"- **Status:** {uh.get('url_status', 'unknown')}\n\n"
                f"**Do NOT visit this URL.**"
            )

        with st.expander("🔍 URL Breakdown"):
            try:
                full_url = scan_res['url'] if scan_res['url'].startswith(
                    ('http://', 'https://')) else 'http://' + scan_res['url']
                p = urllib.parse.urlparse(full_url)
                detail_data = {
                    "🔗 Full URL": scan_res['url'],
                    "🌐 Domain": scan_res['domain'],
                    "📂 Path": p.path or '/',
                    "❓ Query Params": p.query or '(none)',
                    "🔒 Scheme": p.scheme.upper(),
                    "🎯 Risk Level": risk.upper(),
                    "📊 Risk Score": f"{score} / 100",
                }
                for k, v in detail_data.items():
                    st.markdown(
                        f"<div class='sidebar-stat'>{k}: <strong>{v}</strong></div>",
                        unsafe_allow_html=True
                    )
            except Exception:
                st.code(scan_res['url'])

        st.write("")
        st.markdown("#### 🛡️ Recommendations")
        if risk == 'high':
            url_tips = [
                "🚫 **Do not click or open** this URL on any device.",
                "📤 **Report** this link to your IT department or email provider.",
                "🔐 If you already visited — **change your passwords immediately**.",
                "🛑 **Block the sender** and delete the message.",
            ]
        elif risk == 'medium':
            url_tips = [
                "⚠️ **Verify the source** — contact the sender through a trusted channel.",
                "🌐 Open the site's **official homepage** directly in your browser.",
                "🔐 **Never enter personal data** on a site reached via a suspicious link.",
            ]
        else:
            url_tips = [
                "✅ This URL passed our checks — it appears safe to visit.",
                "👀 Still **check the full domain** before entering any personal info.",
                "🔒 Make sure the site shows a **padlock icon** (HTTPS) in your browser.",
            ]
        for i, tip in enumerate(url_tips):
            st.markdown(
                f"<div class='tip-box' style='animation-delay:{i*0.1}s'>{tip}</div>",
                unsafe_allow_html=True
            )

# ─────────────────────────────────────────────
# TAB 4 — AI CHATBOT
# ─────────────────────────────────────────────
with tab4:
    st.markdown("### 🤖 MailShield AI Assistant")
    st.markdown(
        "Ask me anything about **phishing emails**, **URL safety**, "
        "**cybersecurity**, or **how this system works**. "
        "*(Powered by Llama 3 via Groq — free)*"
    )

    st.markdown("#### 💡 Quick Questions — tap one to ask:")
    suggestions = [
        "What is a phishing email?",
        "How can I spot a phishing email?",
        "What should I do if I clicked a phishing link?",
        "How does this detection system work?",
        "What does the Caution verdict mean?",
        "How do I protect my email account?",
        "What is social engineering?",
        "How can I tell if a URL is safe?",
    ]

    cols = st.columns(2)
    for i, suggestion in enumerate(suggestions):
        with cols[i % 2]:
            if st.button(suggestion, use_container_width=True, key=f"suggestion_{i}"):
                st.session_state['pending_question'] = suggestion

    st.divider()

    if 'chat_history' not in st.session_state:
        st.session_state['chat_history'] = []

    if not st.session_state['chat_history']:
        st.markdown("""
        <div style='text-align:center; color:#4a5568; padding:40px 20px;
                    border:1px dashed #2d3748; border-radius:16px;
                    background:rgba(255,255,255,0.02);
                    animation: fadeSlideUp 0.8s ease forwards'>
            <div style='font-size:2.5rem; animation: floatUp 3s ease-in-out infinite'>🛡️</div>
            <h3 style='color:#a0aec0; margin:12px 0 8px'>Hello! I am MailShield AI.</h3>
            <p style='color:#718096; max-width:400px; margin:0 auto'>
                I can help you stay safe online. Click a suggested question above
                or type your own below to get started.
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        for message in st.session_state['chat_history']:
            if message['role'] == 'user':
                with st.chat_message("user"):
                    st.markdown(message['content'])
            else:
                with st.chat_message("assistant", avatar="🛡️"):
                    st.markdown(message['content'])

    if 'pending_question' in st.session_state:
        pending = st.session_state.pop('pending_question')
        st.session_state['chat_history'].append(
            {'role': 'user', 'content': pending})
        with st.chat_message("user"):
            st.markdown(pending)
        with st.chat_message("assistant", avatar="🛡️"):
            with st.spinner("🤔 Thinking..."):
                reply, error = get_groq_response(
                    pending, st.session_state['chat_history'][:-1]
                )
            if error:
                st.error(error)
                st.session_state['chat_history'].pop()
            else:
                st.markdown(reply)
                st.session_state['chat_history'].append(
                    {'role': 'assistant', 'content': reply}
                )
        st.rerun()

    user_input = st.chat_input(
        "💬 Ask about phishing, URLs, cybersecurity, or how this system works..."
    )

    if user_input and user_input.strip():
        st.session_state['chat_history'].append(
            {'role': 'user', 'content': user_input})
        with st.chat_message("user"):
            st.markdown(user_input)
        with st.chat_message("assistant", avatar="🛡️"):
            with st.spinner("🤔 Thinking..."):
                reply, error = get_groq_response(
                    user_input, st.session_state['chat_history'][:-1]
                )
            if error:
                st.error(error)
                st.session_state['chat_history'].pop()
            else:
                st.markdown(reply)
                st.session_state['chat_history'].append(
                    {'role': 'assistant', 'content': reply}
                )

    if st.session_state.get('chat_history'):
        st.divider()
        col_a, col_b = st.columns([3, 1])
        with col_b:
            if st.button("🗑️ Clear Chat", use_container_width=True, key="clear_chat"):
                st.session_state['chat_history'] = []
                st.rerun()

# ─────────────────────────────────────────────
# TAB 5 — PROFILE
# ─────────────────────────────────────────────
with tab5:
    render_profile_tab()

# =============================================
# FOOTER
# =============================================
st.divider()
st.markdown("""
<div class='footer-bar'>
    🛡️ <strong>MailShield</strong> &nbsp;·&nbsp;
    Built with Python, NLP &amp; Machine Learning &nbsp;·&nbsp;
    Email · Screenshot · URL Scanner · AI Chat 🔐
</div>
""", unsafe_allow_html=True)