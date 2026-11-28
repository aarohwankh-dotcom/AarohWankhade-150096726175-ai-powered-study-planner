"""Examination schedule and countdown management interface."""
import streamlit as st
from datetime import date, datetime
from core.subject_manager import SubjectManager
from core.exam_manager import ExamManager
from core.validators import ValidationError
from config import SUBJECT_PRIORITIES

def render_exam_schedule_page(student_id: int):
    subject_mgr = SubjectManager()
    exam_mgr = ExamManager()

    subjects = subject_mgr.get_subjects(student_id)
    upcoming_exams = exam_mgr.get_upcoming_exams(student_id)
    warnings = exam_mgr.get_exam_warnings(student_id)

    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <h1 style="font-size: 2rem; font-weight: 800; margin-bottom: 0.25rem;">
            🎯 Examination Schedule & Deadlines
        </h1>
        <p style="color: #94a3b8; font-size: 1rem; margin: 0;">
            Track countdown timelines, prioritize critical milestones, and review preparation readiness.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Proactive Warnings
    if warnings:
        for w in warnings:
            banner_class = "warning-banner" if w["level"] in ["critical", "warning"] else "warning-banner-amber"
            st.markdown(f"""
            <div class="{banner_class}">
                <strong>⚠️ {w['subject']}:</strong> {w['message']}
            </div>
            """, unsafe_allow_html=True)

    tab_overview, tab_manage = st.tabs(["⏱️ Exam Countdowns", "⚙️ Configure Exam Dates"])

    with tab_overview:
        if not upcoming_exams:
            st.info("No exam dates have been set yet. Switch to the '⚙️ Configure Exam Dates' tab to assign exam dates to your subjects.")
            return

        st.markdown(f"**Tracking {len(upcoming_exams)} scheduled examination(s)**")

        for exam in upcoming_exams:
            days = exam["days_remaining"]
            urgency = exam["urgency"]
            badge_class = "badge-high" if urgency in ["Critical", "High"] else ("badge-medium" if urgency == "Medium" else "badge-low")

            if days < 0:
                countdown_label = f"Concluded ({abs(days)}d ago)"
            elif days == 0:
                countdown_label = "EXAM TODAY!"
            elif days == 1:
                countdown_label = "TOMORROW!"
            else:
                countdown_label = f"{days} days remaining"

            st.markdown(f"""
            <div class="sp-card" style="margin-bottom: 1rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
                    <div>
                        <h3 style="margin: 0; font-size: 1.35rem; color: #ffffff;">{exam['subject_name']}</h3>
                        <span style="font-size: 0.85rem; color: #94a3b8;">{exam.get('notes') or 'Standard Examination'}</span>
                    </div>
                    <div style="text-align: right;">
                        <span class="countdown-pill">{countdown_label}</span>
                    </div>
                </div>
                <div style="display: flex; gap: 2rem; font-size: 0.9rem; color: #cbd5e1; border-top: 1px solid rgba(255,255,255,0.06); padding-top: 0.75rem;">
                    <span>📅 Scheduled Date: <strong style="color: #ffffff;">{exam['exam_date']}</strong></span>
                    <span>⚡ Urgency: <span class="badge {badge_class}">{urgency}</span></span>
                    <span>📚 Enrolled Topics: <strong style="color: #a5b4fc;">{exam['topic_count']}</strong></span>
                    <span>⏱️ Total Workload: <strong style="color: #a5b4fc;">{exam['required_study_hours']} hrs</strong></span>
                    {f"<span>🎯 Target: <strong>{exam['target_score']}</strong></span>" if exam.get('target_score') else ""}
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab_manage:
        st.markdown("### Set or Update an Examination Date")
        if not subjects:
            st.warning("Please add at least one subject first.")
            return

        subject_map = {s["name"]: s["id"] for s in subjects}
        sel_name = st.selectbox("Select Subject", options=list(subject_map.keys()))
        sel_sub_id = subject_map[sel_name]

        # Check existing exam
        existing_exam = next((e for e in upcoming_exams if e["subject_id"] == sel_sub_id), None)
        curr_date = None
        if existing_exam:
            try:
                curr_date = datetime.strptime(existing_exam["exam_date"], "%Y-%m-%d").date()
            except ValueError:
                curr_date = None

        with st.form("exam_form"):
            col1, col2 = st.columns(2)
            with col1:
                exam_date = st.date_input("Examination Date *", value=curr_date or date.today(), min_value=date.today())
                priority = st.selectbox("Exam Priority", options=SUBJECT_PRIORITIES, index=0)
            with col2:
                target_score = st.number_input("Target Score / Percentage (Optional)", min_value=0.0, max_value=100.0, value=float(existing_exam.get("target_score") or 0.0) if existing_exam else 0.0, step=1.0)
                notes = st.text_input("Notes (Optional)", value=existing_exam.get("notes") or "", placeholder="e.g. Room 402, Covers Chapters 1-8")

            allow_past = st.checkbox("Allow past date (historical record)", value=False)
            submitted = st.form_submit_button("Save Examination Schedule", type="primary", use_container_width=True)
            if submitted:
                try:
                    res = exam_mgr.set_exam(
                        student_id=student_id,
                        subject_id=sel_sub_id,
                        exam_date_str=exam_date.isoformat(),
                        priority=priority,
                        target_score=target_score if target_score > 0 else None,
                        notes=notes if notes else None,
                        allow_past=allow_past
                    )
                    st.success(f"Examination schedule saved for {sel_name} ({res['exam_date']})!")
                    st.rerun()
                except ValidationError as ve:
                    st.error(str(ve))
                except Exception as e:
                    st.error(f"Error updating examination: {e}")
