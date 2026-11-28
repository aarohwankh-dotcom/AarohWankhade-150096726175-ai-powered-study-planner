"""Settings and configuration management interface for StudyPilot AI."""
import streamlit as st
from core.student_manager import StudentManager
from core.validators import ValidationError
from core.ai_client import GeminiClient
from config import DAYS_OF_WEEK

def render_settings_page(student_id: int):
    student_mgr = StudentManager()
    student = student_mgr.get_student(student_id)
    prefs = student_mgr.get_preferences(student_id)
    weekly_avail = student_mgr.get_weekly_availability(student_id)
    avail_by_day = {a["day_of_week"]: a for a in weekly_avail}

    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <h1 style="font-size: 2rem; font-weight: 800; margin-bottom: 0.25rem;">
            ⚙️ Preferences & Settings
        </h1>
        <p style="color: #94a3b8; font-size: 1rem; margin: 0;">
            Customize your academic profile, daily study availability windows, scheduling constraints, and AI configuration.
        </p>
    </div>
    """, unsafe_allow_html=True)

    tab_profile, tab_avail, tab_sched, tab_ai = st.tabs([
        "👤 Student Profile",
        "🕒 Daily Availability Schedule",
        "📐 Scheduling Constraints",
        "🤖 AI Configuration (BYOK)"
    ])

    with tab_profile:
        st.markdown("### Student Profile")
        with st.form("student_profile_form"):
            col1, col2 = st.columns(2)
            with col1:
                name_val = st.text_input("Student Name *", value=student.get("name", "Student"))
            with col2:
                level_val = st.text_input("Academic Level / Year *", value=student.get("academic_level", "University Year 2"))

            saved_profile = st.form_submit_button("Update Profile", type="primary")
            if saved_profile:
                try:
                    student_mgr.update_student(student_id, name_val, level_val)
                    st.success("Student profile updated successfully!")
                    st.rerun()
                except ValidationError as ve:
                    st.error(str(ve))

    with tab_avail:
        st.markdown("### Weekly Availability Schedule")
        st.caption("Specify distinct study windows and hours for each day of the week. Days marked unavailable will never have study sessions scheduled.")

        for day in DAYS_OF_WEEK:
            d_cfg = avail_by_day.get(day, {})
            with st.expander(f"📅 {day} Settings", expanded=False):
                with st.form(f"avail_form_{day}"):
                    c1, c2, c3, c4 = st.columns(4)
                    with c1:
                        is_avail = st.checkbox("Available to study", value=bool(d_cfg.get("is_available", 1)), key=f"is_av_{day}")
                    with c2:
                        s_time = st.text_input("Window Start (HH:MM)", value=d_cfg.get("start_time", "09:00"), key=f"st_{day}")
                    with c3:
                        e_time = st.text_input("Window End (HH:MM)", value=d_cfg.get("end_time", "18:00"), key=f"et_{day}")
                    with c4:
                        hours = st.number_input("Max Study Hours", min_value=0.5, max_value=24.0, value=float(d_cfg.get("available_hours", 3.0)), step=0.5, key=f"hrs_{day}")

                    if st.form_submit_button(f"Save {day}", type="primary"):
                        try:
                            student_mgr.set_day_availability(
                                student_id=student_id,
                                day_of_week=day,
                                is_available=is_avail,
                                start_time=s_time,
                                end_time=e_time,
                                available_hours=hours
                            )
                            st.success(f"{day} availability updated!")
                            st.rerun()
                        except ValidationError as ve:
                            st.error(str(ve))

    with tab_sched:
        st.markdown("### Scheduling Algorithm Parameters")
        with st.form("scheduling_prefs_form"):
            col1, col2 = st.columns(2)
            with col1:
                short_b = st.number_input("Short Break Duration (minutes)", min_value=5, max_value=30, value=int(prefs.get("break_duration", 10)), step=5)
                long_b = st.number_input("Long Break Duration (minutes)", min_value=10, max_value=60, value=int(prefs.get("long_break_duration", 20)), step=5)
                max_cont = st.number_input("Max Continuous Study (minutes before long break)", min_value=30, max_value=240, value=int(prefs.get("max_continuous_minutes", 120)), step=15)

            with col2:
                rev_ratio = st.slider("Revision Time Allocation Ratio (%)", min_value=0, max_value=50, value=int(prefs.get("revision_ratio", 0.20) * 100), step=5, help="Percentage of preparation window reserved exclusively for revision before exams.")
                def_start = st.text_input("Default Start Time", value=prefs.get("preferred_start_time", "09:00"))
                def_end = st.text_input("Default End Time", value=prefs.get("preferred_end_time", "18:00"))

            save_prefs = st.form_submit_button("Save Scheduling Preferences", type="primary")
            if save_prefs:
                try:
                    student_mgr.update_preferences(
                        student_id=student_id,
                        preferred_start_time=def_start,
                        preferred_end_time=def_end,
                        daily_available_hours=float(prefs.get("daily_available_hours", 3.0)),
                        preferred_study_days=DAYS_OF_WEEK,
                        break_duration=int(short_b),
                        long_break_duration=int(long_b),
                        max_continuous_minutes=int(max_cont),
                        revision_ratio=float(rev_ratio / 100.0)
                    )
                    st.success("Preferences updated!")
                    st.rerun()
                except ValidationError as ve:
                    st.error(str(ve))

    with tab_ai:
        st.markdown("### Google Gemini Integration (BYOK)")
        st.markdown("""
        StudyPilot AI supports **Bring Your Own Key (BYOK)** for Google Gemini models.
        - **Session Memory Only**: Your API key is held exclusively in volatile session state and is **never** written to the SQLite database or saved on disk.
        - **Fallback Guarantee**: The core scheduling engine and intelligent heuristic advisor function completely and reliably without an API key.
        """)

        current_key = st.session_state.get("gemini_api_key", "")
        with st.form("gemini_key_form"):
            key_input = st.text_input(
                "Gemini API Key",
                value=current_key,
                type="password",
                placeholder="AIzaSy...",
                help="Enter your personal Google Gemini API key"
            )
            col_k1, col_k2 = st.columns(2)
            with col_k1:
                save_key = st.form_submit_button("Save Key in Session", type="primary")
            with col_k2:
                clear_key = st.form_submit_button("Clear Key from Session")

            if save_key:
                if key_input and key_input.strip():
                    st.session_state["gemini_api_key"] = key_input.strip()
                    st.success("API key stored in session memory!")
                    st.rerun()
                else:
                    st.warning("Please provide a valid API key string.")

            if clear_key:
                st.session_state.pop("gemini_api_key", None)
                st.info("API key cleared from session memory.")
                st.rerun()

        # Connection status indicator
        if current_key:
            st.markdown("#### Key Status")
            st.success("🟢 API Key is configured in active session.")
            if st.button("Test Gemini Connection"):
                try:
                    test_client = GeminiClient(api_key=current_key)
                    res = test_client.generate_json_response(
                        prompt="Return a JSON with greeting 'Connection successful'",
                        system_instruction="Output JSON only"
                    )
                    st.success(f"Connection test succeeded! Received: {res}")
                except Exception as e:
                    st.error(f"Connection test failed: {e}")
        else:
            st.markdown("#### Key Status")
            st.warning("🟡 No API Key set. Using intelligent offline heuristic engine.")
