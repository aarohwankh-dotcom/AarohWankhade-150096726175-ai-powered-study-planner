"""Subject management interface for StudyPilot AI."""
import streamlit as st
from datetime import date, datetime
from core.subject_manager import SubjectManager
from core.validators import ValidationError
from config import SUBJECT_PRIORITIES

def render_subjects_page(student_id: int):
    subject_mgr = SubjectManager()

    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <h1 style="font-size: 2rem; font-weight: 800; margin-bottom: 0.25rem;">
            📚 Subject Management
        </h1>
        <p style="color: #94a3b8; font-size: 1rem; margin: 0;">
            Configure your academic courses, upcoming exam dates, and preparation priorities.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Top Action Tabs: View Subjects vs Add New Subject
    tab_list, tab_add = st.tabs(["📋 All Subjects", "➕ Add New Subject"])

    with tab_add:
        st.markdown("### Add a New Course / Subject")
        with st.form("add_subject_form", clear_on_submit=True):
            col1, col2 = st.columns([2, 1])
            with col1:
                name = st.text_input("Subject Name *", placeholder="e.g. Mathematics, Advanced Physics")
                description = st.text_area("Description (Optional)", placeholder="Course notes, syllabus overview, or professor info", height=100)

            with col2:
                priority = st.selectbox("Priority Level", options=SUBJECT_PRIORITIES, index=1)
                exam_date_input = st.date_input("Examination Date (Optional)", value=None, min_value=date.today())
                allow_past = st.checkbox("Allow past exam date (historical record)", value=False)

            submitted = st.form_submit_button("Create Subject", use_container_width=True, type="primary")
            if submitted:
                try:
                    exam_str = exam_date_input.isoformat() if exam_date_input else None
                    sub = subject_mgr.add_subject(
                        student_id=student_id,
                        name=name,
                        priority=priority,
                        description=description,
                        exam_date=exam_str,
                        allow_past_exam=allow_past
                    )
                    st.success(f"Subject '{sub['name']}' added successfully!")
                    st.rerun()
                except ValidationError as ve:
                    st.error(str(ve))
                except Exception as e:
                    st.error(f"Error adding subject: {e}")

    with tab_list:
        subjects = subject_mgr.get_subjects(student_id)
        if not subjects:
            st.info("No subjects added yet. Switch to the '➕ Add New Subject' tab to add your first course.")
            return

        st.markdown(f"**Showing {len(subjects)} registered course(s)**")

        for sub in subjects:
            priority = sub.get("priority", "Medium")
            badge_class = "badge-high" if priority == "High" else ("badge-medium" if priority == "Medium" else "badge-low")

            with st.container():
                st.markdown(f"""
                <div class="sp-card" style="margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <div>
                            <h3 style="margin: 0; font-size: 1.25rem; color: #ffffff;">{sub['name']}</h3>
                            <p style="color: #94a3b8; font-size: 0.9rem; margin: 0.35rem 0 0.75rem 0;">
                                {sub['description'] or 'No description provided.'}
                            </p>
                        </div>
                        <span class="badge {badge_class}">{priority} Priority</span>
                    </div>
                    <div style="display: flex; gap: 1.5rem; font-size: 0.85rem; color: #cbd5e1; border-top: 1px solid rgba(255,255,255,0.06); padding-top: 0.75rem;">
                        <span>🗓️ Exam Date: <strong style="color: #a5b4fc;">{sub.get('exam_date') or 'Not set'}</strong></span>
                        <span>📚 Topics: <strong style="color: #a5b4fc;">{sub.get('total_topics', 0)}</strong></span>
                        <span>⏱️ Total Study: <strong style="color: #a5b4fc;">{round(sub.get('total_estimated_minutes', 0)/60.0, 1)} hrs</strong></span>
                        <span>🕒 Created: {sub.get('created_at', '')[:10]}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                col_edit, col_del = st.columns([1, 1])
                with col_edit:
                    with st.expander(f"✏️ Edit '{sub['name']}'"):
                        with st.form(f"edit_form_{sub['id']}"):
                            edit_name = st.text_input("Subject Name", value=sub['name'])
                            edit_desc = st.text_area("Description", value=sub.get('description') or "")
                            edit_priority = st.selectbox(
                                "Priority",
                                options=SUBJECT_PRIORITIES,
                                index=SUBJECT_PRIORITIES.index(sub.get('priority', 'Medium'))
                            )
                            current_exam = None
                            if sub.get('exam_date'):
                                try:
                                    current_exam = datetime.strptime(sub['exam_date'], "%Y-%m-%d").date()
                                except ValueError:
                                    current_exam = None

                            edit_exam_date = st.date_input("Exam Date", value=current_exam)
                            save_btn = st.form_submit_button("Save Changes", type="primary")
                            if save_btn:
                                try:
                                    exam_str = edit_exam_date.isoformat() if edit_exam_date else None
                                    subject_mgr.update_subject(
                                        subject_id=sub['id'],
                                        student_id=student_id,
                                        name=edit_name,
                                        priority=edit_priority,
                                        description=edit_desc,
                                        exam_date=exam_str,
                                        allow_past_exam=True
                                    )
                                    st.success("Subject updated successfully!")
                                    st.rerun()
                                except ValidationError as ve:
                                    st.error(str(ve))

                with col_del:
                    with st.expander(f"🗑️ Delete '{sub['name']}'"):
                        st.warning(f"Are you sure? This will delete all topics and exams associated with '{sub['name']}'.")
                        if st.button(f"Confirm Delete", key=f"del_{sub['id']}", type="secondary"):
                            subject_mgr.delete_subject(sub['id'], student_id)
                            st.success(f"Deleted subject '{sub['name']}'.")
                            st.rerun()
