import streamlit as st
import pandas as pd
import datetime
from datetime import date, timedelta
import hashlib
import sqlite3
import os
from contextlib import contextmanager
import uuid
import json
import traceback
import base64

# Page configuration
st.set_page_config(
    page_title="Nayudu RamaRao Constructions",
    page_icon="🏗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state for theme and page
if 'theme' not in st.session_state:
    st.session_state.theme = 'light'
if 'current_page' not in st.session_state:
    st.session_state.current_page = "🏠 Home"
if 'page_index' not in st.session_state:
    st.session_state.page_index = 0

# Define pages list
PAGES = ["🏠 Home", "👷‍♂️ Worker Registration", "🏡 Customer Request", "🔐 Admin Portal"]

# Theme toggle function
def toggle_theme():
    if st.session_state.theme == 'light':
        st.session_state.theme = 'dark'
    else:
        st.session_state.theme = 'light'

# Page change callback
def on_page_change():
    st.session_state.current_page = st.session_state.page_selector
    st.session_state.page_index = PAGES.index(st.session_state.page_selector)

# Enhanced CSS with Dark Mode and Responsive Design
def load_css():
    is_dark = st.session_state.theme == 'dark'
    
    # Theme colors
    if is_dark:
        bg_primary = "#1a1a2e"
        bg_secondary = "#16213e"
        bg_card = "#0f3460"
        text_primary = "#ffffff"
        text_secondary = "#b8b8b8"
        accent_1 = "#667eea"
        accent_2 = "#764ba2"
        shadow = "rgba(0, 0, 0, 0.5)"
        border_color = "#2a2a4e"
    else:
        bg_primary = "#f5f7fa"
        bg_secondary = "#ffffff"
        bg_card = "#ffffff"
        text_primary = "#333333"
        text_secondary = "#666666"
        accent_1 = "#667eea"
        accent_2 = "#764ba2"
        shadow = "rgba(0, 0, 0, 0.1)"
        border_color = "#e0e0e0"
    
    st.markdown(f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
        
        * {{
            font-family: 'Poppins', sans-serif;
            transition: background-color 0.3s ease, color 0.3s ease;
        }}
        
        /* Circular Theme Toggle Button */
        .theme-toggle-container {{
            position: fixed;
            top: 70px;
            right: 20px;
            z-index: 999999;
        }}
        
        .theme-toggle-btn {{
            width: 45px;
            height: 45px;
            border-radius: 50%;
            background: linear-gradient(135deg, {accent_1} 0%, {accent_2} 100%);
            color: white;
            border: none;
            cursor: pointer;
            box-shadow: 0 4px 15px {shadow};
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.3rem;
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }}
        
        .theme-toggle-btn:hover {{
            transform: scale(1.1) rotate(180deg);
            box-shadow: 0 6px 20px {shadow};
        }}
        
        .theme-toggle-btn:active {{
            transform: scale(0.95);
        }}
        
        /* Tooltip for theme button */
        .theme-tooltip {{
            position: absolute;
            top: 55px;
            right: 0;
            background: {bg_card};
            color: {text_primary};
            padding: 5px 10px;
            border-radius: 5px;
            font-size: 0.8rem;
            white-space: nowrap;
            opacity: 0;
            pointer-events: none;
            transition: opacity 0.3s ease;
            box-shadow: 0 2px 10px {shadow};
        }}
        
        .theme-toggle-container:hover .theme-tooltip {{
            opacity: 1;
        }}
        
        /* Main App Styling */
        .main {{
            background: {bg_primary};
            color: {text_primary};
            padding: 1rem;
        }}
        
        .stApp {{
            background: {bg_primary};
        }}
        
        /* Responsive Hero Container */
        .hero-container {{
            background: linear-gradient(135deg, {accent_1} 0%, {accent_2} 100%);
            padding: 3rem 1.5rem;
            border-radius: 25px;
            text-align: center;
            color: white;
            margin-bottom: 2rem;
            box-shadow: 0 20px 60px {shadow};
            position: relative;
            overflow: hidden;
        }}
        
        .hero-title {{
            font-size: clamp(2rem, 5vw, 4rem);
            font-weight: 700;
            margin-bottom: 1rem;
            text-shadow: 3px 3px 6px rgba(0,0,0,0.2);
            animation: fadeInDown 1s ease;
        }}
        
        .hero-subtitle {{
            font-size: clamp(1rem, 3vw, 2rem);
            margin-bottom: 1rem;
        }}
        
        /* Responsive Service Cards */
        .service-card {{
            background: {bg_card};
            color: {text_primary};
            padding: 1.5rem;
            border-radius: 20px;
            box-shadow: 0 10px 40px {shadow};
            transition: all 0.3s ease;
            border-top: 5px solid {accent_1};
            height: 100%;
            border: 1px solid {border_color};
        }}
        
        .service-card:hover {{
            transform: translateY(-10px);
            box-shadow: 0 20px 60px {shadow};
        }}
        
        /* Responsive Project Cards */
        .project-card {{
            background: {bg_card};
            color: {text_primary};
            border-radius: 20px;
            overflow: hidden;
            box-shadow: 0 10px 40px {shadow};
            transition: all 0.3s ease;
            margin-bottom: 1.5rem;
            border: 1px solid {border_color};
        }}
        
        .project-card:hover {{
            transform: scale(1.02);
            box-shadow: 0 20px 60px {shadow};
        }}
        
        .project-image {{
            width: 100%;
            height: 250px;
            object-fit: cover;
        }}
        
        /* Responsive Stat Cards */
        .stat-card {{
            background: linear-gradient(135deg, {accent_1} 0%, {accent_2} 100%);
            color: white;
            padding: 1.5rem;
            border-radius: 20px;
            text-align: center;
            box-shadow: 0 10px 30px {shadow};
            transition: all 0.3s ease;
            margin-bottom: 1rem;
        }}
        
        .stat-number {{
            font-size: clamp(2rem, 4vw, 3rem);
            font-weight: 700;
            margin: 0;
        }}
        
        /* Responsive Testimonial Cards */
        .testimonial-card {{
            background: {bg_card};
            color: {text_primary};
            padding: 1.5rem;
            border-radius: 20px;
            box-shadow: 0 10px 30px {shadow};
            margin: 1rem 0;
            position: relative;
            border: 1px solid {border_color};
        }}
        
        /* Responsive Timeline Items */
        .timeline-item {{
            padding: 1.5rem;
            background: {bg_card};
            color: {text_primary};
            border-radius: 15px;
            box-shadow: 0 5px 20px {shadow};
            margin: 1rem 0;
            border-left: 5px solid {accent_1};
            border: 1px solid {border_color};
        }}
        
        /* Section Titles */
        .section-title {{
            font-size: clamp(2rem, 4vw, 3rem);
            font-weight: 700;
            text-align: center;
            margin: 2rem 0;
            background: linear-gradient(135deg, {accent_1} 0%, {accent_2} 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        
        /* Responsive CTA Section */
        .cta-section {{
            background: linear-gradient(135deg, {accent_1} 0%, {accent_2} 100%);
            color: white;
            padding: 2rem;
            border-radius: 25px;
            text-align: center;
            margin: 2rem 0;
            box-shadow: 0 20px 60px {shadow};
        }}
        
        /* Login Form */
        .login-form {{
            background: {bg_card};
            color: {text_primary};
            padding: 2rem;
            border-radius: 20px;
            box-shadow: 0 20px 60px {shadow};
            border: 1px solid {border_color};
        }}
        
        /* Mobile Responsive Grid */
        @media (max-width: 768px) {{
            .hero-container {{
                padding: 2rem 1rem;
            }}
            
            .service-card, .project-card, .stat-card {{
                margin-bottom: 1rem;
            }}
            
            .section-title {{
                font-size: 1.8rem;
            }}
            
            .theme-toggle-container {{
                top: 60px;
                right: 10px;
            }}
            
            .theme-toggle-btn {{
                width: 40px;
                height: 40px;
                font-size: 1.1rem;
            }}
            
            /* Stack columns on mobile */
            .row-widget.stColumns {{
                flex-direction: column !important;
            }}
            
            .row-widget.stColumns > div {{
                width: 100% !important;
                flex: none !important;
            }}
        }}
        
        /* Tablet Responsive */
        @media (min-width: 769px) and (max-width: 1024px) {{
            .hero-title {{
                font-size: 3rem;
            }}
            
            .section-title {{
                font-size: 2.5rem;
            }}
        }}
        
        /* Dark mode specific styles */
        .stTextInput > div > div > input {{
            background-color: {bg_secondary} !important;
            color: {text_primary} !important;
            border: 1px solid {border_color} !important;
        }}
        
        .stTextArea > div > div > textarea {{
            background-color: {bg_secondary} !important;
            color: {text_primary} !important;
            border: 1px solid {border_color} !important;
        }}
        
        .stSelectbox > div > div > div {{
            background-color: {bg_secondary} !important;
            color: {text_primary} !important;
        }}
        
        /* Sidebar styling */
        .css-1d391kg {{
            background-color: {bg_secondary} !important;
        }}
        
        .sidebar .sidebar-content {{
            background-color: {bg_secondary} !important;
        }}
        
        /* Buttons */
        .stButton > button {{
            background: linear-gradient(135deg, {accent_1} 0%, {accent_2} 100%);
            color: white;
            border: none;
            padding: 0.5rem 1rem;
            border-radius: 10px;
            font-weight: 500;
            transition: all 0.3s ease;
        }}
        
        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 5px 15px {shadow};
        }}
        
        /* Form elements dark mode */
        div[data-baseweb="select"] > div {{
            background-color: {bg_secondary} !important;
            border-color: {border_color} !important;
        }}
        
        /* Expander */
        .streamlit-expanderHeader {{
            background-color: {bg_card} !important;
            color: {text_primary} !important;
            border: 1px solid {border_color} !important;
        }}
        
        .streamlit-expanderContent {{
            background-color: {bg_secondary} !important;
            color: {text_primary} !important;
            border: 1px solid {border_color} !important;
        }}
        
        /* Metrics */
        div[data-testid="metric-container"] {{
            background-color: {bg_card} !important;
            border: 1px solid {border_color} !important;
            padding: 1rem !important;
            border-radius: 10px !important;
            box-shadow: 0 2px 10px {shadow} !important;
        }}
        
        div[data-testid="metric-container"] > div {{
            color: {text_primary} !important;
        }}
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            background-color: {bg_secondary} !important;
        }}
        
        .stTabs [data-baseweb="tab"] {{
            color: {text_secondary} !important;
        }}
        
        .stTabs [aria-selected="true"] {{
            color: {accent_1} !important;
        }}
        
        /* Info, Success, Error boxes */
        .stAlert {{
            background-color: {bg_card} !important;
            color: {text_primary} !important;
            border: 1px solid {border_color} !important;
        }}
        
        /* Animations */
        @keyframes fadeInDown {{
            from {{
                opacity: 0;
                transform: translateY(-30px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}
        
        @keyframes shine {{
            0% {{ left: -100%; }}
            100% {{ left: 100%; }}
        }}
        
        @keyframes floating {{
            0% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-20px); }}
            100% {{ transform: translateY(0px); }}
        }}
        
        @keyframes pulse {{
            0% {{ box-shadow: 0 0 0 0 rgba(102, 126, 234, 0.7); }}
            70% {{ box-shadow: 0 0 0 30px rgba(102, 126, 234, 0); }}
            100% {{ box-shadow: 0 0 0 0 rgba(102, 126, 234, 0); }}
        }}
        
        /* Gradient Text */
        .gradient-text {{
            background: linear-gradient(135deg, {accent_1} 0%, {accent_2} 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 700;
        }}
        
        /* Badge */
        .badge {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-size: 0.9rem;
            display: inline-block;
            margin: 0.5rem;
        }}
        
        /* Feature Icon */
        .feature-icon {{
            font-size: clamp(2rem, 4vw, 3rem);
            margin-bottom: 1rem;
        }}
        
        /* Floating Animation */
        .floating {{
            animation: floating 3s ease-in-out infinite;
        }}
        
        /* Pulse Animation */
        .pulse {{
            animation: pulse 2s infinite;
        }}
        
        /* Mobile-specific adjustments */
        @media (max-width: 480px) {{
            .hero-title {{
                font-size: 1.8rem;
            }}
            
            .stat-number {{
                font-size: 1.5rem;
            }}
            
            .service-card, .project-card {{
                padding: 1rem;
            }}
            
            .badge {{
                font-size: 0.8rem;
                padding: 0.3rem 0.8rem;
                margin: 0.3rem;
            }}
        }}
    </style>
    """, unsafe_allow_html=True)

# Display circular theme toggle button
def display_theme_toggle():
    theme_icon = "🌙" if st.session_state.theme == 'light' else "☀️"
    tooltip_text = "Switch to Dark Mode" if st.session_state.theme == 'light' else "Switch to Light Mode"
    
    st.markdown(f"""
    <div class="theme-toggle-container">
        <button class="theme-toggle-btn" onclick="document.getElementById('theme-toggle-trigger').click()">
            {theme_icon}
        </button>
        <div class="theme-tooltip">{tooltip_text}</div>
    </div>
    """, unsafe_allow_html=True)

# Database configuration
DATABASE_NAME = "construction_company.db"

# Database connection context manager
@contextmanager
def get_db_connection():
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_NAME, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
    except Exception as e:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

# Check and add missing columns
def update_database_schema():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("PRAGMA table_info(admin_users)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'last_login' not in columns:
                cursor.execute("ALTER TABLE admin_users ADD COLUMN last_login TIMESTAMP")
                conn.commit()
            
            if 'is_active' not in columns:
                cursor.execute("ALTER TABLE admin_users ADD COLUMN is_active INTEGER DEFAULT 1")
                conn.commit()
                
    except Exception as e:
        print(f"Error updating database schema: {str(e)}")

# Reset admin users function
def reset_admin_users():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM admin_users")
            
            pavan_hash = hashlib.sha256('pavan@123'.encode()).hexdigest()
            constructor_hash = hashlib.sha256('construct@123'.encode()).hexdigest()
            
            cursor.execute(
                "INSERT INTO admin_users (username, password_hash, role, is_active) VALUES (?, ?, ?, ?)",
                ('pavan', pavan_hash, 'super_admin', 1)
            )
            
            cursor.execute(
                "INSERT INTO admin_users (username, password_hash, role, is_active) VALUES (?, ?, ?, ?)",
                ('constructor', constructor_hash, 'admin', 1)
            )
            
            conn.commit()
            return True
    except Exception as e:
        print(f"Error resetting admin users: {str(e)}")
        return False

# Database initialization
def init_database(force_reset_admin=False):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Create all tables
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS workers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                worker_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                village TEXT NOT NULL,
                worker_type TEXT NOT NULL,
                specialization TEXT NOT NULL,
                experience TEXT NOT NULL,
                availability TEXT NOT NULL,
                expected_rate INTEGER NOT NULL,
                additional_skills TEXT,
                registration_date TEXT NOT NULL,
                status TEXT DEFAULT 'New Registration',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')
            
            cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_workers_status 
            ON workers(status, availability)
            ''')
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS project_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT UNIQUE NOT NULL,
                customer_name TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                customer_email TEXT,
                customer_address TEXT NOT NULL,
                preferred_contact TEXT NOT NULL,
                project_type TEXT NOT NULL,
                project_location TEXT NOT NULL,
                plot_size TEXT,
                construction_area TEXT NOT NULL,
                floors TEXT NOT NULL,
                construction_type TEXT,
                budget_range TEXT NOT NULL,
                timeline TEXT NOT NULL,
                start_date TEXT NOT NULL,
                loan_required TEXT NOT NULL,
                special_requirements TEXT,
                additional_details TEXT,
                request_date TEXT NOT NULL,
                status TEXT DEFAULT 'New Request',
                estimated_cost REAL,
                assigned_workers TEXT,
                project_notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')
            
            cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_projects_status 
            ON project_requests(status, request_date)
            ''')
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                is_active INTEGER DEFAULT 1,
                last_login TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                activity_type TEXT NOT NULL,
                activity_description TEXT NOT NULL,
                user_id TEXT,
                entity_id TEXT,
                entity_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')
            
            conn.commit()
            
            update_database_schema()
            
            cursor.execute("SELECT COUNT(*) FROM admin_users WHERE username = 'pavan'")
            pavan_exists = cursor.fetchone()[0] > 0
            
            if force_reset_admin or not pavan_exists:
                reset_admin_users()
            
            return True, None
            
    except Exception as e:
        st.error(f"Database initialization error: {str(e)}")
        return False, str(e)

# Activity logging
def log_activity(activity_type, description, user_id=None, entity_id=None, entity_type=None):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            INSERT INTO activity_logs (activity_type, activity_description, user_id, entity_id, entity_type)
            VALUES (?, ?, ?, ?, ?)
            ''', (activity_type, description, user_id, entity_id, entity_type))
            conn.commit()
    except Exception as e:
        print(f"Error logging activity: {str(e)}")

# Worker database functions
class WorkerDB:
    @staticmethod
    def add_worker(worker_data):
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                worker_id = f"NRC-WRK-{str(uuid.uuid4())[:8].upper()}"
                
                cursor.execute('''
                INSERT INTO workers (worker_id, name, phone, village, worker_type, specialization,
                                   experience, availability, expected_rate, additional_skills, registration_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    worker_id, 
                    worker_data['name'], 
                    worker_data['phone'], 
                    worker_data['village'],
                    worker_data['worker_type'], 
                    worker_data['specialization'], 
                    worker_data['experience'],
                    worker_data['availability'], 
                    worker_data['expected_rate'], 
                    worker_data.get('additional_skills', ''),
                    worker_data['registration_date']
                ))
                
                conn.commit()
                log_activity('WORKER_REGISTRATION', f"New worker {worker_data['name']} registered", 
                           entity_id=worker_id, entity_type='worker')
                return worker_id
        except Exception as e:
            raise Exception(f"Failed to add worker: {str(e)}")
    
    @staticmethod
    def get_all_workers():
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM workers ORDER BY created_at DESC")
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            return []
    
    @staticmethod
    def update_worker_status(worker_id, status):
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE workers SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE worker_id = ?",
                    (status, worker_id)
                )
                conn.commit()
                return True
        except Exception as e:
            return False
    
    @staticmethod
    def delete_worker(worker_id):
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM workers WHERE worker_id = ?", (worker_id,))
                conn.commit()
                log_activity('WORKER_DELETION', f"Worker {worker_id} deleted", 
                           entity_id=worker_id, entity_type='worker')
                return True
        except Exception as e:
            return False
    
    @staticmethod
    def search_workers(search_criteria):
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                query = "SELECT * FROM workers WHERE 1=1"
                params = []
                
                if search_criteria.get('worker_type') and search_criteria['worker_type'] != 'All':
                    query += " AND worker_type = ?"
                    params.append(search_criteria['worker_type'])
                
                if search_criteria.get('availability') and search_criteria['availability'] != 'All':
                    query += " AND availability = ?"
                    params.append(search_criteria['availability'])
                
                if search_criteria.get('status') and search_criteria['status'] != 'All':
                    query += " AND status = ?"
                    params.append(search_criteria['status'])
                
                query += " ORDER BY created_at DESC"
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            return []

# Project database functions
class ProjectDB:
    @staticmethod
    def add_project_request(project_data):
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                request_id = f"NRC-PRJ-{str(uuid.uuid4())[:8].upper()}"
                
                special_req_str = json.dumps(project_data.get('special_requirements', []))
                
                cursor.execute('''
                INSERT INTO project_requests (
                    request_id, customer_name, customer_phone, customer_email,
                    customer_address, preferred_contact, project_type, project_location,
                    plot_size, construction_area, floors, construction_type, budget_range,
                    timeline, start_date, loan_required, special_requirements,
                    additional_details, request_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    request_id, 
                    project_data['customer_name'], 
                    project_data['customer_phone'],
                    project_data.get('customer_email', ''), 
                    project_data['customer_address'],
                    project_data['preferred_contact'], 
                    project_data['project_type'],
                    project_data['project_location'], 
                    project_data.get('plot_size', ''),
                    project_data['construction_area'], 
                    project_data['floors'],
                    project_data.get('construction_type', ''), 
                    project_data['budget_range'],
                    project_data['timeline'], 
                    project_data['start_date'], 
                    project_data['loan_required'],
                    special_req_str, 
                    project_data.get('additional_details', ''),
                    project_data['request_date']
                ))
                
                conn.commit()
                log_activity('PROJECT_REQUEST', f"New project request from {project_data['customer_name']}", 
                           entity_id=request_id, entity_type='project')
                return request_id
        except Exception as e:
            raise Exception(f"Failed to add project request: {str(e)}")
    
    @staticmethod
    def get_all_requests():
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM project_requests ORDER BY created_at DESC")
                projects = [dict(row) for row in cursor.fetchall()]
                
                for project in projects:
                    try:
                        if project.get('special_requirements'):
                            project['special_requirements'] = json.loads(project['special_requirements'])
                    except:
                        project['special_requirements'] = []
                
                return projects
        except Exception as e:
            return []
    
    @staticmethod
    def update_request_status(request_id, status, notes=None):
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                if notes:
                    cursor.execute('''
                    UPDATE project_requests 
                    SET status = ?, project_notes = ?, updated_at = CURRENT_TIMESTAMP 
                    WHERE request_id = ?
                    ''', (status, notes, request_id))
                else:
                    cursor.execute('''
                    UPDATE project_requests 
                    SET status = ?, updated_at = CURRENT_TIMESTAMP 
                    WHERE request_id = ?
                    ''', (status, request_id))
                conn.commit()
                return True
        except Exception as e:
            return False
    
    @staticmethod
    def delete_project(request_id):
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM project_requests WHERE request_id = ?", (request_id,))
                conn.commit()
                log_activity('PROJECT_DELETION', f"Project {request_id} deleted", 
                           entity_id=request_id, entity_type='project')
                return True
        except Exception as e:
            return False

# Admin authentication
class AdminAuth:
    @staticmethod
    def authenticate(username, password):
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                
                password_hash = hashlib.sha256(password.encode()).hexdigest()
                
                cursor.execute(
                    "SELECT * FROM admin_users WHERE username = ? AND password_hash = ? AND is_active = 1",
                    (username, password_hash)
                )
                user = cursor.fetchone()
                
                if user:
                    try:
                        cursor.execute(
                            "UPDATE admin_users SET last_login = CURRENT_TIMESTAMP WHERE username = ?",
                            (username,)
                        )
                        conn.commit()
                    except:
                        pass
                    
                    log_activity('ADMIN_LOGIN', f"Admin {username} logged in", user_id=username)
                    return dict(user)
                
                return None
                
        except Exception as e:
            st.error(f"Authentication error: {str(e)}")
            return None
    
    @staticmethod
    def add_admin_user(username, password, role):
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                password_hash = hashlib.sha256(password.encode()).hexdigest()
                cursor.execute(
                    "INSERT INTO admin_users (username, password_hash, role, is_active) VALUES (?, ?, ?, ?)",
                    (username, password_hash, role, 1)
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            raise Exception("Username already exists")
        except Exception as e:
            raise Exception(f"Failed to add admin user: {str(e)}")

# Initialize session state
def init_session_state():
    if 'admin_logged_in' not in st.session_state:
        st.session_state.admin_logged_in = False
    if 'admin_user' not in st.session_state:
        st.session_state.admin_user = None
    if 'theme' not in st.session_state:
        st.session_state.theme = 'light'
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "🏠 Home"
    if 'page_index' not in st.session_state:
        st.session_state.page_index = 0

# Enhanced Home Page with Responsive Design
def home_page():
    load_css()
    display_theme_toggle()
    
    # Hero Section with Animation
    st.markdown(f"""
    <div class="hero-container">
        <h1 class="hero-title">🏗 Nayudu RamaRao Constructions</h1>
        <h2 class="hero-subtitle">Building Dreams Since 2001</h2>
        <p style="font-size: clamp(1rem, 2vw, 1.3rem); opacity: 0.95;">"Excellence in Construction, Trust in Every Brick"</p>
        <div style="margin-top: 2rem;">
            <span class="badge">ISO 9001:2015 Certified</span>
            <span class="badge">500+ Projects</span>
            <span class="badge">28+ Years Experience</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Statistics Section - Responsive
    st.markdown('<h1 class="section-title">📊 Our Impact & Achievements</h1>', unsafe_allow_html=True)
    
    # Use columns for desktop, but they'll stack on mobile automatically
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="stat-card floating">
            <div class="feature-icon">🏗️</div>
            <h2 class="stat-number">500+</h2>
            <p style="margin: 0;">Projects Completed</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="stat-card floating" style="animation-delay: 0.2s;">
            <div class="feature-icon">👷</div>
            <h2 class="stat-number">200+</h2>
            <p style="margin: 0;">Skilled Workers</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="stat-card floating" style="animation-delay: 0.4s;">
            <div class="feature-icon">⭐</div>
            <h2 class="stat-number">100%</h2>
            <p style="margin: 0;">Client Satisfaction</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="stat-card floating" style="animation-delay: 0.6s;">
            <div class="feature-icon">🏆</div>
            <h2 class="stat-number">28+</h2>
            <p style="margin: 0;">Years Experience</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Our Projects Gallery - Responsive
    st.markdown('<h1 class="section-title">🏗️ Our Recent Projects</h1>', unsafe_allow_html=True)
    
    projects_data = [
        {
            "name": "Luxury Villa Complex",
            "location": "Hyderabad",
            "type": "Residential",
            "area": "15,000 sq.ft",
            "image": "https://images.unsplash.com/photo-1613490493576-7fde63acd811?w=400"
        },
        {
            "name": "Commercial Tower",
            "location": "Vijayawada",
            "type": "Commercial",
            "area": "50,000 sq.ft",
            "image": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=400"
        },
        {
            "name": "Modern Apartments",
            "location": "Guntur",
            "type": "Residential",
            "area": "25,000 sq.ft",
            "image": "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=400"
        },
        {
            "name": "Industrial Complex",
            "location": "Visakhapatnam",
            "type": "Industrial",
            "area": "75,000 sq.ft",
            "image": "https://images.unsplash.com/photo-1581094288338-2314dddb7ece?w=400"
        }
    ]
    
    # Create responsive grid - 2 columns on tablet, 1 on mobile, 4 on desktop
    cols = st.columns([1, 1, 1, 1])
    for idx, project in enumerate(projects_data):
        with cols[idx % 4]:
            st.markdown(f"""
            <div class="project-card">
                <img src="{project['image']}" class="project-image" alt="{project['name']}">
                <div style="padding: 1.5rem;">
                    <h3 style="margin-bottom: 0.5rem;">{project['name']}</h3>
                    <p style="margin: 0.5rem 0;">📍 {project['location']}</p>
                    <p style="margin: 0.5rem 0;">🏢 {project['type']}</p>
                    <p style="font-weight: 600;">📐 {project['area']}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Services Section - Responsive
    st.markdown('<h1 class="section-title">🛠️ Our Premium Services</h1>', unsafe_allow_html=True)
    
    # Responsive columns
    service_cols = st.columns([1, 1, 1, 1])
    
    services = [
        {
            "icon": "🏠",
            "title": "Residential",
            "items": ["Individual Houses", "Luxury Villas", "Apartments", "Duplex Homes"],
            "price": "Starting ₹1,800/sq.ft",
            "gradient": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
        },
        {
            "icon": "🏢",
            "title": "Commercial",
            "items": ["Office Buildings", "Shopping Malls", "Hotels & Resorts", "Showrooms"],
            "price": "Starting ₹2,200/sq.ft",
            "gradient": "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)"
        },
        {
            "icon": "🏭",
            "title": "Industrial",
            "items": ["Factories", "Warehouses", "Industrial Sheds", "Storage Units"],
            "price": "Starting ₹1,500/sq.ft",
            "gradient": "linear-gradient(135deg, #fa709a 0%, #fee140 100%)"
        },
        {
            "icon": "🔧",
            "title": "Specialized",
            "items": ["Renovation", "Interior Design", "Landscaping", "Consulting"],
            "price": "Custom Pricing",
            "gradient": "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
        }
    ]
    
    for idx, service in enumerate(services):
        with service_cols[idx]:
            items_html = "".join([f"<li>✅ {item}</li>" for item in service['items']])
            st.markdown(f"""
            <div class="service-card">
                <div class="feature-icon">{service['icon']}</div>
                <h3 class="gradient-text">{service['title']}</h3>
                <ul style="list-style: none; padding: 0;">
                    {items_html}
                </ul>
                <div class="badge" style="background: {service['gradient']};">
                    {service['price']}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Why Choose Us Section - Responsive
    st.markdown('<h1 class="section-title">🌟 Why Choose Us?</h1>', unsafe_allow_html=True)
    
    why_cols = st.columns(3)
    
    reasons = [
        {
            "icon": "🏅",
            "title": "Quality Assurance",
            "desc": "We use only the best materials and latest construction techniques to ensure superior quality in every project."
        },
        {
            "icon": "⏰",
            "title": "Timely Delivery",
            "desc": "We understand the value of time and ensure all projects are completed within the promised timeline."
        },
        {
            "icon": "💰",
            "title": "Transparent Pricing",
            "desc": "No hidden costs or surprises. We provide detailed quotations and maintain complete transparency."
        }
    ]
    
    for idx, reason in enumerate(reasons):
        with why_cols[idx]:
            st.markdown(f"""
            <div class="timeline-item">
                <h3>{reason['icon']} {reason['title']}</h3>
                <p>{reason['desc']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Testimonials - Responsive
    st.markdown('<h1 class="section-title">💬 What Our Clients Say</h1>', unsafe_allow_html=True)
    
    testimonial_cols = st.columns(3)
    
    testimonials = [
        {
            "text": "Excellent work! They completed our dream home exactly as we envisioned. Professional team and quality construction.",
            "name": "Raj Kumar",
            "role": "Homeowner, Hyderabad"
        },
        {
            "text": "NRC completed our commercial complex on time and within budget. Their attention to detail is commendable.",
            "name": "Priya Sharma",
            "role": "Business Owner, Vijayawada"
        },
        {
            "text": "Professional, reliable, and skilled team. They transformed our old building into a modern masterpiece.",
            "name": "Venkat Rao",
            "role": "Property Developer, Guntur"
        }
    ]
    
    for idx, testimonial in enumerate(testimonials):
        with testimonial_cols[idx]:
            st.markdown(f"""
            <div class="testimonial-card">
                <p>"{testimonial['text']}"</p>
                <h4 style="color: #667eea; margin-top: 1rem;">- {testimonial['name']}</h4>
                <p style="opacity: 0.7; font-size: 0.9rem;">{testimonial['role']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Call to Action - Responsive
    st.markdown("""
    <div class="cta-section pulse">
        <h2 style="font-size: clamp(1.5rem, 3vw, 2.5rem); margin-bottom: 1rem;">Ready to Build Your Dream Project?</h2>
        <p style="font-size: clamp(1rem, 2vw, 1.2rem); margin-bottom: 2rem;">Get in touch with us today for a free consultation and quotation!</p>
        <div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 1rem;">
            <span style="font-size: clamp(1rem, 2vw, 1.5rem);">📞 +91 99898-48634</span>
            <span style="font-size: clamp(0.9rem, 1.5vw, 1.5rem);">📧 pavanragavakumarnayudu@gmail.com</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Worker Registration Page - Responsive
def worker_registration_page():
    load_css()
    display_theme_toggle()
    
    st.markdown("""
    <div class="hero-container">
        <h1 class="hero-title">👷‍♂️ Join Our Team</h1>
        <p style="font-size: clamp(1rem, 2vw, 1.2rem);">Become part of Andhra Pradesh's leading construction company</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Benefits Section - Responsive
    benefit_cols = st.columns([1, 1, 1])
    
    benefits = [
        {
            "icon": "💰",
            "title": "Competitive Pay",
            "desc": "Daily wages from ₹600 to ₹1500 based on skills and experience"
        },
        {
            "icon": "🏥",
            "title": "Insurance Coverage",
            "desc": "Health and accident insurance for all registered workers"
        },
        {
            "icon": "📈",
            "title": "Career Growth",
            "desc": "Training programs and opportunities for skill development"
        }
    ]
    
    for idx, benefit in enumerate(benefits):
        with benefit_cols[idx]:
            st.markdown(f"""
            <div class="service-card">
                <div class="feature-icon">{benefit['icon']}</div>
                <h3>{benefit['title']}</h3>
                <p>{benefit['desc']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Registration Form - Responsive
    st.markdown('<h2 class="gradient-text" style="text-align: center; font-size: clamp(1.5rem, 3vw, 2.5rem); margin: 2rem 0;">Registration Form</h2>', unsafe_allow_html=True)
    
    with st.form("worker_reg", clear_on_submit=True):
        # Form columns - responsive
        form_cols = st.columns([1, 1])
        
        with form_cols[0]:
            name = st.text_input("Full Name *", placeholder="Enter your full name")
            phone = st.text_input("Phone Number *", placeholder="10-digit mobile number", max_chars=10)
            village = st.text_input("Village/City *", placeholder="Your location")
            worker_type = st.selectbox("Worker Type *", ["Select", "Labour", "Mestri"])
        
        with form_cols[1]:
            specialization = st.selectbox("Specialization *", [
                "Select", "Mason", "Carpenter", "Helper", "Plumber",
                "Electrician", "Painter", "Welder", "Supervisor"
            ])
            experience = st.selectbox("Experience", ["0-1 years", "1-3 years", "3-5 years", "5-10 years", "10+ years"])
            availability = st.selectbox("Availability *", ["Select", "Available", "Not Available"])
            rate = st.slider("Expected Daily Rate (₹)", 500, 2000, 800, 50)
        
        additional = st.text_area("Additional Skills", placeholder="Mention any additional skills or certifications...")
        terms = st.checkbox("I agree to terms and conditions")
        
        submit_cols = st.columns([1, 2, 1])
        with submit_cols[1]:
            if st.form_submit_button("🚀 Submit Registration", use_container_width=True):
                if all([name, phone, village, worker_type != "Select", 
                       specialization != "Select", availability != "Select", terms]):
                    if len(phone) == 10 and phone.isdigit():
                        try:
                            worker_id = WorkerDB.add_worker({
                                'name': name,
                                'phone': phone,
                                'village': village,
                                'worker_type': worker_type,
                                'specialization': specialization,
                                'experience': experience,
                                'availability': availability,
                                'expected_rate': rate,
                                'additional_skills': additional,
                                'registration_date': datetime.date.today().strftime("%Y-%m-%d")
                            })
                            st.balloons()
                            st.success(f"""
                            ### ✅ Registration Successful!
                            
                            Welcome to Nayudu RamaRao Constructions family!
                            
                            **Your Registration ID:** `{worker_id}`
                            
                            We will contact you at **{phone}** within 24-48 hours.
                            """)
                        except Exception as e:
                            st.error(f"Registration failed: {str(e)}")
                    else:
                        st.error("Please enter a valid 10-digit phone number")
                else:
                    st.error("Please fill all required fields and agree to terms")

# Customer Request Page - Responsive
def customer_request_page():
    load_css()
    display_theme_toggle()
    
    st.markdown("""
    <div class="hero-container">
        <h1 class="hero-title">🏡 Start Your Dream Project</h1>
        <p style="font-size: clamp(1rem, 2vw, 1.2rem);">Get a free consultation and detailed quotation for your construction project</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Process Steps - Responsive
    st.markdown('<h2 class="gradient-text" style="text-align: center; font-size: clamp(1.5rem, 3vw, 2.5rem);">Our Simple Process</h2>', unsafe_allow_html=True)
    
    process_cols = st.columns([1, 1, 1, 1])
    
    process_steps = [
        {"icon": "📝", "step": "1. Submit Request", "desc": "Fill the form with your project details"},
        {"icon": "📞", "step": "2. Consultation", "desc": "Our team will contact you within 24 hours"},
        {"icon": "📋", "step": "3. Get Quote", "desc": "Receive detailed quotation and timeline"},
        {"icon": "🏗️", "step": "4. Start Building", "desc": "Begin construction with our expert team"}
    ]
    
    for idx, step in enumerate(process_steps):
        with process_cols[idx]:
            st.markdown(f"""
            <div class="timeline-item" style="text-align: center;">
                <div class="feature-icon">{step['icon']}</div>
                <h4>{step['step']}</h4>
                <p>{step['desc']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Request Form - Responsive
    st.markdown('<h2 class="gradient-text" style="text-align: center; font-size: clamp(1.5rem, 3vw, 2.5rem); margin: 2rem 0;">Project Request Form</h2>', unsafe_allow_html=True)
    
    with st.form("customer_req", clear_on_submit=True):
        st.markdown("### 👤 Customer Information")
        
        # Customer info columns - responsive
        cust_cols = st.columns([1, 1])
        
        with cust_cols[0]:
            name = st.text_input("Full Name *", placeholder="Enter your name")
            phone = st.text_input("Phone Number *", placeholder="10-digit mobile", max_chars=10)
            email = st.text_input("Email", placeholder="your.email@example.com")
        
        with cust_cols[1]:
            address = st.text_area("Address *", placeholder="Complete address")
            contact_method = st.selectbox("Preferred Contact", ["Phone", "WhatsApp", "Email"])
        
        st.markdown("### 🏗️ Project Details")
        
        # Project details columns - responsive
        proj_cols = st.columns([1, 1])
        
        with proj_cols[0]:
            project_type = st.selectbox("Project Type *", [
                "New Residential", "Commercial", "Industrial", "Renovation"
            ])
            location = st.text_input("Project Location *", placeholder="Project site location")
            area = st.text_input("Construction Area (sq.ft) *", placeholder="Total area")
        
        with proj_cols[1]:
            floors = st.selectbox("Floors *", ["Ground", "G+1", "G+2", "G+3", "More"])
            budget = st.selectbox("Budget Range *", [
                "₹5-10 Lakhs", "₹10-20 Lakhs", "₹20-30 Lakhs", 
                "₹30-50 Lakhs", "Above ₹50 Lakhs"
            ])
            timeline = st.selectbox("Timeline *", ["1-3 months", "3-6 months", "6-12 months", "1+ years"])
        
        start_date = st.date_input("Preferred Start Date", min_value=datetime.date.today())
        loan = st.selectbox("Loan Required?", ["No", "Yes, need assistance", "Already arranged"])
        
        special = st.multiselect("Special Requirements", [
            "Earthquake Resistant", "Solar Panels", "Rainwater Harvesting", 
            "Smart Home", "Swimming Pool", "Garden/Landscaping"
        ])
        
        details = st.text_area("Additional Details", placeholder="Any specific requirements or questions...")
        terms = st.checkbox("I agree to share my information for project consultation")
        
        submit_cols = st.columns([1, 2, 1])
        with submit_cols[1]:
            if st.form_submit_button("🚀 Submit Request", use_container_width=True):
                if all([name, phone, address, location, area, terms]):
                    if len(phone) == 10 and phone.isdigit():
                        try:
                            request_id = ProjectDB.add_project_request({
                                'customer_name': name,
                                'customer_phone': phone,
                                'customer_email': email,
                                'customer_address': address,
                                'preferred_contact': contact_method,
                                'project_type': project_type,
                                'project_location': location,
                                'construction_area': area,
                                'floors': floors,
                                'budget_range': budget,
                                'timeline': timeline,
                                'start_date': start_date.strftime("%Y-%m-%d"),
                                'loan_required': loan,
                                'special_requirements': special,
                                'additional_details': details,
                                'request_date': datetime.date.today().strftime("%Y-%m-%d")
                            })
                            st.balloons()
                            st.success(f"""
                            ### ✅ Request Submitted Successfully!
                            
                            Thank you for choosing Nayudu RamaRao Constructions!
                            
                            **Your Request ID:** `{request_id}`
                            
                            Our team will contact you at **{phone}** within 24 hours.
                            """)
                        except Exception as e:
                            st.error(f"Submission failed: {str(e)}")
                    else:
                        st.error("Please enter a valid 10-digit phone number")
                else:
                    st.error("Please fill all required fields and agree to terms")

# Admin Login Page - Responsive
def admin_login_page():
    if not st.session_state.admin_logged_in:
        load_css()
        display_theme_toggle()
        
        st.markdown("""
        <div class="hero-container">
            <h1 class="hero-title">🔐 Admin Portal</h1>
            <p style="font-size: clamp(1rem, 2vw, 1.2rem);">Secure access for administrators</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Responsive login form
        login_cols = st.columns([1, 2, 1])
        with login_cols[1]:
            st.markdown('<div class="login-form">', unsafe_allow_html=True)
            with st.form("login"):
                st.markdown("#### Please Login to Continue")
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                
                st.markdown("")
                submitted = st.form_submit_button("🔓 Login", use_container_width=True)
                
                if submitted:
                    if username and password:
                        user = AdminAuth.authenticate(username, password)
                        if user:
                            st.session_state.admin_logged_in = True
                            st.session_state.admin_user = user
                            st.success("✅ Login successful!")
                            st.rerun()
                        else:
                            st.error("❌ Invalid credentials. Please check your username and password.")
                    else:
                        st.error("Please enter both username and password")
            st.markdown('</div>', unsafe_allow_html=True)
    else:
        admin_dashboard()

# Admin Dashboard - Responsive
def admin_dashboard():
    load_css()
    display_theme_toggle()
    
    st.markdown(f"# 🏛 Admin Dashboard")
    st.markdown(f"### Welcome, {st.session_state.admin_user['username'].upper()}!")
    
    # Dashboard header with logout
    header_cols = st.columns([6, 1])
    with header_cols[1]:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.admin_logged_in = False
            st.session_state.admin_user = None
            st.rerun()
    
    # Dashboard tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "👷 Workers", "📋 Projects", "⚙️ Settings"])
    
    with tab1:
        workers = WorkerDB.get_all_workers()
        projects = ProjectDB.get_all_requests()
        
        st.markdown("### 📈 Dashboard Statistics")
        
        # Responsive stats grid
        stats_cols = st.columns([1, 1, 1, 1])
        with stats_cols[0]:
            st.metric("Total Workers", len(workers))
        with stats_cols[1]:
            st.metric("Available Workers", len([w for w in workers if w.get('availability') == 'Available']))
        with stats_cols[2]:
            st.metric("Total Projects", len(projects))
        with stats_cols[3]:
            st.metric("Pending Projects", len([p for p in projects if p.get('status') == 'New Request']))
        
        # Recent Activities - Responsive
        st.markdown("### 🕐 Recent Activities")
        
        activity_cols = st.columns([1, 1])
        
        with activity_cols[0]:
            st.markdown("#### Latest Worker Registrations")
            recent_workers = workers[:5] if workers else []
            for worker in recent_workers:
                st.info(f"👷 {worker.get('name')} - {worker.get('specialization')} ({worker.get('worker_id')})")
        
        with activity_cols[1]:
            st.markdown("#### Latest Project Requests")
            recent_projects = projects[:5] if projects else []
            for project in recent_projects:
                st.info(f"🏗 {project.get('customer_name')} - {project.get('project_type')} ({project.get('request_id')})")
    
    with tab2:
        st.markdown("### 👷 Worker Management")
        
        # Search filters - Responsive
        filter_cols = st.columns([1, 1, 1])
        with filter_cols[0]:
            filter_type = st.selectbox("Filter by Type", ["All", "Labour", "Mestri"])
        with filter_cols[1]:
            filter_availability = st.selectbox("Filter by Availability", ["All", "Available", "Not Available"])
        with filter_cols[2]:
            filter_status = st.selectbox("Filter by Status", ["All", "New Registration", "Verified", "Active", "Inactive"])
        
        workers = WorkerDB.search_workers({
            'worker_type': filter_type,
            'availability': filter_availability,
            'status': filter_status
        })
        
        st.markdown(f"#### Total Workers Found: {len(workers)}")
        
        for worker in workers:
            with st.expander(f"👷 {worker.get('name')} - {worker.get('worker_id')}"):
                # Responsive worker details
                detail_cols = st.columns([2, 1, 1])
                
                with detail_cols[0]:
                    st.write(f"**Name:** {worker.get('name')}")
                    st.write(f"**Phone:** {worker.get('phone')}")
                    st.write(f"**Type:** {worker.get('worker_type')}")
                    st.write(f"**Specialization:** {worker.get('specialization')}")
                    st.write(f"**Village:** {worker.get('village')}")
                    st.write(f"**Experience:** {worker.get('experience')}")
                    st.write(f"**Rate:** ₹{worker.get('expected_rate')}/day")
                    st.write(f"**Status:** {worker.get('status')}")
                    st.write(f"**Availability:** {worker.get('availability')}")
                
                with detail_cols[1]:
                    new_status = st.selectbox("Update Status", 
                        ["New Registration", "Verified", "Active", "Inactive"],
                        index=["New Registration", "Verified", "Active", "Inactive"].index(worker.get('status', 'New Registration')),
                        key=f"status_{worker.get('worker_id')}")
                    
                    if st.button("Update", key=f"update_{worker.get('worker_id')}"):
                        if WorkerDB.update_worker_status(worker.get('worker_id'), new_status):
                            st.success("Status Updated!")
                            st.rerun()
                
                with detail_cols[2]:
                    if st.button("🗑️ Delete", key=f"delete_{worker.get('worker_id')}"):
                        if WorkerDB.delete_worker(worker.get('worker_id')):
                            st.success("Worker Deleted!")
                            st.rerun()
    
    with tab3:
        st.markdown("### 📋 Project Management")
        
        projects = ProjectDB.get_all_requests()
        st.markdown(f"#### Total Projects: {len(projects)}")
        
        for project in projects:
            with st.expander(f"🏗 {project.get('customer_name')} - {project.get('request_id')}"):
                # Responsive project details
                proj_cols = st.columns([2, 1, 1])
                
                with proj_cols[0]:
                    st.write(f"**Customer:** {project.get('customer_name')}")
                    st.write(f"**Phone:** {project.get('customer_phone')}")
                    st.write(f"**Email:** {project.get('customer_email', 'N/A')}")
                    st.write(f"**Project Type:** {project.get('project_type')}")
                    st.write(f"**Location:** {project.get('project_location')}")
                    st.write(f"**Area:** {project.get('construction_area')} sq.ft")
                    st.write(f"**Floors:** {project.get('floors')}")
                    st.write(f"**Budget:** {project.get('budget_range')}")
                    st.write(f"**Timeline:** {project.get('timeline')}")
                    st.write(f"**Status:** {project.get('status')}")
                
                with proj_cols[1]:
                    new_status = st.selectbox("Update Status",
                        ["New Request", "Under Review", "Approved", "In Progress", "Completed", "Rejected"],
                        index=["New Request", "Under Review", "Approved", "In Progress", "Completed", "Rejected"].index(project.get('status', 'New Request')),
                        key=f"proj_status_{project.get('request_id')}")
                    
                    notes = st.text_area("Notes", value=project.get('project_notes', ''), 
                                       key=f"notes_{project.get('request_id')}")
                    
                    if st.button("Update", key=f"proj_update_{project.get('request_id')}"):
                        if ProjectDB.update_request_status(project.get('request_id'), new_status, notes):
                            st.success("Status Updated!")
                            st.rerun()
                
                with proj_cols[2]:
                    if st.button("🗑️ Delete", key=f"proj_delete_{project.get('request_id')}"):
                        if ProjectDB.delete_project(project.get('request_id')):
                            st.success("Project Deleted!")
                            st.rerun()
    
    with tab4:
        st.markdown("### ⚙️ System Settings")
        
        # Responsive settings layout
        settings_cols = st.columns([1, 1])
        
        with settings_cols[0]:
            st.markdown("#### Add New Admin User")
            with st.form("add_admin"):
                new_username = st.text_input("Username")
                new_password = st.text_input("Password", type="password")
                new_role = st.selectbox("Role", ["admin", "super_admin"])
                
                if st.form_submit_button("Add User"):
                    if new_username and new_password:
                        try:
                            AdminAuth.add_admin_user(new_username, new_password, new_role)
                            st.success(f"✅ User {new_username} added successfully!")
                        except Exception as e:
                            st.error(f"Failed to add user: {str(e)}")
                    else:
                        st.error("Please enter both username and password")
        
        with settings_cols[1]:
            st.markdown("#### Database Management")
            
            # Export Data
            if st.button("📥 Export Workers Data"):
                workers = WorkerDB.get_all_workers()
                if workers:
                    df = pd.DataFrame(workers)
                    csv = df.to_csv(index=False)
                    st.download_button("Download Workers CSV", csv, "workers.csv", "text/csv")
            
            if st.button("📥 Export Projects Data"):
                projects = ProjectDB.get_all_requests()
                if projects:
                    df = pd.DataFrame(projects)
                    csv = df.to_csv(index=False)
                    st.download_button("Download Projects CSV", csv, "projects.csv", "text/csv")

# Footer - Responsive
def display_footer():
    load_css()
    st.markdown("""
    <div class="cta-section" style="text-align: center;">
        <h2 style="font-size: clamp(1.5rem, 3vw, 2rem); margin-bottom: 2rem;">🏗 Nayudu RamaRao Constructions</h2>
        <div style="display: flex; flex-wrap: wrap; justify-content: space-around; gap: 2rem; text-align: left; max-width: 1200px; margin: 0 auto;">
            <div style="flex: 1; min-width: 200px;">
                <h4>📞 Contact</h4>
                <p>+91 99898-48634<br>
                pavanragavakumarnayudu@gmail.com</p>
            </div>
            <div style="flex: 1; min-width: 200px;">
                <h4>📍 Location</h4>
                <p>Kondamuru, Near Addanki<br>
                Prakasam District, AP</p>
            </div>
            <div style="flex: 1; min-width: 200px;">
                <h4>🏆 Certifications</h4>
                <p>ISO 9001:2015<br>
                Licensed Contractor</p>
            </div>
        </div>
        <hr style="margin: 2rem 0; opacity: 0.3;">
        <p>© 2024 Nayudu RamaRao Constructions. All rights reserved.</p>
    </div>
    """, unsafe_allow_html=True)

# Main Application
def main():
    init_session_state()
    
    # Force create pavan user on first run
    success, message = init_database(force_reset_admin=True)
    
    if not success:
        st.error("Database initialization failed")
        return
    
    # Theme Toggle in Sidebar with circular button
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1.5rem; border-radius: 15px; margin-bottom: 1rem;">
            <h2 style="color: white; margin: 0;">🏗 NRC</h2>
            <p style="color: white; margin: 0.5rem 0 0 0;">Nayudu RamaRao Constructions</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Circular theme toggle button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            theme_text = "🌙" if st.session_state.theme == 'light' else "☀️"
            if st.button(theme_text, use_container_width=False, key="theme-toggle-trigger"):
                toggle_theme()
                st.rerun()
        
        st.markdown("---")
        
        # Page selector with callback
        page = st.selectbox(
            "Navigate to:", 
            PAGES,
            index=st.session_state.page_index,
            key="page_selector",
            on_change=on_page_change
        )
    
    # Page routing based on session state
    current_page = st.session_state.current_page
    
    if current_page == "🏠 Home":
        home_page()
    elif current_page == "👷‍♂️ Worker Registration":
        worker_registration_page()
    elif current_page == "🏡 Customer Request":
        customer_request_page()
    elif current_page == "🔐 Admin Portal":
        admin_login_page()
    
    display_footer()

if __name__ == "__main__":
    main()