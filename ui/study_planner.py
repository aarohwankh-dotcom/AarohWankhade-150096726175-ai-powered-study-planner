"""Personalized Study Planner UI interface for StudyPilot AI."""
import streamlit as st
from datetime import date, datetime
from core.scheduler import StudyScheduler
from core.student_manager import StudentManager
from core.subject_manager import SubjectManager
from core.topic_manager import TopicManager
from core.exam_manager import ExamManager
from core.ai_client import GeminiClient
from core.ai_recommendations import AIRecommendationService
from core.validators import ValidationError
import pandas as pd

def render_study_planner_page(student_id: int):
    scheduler = StudyScheduler()
    student_mgr = StudentManager()
    subject_mgr = SubjectManager()
    topic_mgr = TopicManager()
    exam_mgr = ExamManager()

    student = student_mgr.get_student(student_id)
    subjects = subject_mgr.get_subjects(student_id)
    topics = topic_mgr.get_all_topics_for_student(student_id)
    upcoming_exams = exam_mgr.get_upcoming_exams(student_id)
    weekly_avail = student_mgr.get_weekly_availability(student_id)
    active_plan = scheduler.get_active_plan(student_id)

    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <h1 style="font-size: 2rem; font-weight: 800; margin-bottom: 0.25rem;">
            📅 Personalized Study Planner
        </h1>
        <p style="color: #94a3b8; font-size: 1rem; margin: 0;">
            Deterministic, conflict-free study schedule tailored to your available hours, exam deadlines, and topic difficulties.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Action Banner: Generate / Regenerate
    with st.container():
        st.markdown("""
        <div class="sp-card" style="padding: 1.25rem; margin-bottom: 1.5rem; display: flex; align-items: center; justify-content: space-between;">
            <div>
                <h3 style="margin: 0; font-size: 1.2rem; color: #ffffff;">Intelligent Schedule Generator</h3>
                <p style="margin: 0.25rem 0 0 0; color: #94a3b8; font-size: 0.9rem;">
                    Re-computes time slots, balances daily cognitive load, and schedules revision before examinations.
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_act1, col_act2 = st.columns([2, 1])
        with col_act1:
            plan_name_input = st.text_input("Study Plan Name", value="Master Exam Prep Schedule", key="plan_name_in")
        with col_act2:
            st.markdown("<div style='height: 1.8rem;'></div>", unsafe_allow_html=True)
            if active_plan:
                # Require confirmation to regenerate
                confirm = st.checkbox("Confirm regeneration (archives previous active plan)", value=False, key="confirm_regen")
                gen_button = st.button("🔄 Regenerate Schedule", type="primary", use_container_width=True, disabled=not confirm)
            else:
                gen_button = st.button("⚡ Generate My Schedule", type="primary", use_container_width=True)

        if gen_button:
            try:
                new_plan = scheduler.generate_plan(
                    student_id=student_id,
                    plan_name=plan_name_input,
                    start_date=date.today()
                )
                st.success(f"Generated plan '{new_plan['name']}' with {len(new_plan['sessions'])} sessions!")
                st.rerun()
            except ValidationError as ve:
                st.error(f"Cannot generate plan: {str(ve)}")
            except Exception as e:
                st.error(f"Scheduling engine error: {str(e)}")

    if not active_plan:
        st.info("No study plan generated yet. Make sure you have added subjects, topics, and exam dates, then click 'Generate My Schedule' above.")
        return

    sessions = active_plan.get("sessions", [])
    warnings = active_plan.get("warnings", [])

    # D. Study Workload Metrics
    st.markdown("### 📈 Workload & Allocation Summary")
    total_avail_weekly = sum(a.get("available_hours", 0) for a in weekly_avail if a.get("is_available", 1))
    total_est_minutes = sum(t.get("estimated_duration", 60) for t in topics)
    total_est_hours = round(total_est_minutes / 60.0, 1)

    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-title">Curriculum Topics</div>
            <div class="metric-val">{active_plan.get('total_topics_count', 0)}</div>
            <div class="metric-sub">Total cataloged</div>
        </div>
        """, unsafe_allow_html=True)

    with m2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-title">Total Needed</div>
            <div class="metric-val">{total_est_hours}h</div>
            <div class="metric-sub">Estimated duration</div>
        </div>
        """, unsafe_allow_html=True)

    with m3:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-title">Weekly Avail</div>
            <div class="metric-val">{total_avail_weekly:.1f}h</div>
            <div class="metric-sub">Your configured hours</div>
        </div>
        """, unsafe_allow_html=True)

    with m4:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-title">Scheduled Hours</div>
            <div class="metric-val" style="color: #86efac;">{active_plan.get('total_scheduled_hours', 0)}h</div>
            <div class="metric-sub">{active_plan.get('scheduled_topics_count', 0)} topics fit</div>
        </div>
        """, unsafe_allow_html=True)

    with m5:
        unscheduled_cnt = active_plan.get("unscheduled_topics_count", 0)
        unsched_val_color = "#f87171" if unscheduled_cnt > 0 else "#ffffff"
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-title">Unscheduled</div>
            <div class="metric-val" style="color: {unsched_val_color};">{unscheduled_cnt}</div>
            <div class="metric-sub">Topics over limit</div>
        </div>
        """, unsafe_allow_html=True)

    # F. Scheduling Warnings Display
    if warnings:
        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
        for w in warnings:
            st.markdown(f"""
            <div class="warning-banner">
                <strong>⚠️ Schedule Alert:</strong> {w}
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    # Plan Views Tabs: Calendar, Daily Agenda, Table, AI Insights
    tab_cal, tab_agenda, tab_table, tab_ai = st.tabs([
        "🗓️ Weekly Timetable",
        "📋 Daily Study Plan",
        "📊 Raw Data & Export",
        "🧠 AI Strategic Recommendations"
    ])

    with tab_cal:
        st.markdown("### Weekly Calendar View")
        if not sessions:
            st.info("No study sessions scheduled.")
        else:
            # Group sessions by date
            sessions_by_date = {}
            for s in sessions:
                d_str = s["study_date"]
                sessions_by_date.setdefault(d_str, []).append(s)

            # Display date cards
            sorted_dates = sorted(sessions_by_date.keys())
            for d_str in sorted_dates:
                d_obj = datetime.strptime(d_str, "%Y-%m-%d").date()
                day_name = d_obj.strftime("%A, %d %B %Y")
                day_sessions = sessions_by_date[d_str]
                day_hours = round(sum(s["session_duration"] for s in day_sessions) / 60.0, 1)

                st.markdown(f"""
                <div style="background: rgba(15, 23, 42, 0.7); border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; padding: 1rem 1.25rem; margin-bottom: 1.25rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
                        <h4 style="margin: 0; color: #ffffff; font-size: 1.15rem;">📅 {day_name}</h4>
                        <span class="badge badge-type">{day_hours} hrs scheduled ({len(day_sessions)} sessions)</span>
                    </div>
                """, unsafe_allow_html=True)

                for s in day_sessions:
                    type_class = "revision" if "Revision" in s.get("session_type", "") else "normal"
                    st.markdown(f"""
                    <div class="timetable-session {type_class}" style="margin-bottom: 0.5rem;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span class="session-time">⏰ {s['start_time']} - {s['end_time']} ({s['session_duration']} min)</span>
                            <span class="badge badge-type">{s['session_type']}</span>
                        </div>
                        <div class="session-title">{s.get('topic_name') or s['subject_name']}</div>
                        <div class="session-meta">
                            Subject: <strong style="color: #e2e8f0;">{s['subject_name']}</strong> • Priority: {s.get('priority', 'Medium')}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("</div>", unsafe_allow_html=True)

    with tab_agenda:
        st.markdown("### Daily Study Plan Agenda")
        if not sessions:
            st.info("No study sessions scheduled.")
        else:
            dates = sorted(list({s["study_date"] for s in sessions}))
            selected_date = st.selectbox("Select Study Date", options=dates, format_func=lambda x: f"{datetime.strptime(x, '%Y-%m-%d').strftime('%A, %b %d, %Y')}")
            day_sessions = [s for s in sessions if s["study_date"] == selected_date]

            st.markdown(f"#### Agenda for {datetime.strptime(selected_date, '%Y-%m-%d').strftime('%A, %b %d, %Y')}")
            for idx, s in enumerate(day_sessions, 1):
                st.markdown(f"""
                <div class="sp-card sp-card-compact" style="margin-bottom: 0.75rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <span style="font-family: 'JetBrains Mono'; font-weight: 700; color: #a5b4fc;">Slot {idx}: {s['start_time']} - {s['end_time']}</span>
                            <h4 style="margin: 0.2rem 0; color: #ffffff;">{s.get('topic_name') or s['subject_name']}</h4>
                            <span style="font-size: 0.85rem; color: #94a3b8;">
                                Course: <strong>{s['subject_name']}</strong> • Duration: {s['session_duration']}m • Type: {s['session_type']}
                            </span>
                        </div>
                        <span class="badge badge-easy">{s.get('session_status', 'Scheduled')}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    with tab_table:
        st.markdown("### Raw Timetable Dataset")
        if sessions:
            df = pd.DataFrame(sessions)[["study_date", "start_time", "end_time", "subject_name", "topic_name", "session_duration", "session_type", "priority", "session_status"]]
            df.columns = ["Date", "Start", "End", "Subject", "Topic", "Duration (min)", "Session Type", "Priority", "Status"]
            st.dataframe(df, use_container_width=True)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Export Timetable to CSV",
                data=csv,
                file_name="StudyPilot_Timetable.csv",
                mime="text/csv",
                type="secondary"
            )
        else:
            st.info("No sessions available.")

    with tab_ai:
        st.markdown("### 🧠 AI Strategic Recommendations & Workload Insights")
        st.caption("Powered by Google Gemini (BYOK in session memory) with offline cognitive heuristic engine fallback.")

        # Check API key in session state
        api_key = st.session_state.get("gemini_api_key", None)
        gemini_client = GeminiClient(api_key=api_key)
        ai_service = AIRecommendationService(gemini_client=gemini_client)

        if not gemini_client.is_configured:
            st.info("💡 You are currently using the built-in Intelligent Heuristic Advisory Engine. To activate live Google Gemini API analysis, provide your API key in **Settings**.")

        if st.button("Generate Strategic Analysis", type="primary"):
            with st.spinner("Analyzing workload balance and pedagogical strategies..."):
                feedback = ai_service.generate_recommendations(
                    student_profile=student,
                    subjects=subjects,
                    topics=topics,
                    exams=upcoming_exams,
                    plan_summary=active_plan
                )
                st.session_state["ai_feedback"] = feedback

        feedback = st.session_state.get("ai_feedback")
        if feedback:
            st.markdown(f"""
            <div class="ai-recommendation-card" style="margin-bottom: 1.5rem;">
                <span class="ai-pill">StudyPilot Intelligence</span>
                <h3 style="margin: 0 0 0.5rem 0; color: #ffffff;">Executive Workload Evaluation</h3>
                <p style="color: #e0e7ff; font-size: 1.05rem; line-height: 1.5;">{feedback.summary}</p>
                <div style="margin-top: 1rem; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 0.75rem;">
                    <strong>Workload Intensity:</strong> <span class="badge badge-high">{feedback.workload_assessment.overall_intensity}</span>
                    <p style="color: #cbd5e1; font-size: 0.9rem; margin-top: 0.4rem;">{feedback.workload_assessment.summary}</p>
                    <p style="color: #cbd5e1; font-size: 0.9rem;"><strong>Revision Advice:</strong> {feedback.workload_assessment.revision_strategy}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

            col_ai1, col_ai2 = st.columns(2, gap="large")
            with col_ai1:
                st.markdown("#### 🎯 Priority Topic Action Plan")
                for item in feedback.topic_prioritizations:
                    st.markdown(f"""
                    <div class="sp-card sp-card-compact" style="margin-bottom: 0.75rem;">
                        <h4 style="margin: 0; color: #ffffff; font-size: 1rem;">{item.topic_name} <span style="color: #94a3b8; font-size: 0.8rem;">({item.subject_name})</span></h4>
                        <p style="color: #cbd5e1; font-size: 0.85rem; margin: 0.3rem 0;"><strong>Why Prioritized:</strong> {item.priority_reason}</p>
                        <p style="color: #86efac; font-size: 0.85rem; margin: 0;"><strong>Suggested Method:</strong> {item.suggested_approach}</p>
                    </div>
                    """, unsafe_allow_html=True)

            with col_ai2:
                st.markdown("#### 📚 Recommended Study Techniques")
                for strat in feedback.study_strategies:
                    st.markdown(f"""
                    <div class="sp-card sp-card-compact" style="margin-bottom: 0.75rem;">
                        <h4 style="margin: 0; color: #a5b4fc; font-size: 1rem;">💡 {strat.title}</h4>
                        <p style="color: #e2e8f0; font-size: 0.85rem; margin: 0.3rem 0;">{strat.description}</p>
                        <div style="background: rgba(99, 102, 241, 0.15); border-radius: 6px; padding: 0.4rem 0.6rem; font-size: 0.8rem; color: #c7d2fe;">
                            ⚡ <strong>Action:</strong> {strat.action_item}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            if feedback.timetable_improvements:
                st.markdown("#### ⚡ Suggested Timetable Enhancements")
                for imp in feedback.timetable_improvements:
                    st.markdown(f"- {imp}")
