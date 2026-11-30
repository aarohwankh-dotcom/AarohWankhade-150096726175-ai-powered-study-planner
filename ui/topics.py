"""Topic management interface for StudyPilot AI."""
import streamlit as st
from core.subject_manager import SubjectManager
from core.topic_manager import TopicManager
from core.validators import ValidationError
from config import DIFFICULTY_LEVELS, DEFAULT_DIFFICULTY_DURATIONS

def render_topics_page(student_id: int):
    subject_mgr = SubjectManager()
    topic_mgr = TopicManager()

    subjects = subject_mgr.get_subjects(student_id)

    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <h1 style="font-size: 2rem; font-weight: 800; margin-bottom: 0.25rem;">
            📖 Topic Management
        </h1>
        <p style="color: #94a3b8; font-size: 1rem; margin: 0;">
            Add and organize curriculum topics, set difficulty ratings, and calibrate estimated study durations.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not subjects:
        st.warning("⚠️ You need to add at least one subject before creating topics.")
        return

    tab_list, tab_add = st.tabs(["📋 View & Filter Topics", "➕ Add New Topic"])

    with tab_add:
        st.markdown("### Add a Topic under a Subject")
        subject_options = {s["name"]: s["id"] for s in subjects}
        selected_sub_name = st.selectbox("Select Subject *", options=list(subject_options.keys()))
        selected_sub_id = subject_options[selected_sub_name]

        with st.form("add_topic_form", clear_on_submit=True):
            col1, col2 = st.columns([2, 1])
            with col1:
                topic_name = st.text_input("Topic Name *", placeholder="e.g. Integral Calculus, Electromagnetic Induction")
                description = st.text_area("Topic Summary / Key Formulas (Optional)", placeholder="Notes or sub-chapters", height=100)

            with col2:
                difficulty = st.selectbox("Difficulty Level *", options=DIFFICULTY_LEVELS, index=1)
                default_mins = DEFAULT_DIFFICULTY_DURATIONS.get(difficulty, 60)
                duration = st.number_input(
                    "Estimated Duration (minutes) *",
                    min_value=15,
                    max_value=600,
                    value=default_mins,
                    step=15,
                    help="Default suggested automatically based on selected difficulty."
                )
                status = st.selectbox("Completion Status", options=["Pending", "In Progress", "Completed", "Skipped"], index=0)

            submitted = st.form_submit_button("Add Topic", type="primary", use_container_width=True)
            if submitted:
                try:
                    topic = topic_mgr.add_topic(
                        student_id=student_id,
                        subject_id=selected_sub_id,
                        name=topic_name,
                        difficulty=difficulty,
                        estimated_duration=int(duration),
                        description=description,
                        completion_status=status
                    )
                    st.success(f"Topic '{topic['name']}' added to {selected_sub_name} successfully!")
                    st.rerun()
                except ValidationError as ve:
                    st.error(str(ve))
                except Exception as e:
                    st.error(f"Error adding topic: {e}")

    with tab_list:
        # Filter dropdown
        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            filter_sub = st.selectbox(
                "Filter by Subject",
                options=["All Subjects"] + [s["name"] for s in subjects]
            )
        with col_f2:
            filter_diff = st.selectbox(
                "Filter by Difficulty",
                options=["All Difficulties"] + DIFFICULTY_LEVELS
            )

        if filter_sub == "All Subjects":
            topics = topic_mgr.get_all_topics_for_student(student_id)
        else:
            sub_id = [s["id"] for s in subjects if s["name"] == filter_sub][0]
            topics = topic_mgr.get_topics_for_subject(sub_id)

        if filter_diff != "All Difficulties":
            topics = [t for t in topics if t.get("difficulty") == filter_diff]

        if not topics:
            st.info("No topics found matching your filter criteria. Add your first topic in the '➕ Add New Topic' tab.")
            return

        st.markdown(f"**Found {len(topics)} topic(s)**")

        for t in topics:
            diff = t.get("difficulty", "Medium")
            diff_badge = f"badge-{diff.lower().replace(' ', '-')}"
            desc_part = f" • {t['description']}" if t.get('description') else ""

            topic_html = (
                f'<div class="sp-card sp-card-compact" style="margin-bottom: 0.8rem;">'
                f'<div style="display: flex; justify-content: space-between; align-items: flex-start;">'
                f'<div>'
                f'<div style="display: flex; align-items: center; gap: 0.6rem;">'
                f'<h4 style="margin: 0; color: #ffffff; font-size: 1.1rem;">{t["name"]}</h4>'
                f'<span class="badge {diff_badge}">{diff}</span>'
                f'<span class="badge badge-low">{t.get("completion_status", "Pending")}</span>'
                f'</div>'
                f'<p style="color: #94a3b8; font-size: 0.85rem; margin: 0.35rem 0 0 0;">'
                f'Subject: <strong style="color: #e2e8f0;">{t.get("subject_name", "")}</strong> • '
                f'Duration: <strong style="color: #a5b4fc;">{t["estimated_duration"]} mins</strong> ({round(t["estimated_duration"]/60.0, 1)}h)'
                f'{desc_part}'
                f'</p>'
                f'</div>'
                f'</div>'
                f'</div>'
            )
            st.markdown(topic_html, unsafe_allow_html=True)

            col_t_edit, col_t_del = st.columns([1, 1])
            with col_t_edit:
                with st.expander(f"✏️ Edit '{t['name']}'"):
                    with st.form(f"edit_topic_{t['id']}"):
                        e_name = st.text_input("Topic Name", value=t['name'])
                        e_diff = st.selectbox("Difficulty", options=DIFFICULTY_LEVELS, index=DIFFICULTY_LEVELS.index(t.get('difficulty', 'Medium')))
                        e_dur = st.number_input("Estimated Minutes", min_value=15, max_value=600, value=int(t['estimated_duration']), step=15)
                        e_status = st.selectbox("Status", options=["Pending", "In Progress", "Completed", "Skipped"], index=["Pending", "In Progress", "Completed", "Skipped"].index(t.get('completion_status', 'Pending')))
                        e_desc = st.text_area("Description", value=t.get('description') or "")
                        if st.form_submit_button("Update Topic", type="primary"):
                            try:
                                topic_mgr.update_topic(
                                    topic_id=t['id'],
                                    student_id=student_id,
                                    name=e_name,
                                    difficulty=e_diff,
                                    estimated_duration=int(e_dur),
                                    description=e_desc,
                                    completion_status=e_status
                                )
                                st.success("Topic updated!")
                                st.rerun()
                            except ValidationError as ve:
                                st.error(str(ve))

            with col_t_del:
                with st.expander(f"🗑️ Delete '{t['name']}'"):
                    if st.button("Confirm Delete Topic", key=f"del_topic_{t['id']}"):
                        topic_mgr.delete_topic(t['id'], student_id)
                        st.success("Topic removed.")
                        st.rerun()
