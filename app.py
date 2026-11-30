"""StudyPilot AI — Intelligent Personalized Study Planning System.
Main Application Entry Point (Series 1).
"""
import streamlit as st
import sys
from pathlib import Path

# Add project root to sys.path to enable clean imports
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.database import db
from core.student_manager import StudentManager
from ui.styles import apply_custom_css
from ui.dashboard import render_dashboard
from ui.subjects import render_subjects_page
from ui.topics import render_topics_page
from ui.exam_schedule import render_exam_schedule_page
from ui.study_planner import render_study_planner_page
from ui.settings import render_settings_page

# Page Configuration
st.set_page_config(
    page_title="StudyPilot AI — Intelligent Study Planner",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply Rich CSS Design System
apply_custom_css()

def main():
    # Initialize Student Profile
    student_mgr = StudentManager(db)
    student = student_mgr.get_or_create_default_student(
        name="Aaroh Wankhade",
        academic_level="B.Tech Computer Science / AI & Data Science (2025-29)"
    )
    student_id = student["id"]

    # Sidebar Brand & Navigation
    with st.sidebar:
        st.markdown("""
        <div style="padding: 0.5rem 0 1.25rem 0; border-bottom: 1px solid rgba(255,255,255,0.08); margin-bottom: 1.25rem;">
            <div style="display: flex; align-items: center; gap: 0.6rem;">
                <span style="font-size: 1.8rem;">🎓</span>
                <div>
                    <h2 style="font-size: 1.25rem; font-weight: 800; margin: 0; color: #ffffff; letter-spacing: -0.02em;">StudyPilot AI</h2>
                    <span style="font-size: 0.72rem; color: #818cf8; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Intelligent Study Assistant</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Handle programmatic navigation
        default_idx = 0
        nav_options = [
            "Dashboard",
            "My Subjects",
            "My Topics",
            "Exam Schedule",
            "Study Planner",
            "Settings"
        ]
        
        # Check URL query param first
        page_param = st.query_params.get("page")
        if page_param and page_param in nav_options:
            default_idx = nav_options.index(page_param)
        elif "nav_to" in st.session_state:
            target_nav = st.session_state.pop("nav_to")
            if target_nav in nav_options:
                default_idx = nav_options.index(target_nav)

        # Navigation Menu
        nav_selection = st.radio(
            "Navigate",
            options=[
                "Dashboard",
                "My Subjects",
                "My Topics",
                "Exam Schedule",
                "Study Planner",
                "Settings"
            ],
            index=default_idx,
            label_visibility="collapsed"
        )

        st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)

        # Active Profile Info Card in Sidebar
        st.markdown(f"""
        <div style="background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255,255,255,0.06); border-radius: 10px; padding: 0.85rem; font-size: 0.8rem;">
            <div style="color: #94a3b8; font-weight: 600; text-transform: uppercase; font-size: 0.68rem; margin-bottom: 0.2rem;">Active Student</div>
            <div style="color: #ffffff; font-weight: 700; font-size: 0.95rem;">{student.get('name', 'Student')}</div>
            <div style="color: #cbd5e1; font-size: 0.78rem;">{student.get('academic_level', 'Student')}</div>
            <div style="margin-top: 0.5rem; color: #86efac; font-size: 0.72rem; font-weight: 600;">● System Operational</div>
        </div>
        """, unsafe_allow_html=True)

    # Route Page
    try:
        if nav_selection == "Dashboard":
            render_dashboard(student_id)
        elif nav_selection == "My Subjects":
            render_subjects_page(student_id)
        elif nav_selection == "My Topics":
            render_topics_page(student_id)
        elif nav_selection == "Exam Schedule":
            render_exam_schedule_page(student_id)
        elif nav_selection == "Study Planner":
            render_study_planner_page(student_id)
        elif nav_selection == "Settings":
            render_settings_page(student_id)
    except Exception as e:
        st.error(f"An unexpected application error occurred: {e}")
        st.exception(e)

if __name__ == "__main__":
    main()
