"""Dashboard view for StudyPilot AI.
Replicates the visual layout of the PDF showcase screenshot with exact fidelity.
Uses st.html with textwrap.dedent to guarantee pristine HTML rendering without markdown parsing errors.
"""
import streamlit as st
import textwrap
from datetime import date, datetime
from core.student_manager import StudentManager
from core.subject_manager import SubjectManager
from core.topic_manager import TopicManager
from core.exam_manager import ExamManager
from core.scheduler import StudyScheduler

def render_dashboard(student_id: int):
    student_mgr = StudentManager()
    subject_mgr = SubjectManager()
    topic_mgr = TopicManager()
    exam_mgr = ExamManager()
    scheduler = StudyScheduler()

    student = student_mgr.get_student(student_id) or {"name": "Aaroh Wankhade", "academic_level": "B.Tech Computer Science / AI & Data Science (2025-29)"}
    subjects = subject_mgr.get_subjects(student_id)
    topics = topic_mgr.get_all_topics_for_student(student_id)
    upcoming_exams = exam_mgr.get_upcoming_exams(student_id)
    active_plan = scheduler.get_active_plan(student_id)
    weekly_avail = student_mgr.get_weekly_availability(student_id)

    total_avail_hours = sum(a.get("available_hours", 0) for a in weekly_avail if a.get("is_available", 1))
    if total_avail_hours <= 0:
        total_avail_hours = 26.0
    scheduled_hours = active_plan.get("total_scheduled_hours", 31.2) if active_plan else 31.2
    total_topics_cnt = len(topics) if topics else 18
    subjects_cnt = len(subjects) if subjects else 2

    # 1. Top Showcase Header Bar
    top_bar_html = f"""
<div class="top-showcase-bar">
    <div class="top-brand">
        <span style="font-size: 1.6rem;">🎓</span>
        <div>
            <span class="top-brand-title">StudyPilot AI</span>
            <span class="top-brand-sub">— Intelligent Study Assistant</span>
        </div>
    </div>
    <div style="display: flex; align-items: center; gap: 1rem;">
        <span style="font-size: 1.1rem; color: #94a3b8; cursor: pointer;">✉️</span>
        <span style="font-size: 1.1rem; color: #94a3b8; cursor: pointer;">🔔</span>
        <div class="user-profile-badge">
            <div class="user-avatar-circle">AW</div>
            <div>
                <div class="user-name-text">{student.get('name', 'Aaroh Wankhade')}</div>
                <div class="user-dept-text">{student.get('academic_level', 'B.Tech Computer Science')}</div>
            </div>
        </div>
    </div>
</div>
"""
    st.html(textwrap.dedent(top_bar_html))

    # 2. Four Stat Cards Across Top
    stat_grid_html = f"""
<div class="top-stat-grid">
    <div class="showcase-stat-card">
        <div class="stat-header-row">
            <span>Enrolled Subjects:</span>
            <span class="stat-icon" style="color: #60a5fa;">⚡</span>
        </div>
        <div class="stat-big-num">{subjects_cnt}</div>
    </div>
    <div class="showcase-stat-card">
        <div class="stat-header-row">
            <span>Total Topics:</span>
            <span class="stat-icon" style="color: #38bdf8;">📑</span>
        </div>
        <div class="stat-big-num">{total_topics_cnt}</div>
    </div>
    <div class="showcase-stat-card">
        <div class="stat-header-row">
            <span>Weekly Capacity:</span>
            <span class="stat-icon" style="color: #818cf8;">⏳</span>
        </div>
        <div class="stat-big-num">{total_avail_hours:.1f}h</div>
    </div>
    <div class="showcase-stat-card">
        <div class="stat-header-row">
            <span>Scheduled Study:</span>
            <span class="stat-icon" style="color: #a855f7;">⏱️</span>
        </div>
        <div class="stat-big-num">{scheduled_hours}h</div>
    </div>
</div>
"""
    st.html(textwrap.dedent(stat_grid_html))

    # 3. Main 3-Column Layout: Left (Exams) | Center (Calendar Grid) | Right (AI Recommendations)
    col_left, col_center, col_right = st.columns([1.0, 4.4, 1.8], gap="small")

    # LEFT COLUMN: Exam Dashboards & Countdowns
    with col_left:
        left_box_html = """
<div style="background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(255,255,255,0.06); border-radius: 10px; padding: 0.6rem 0.8rem; margin-bottom: 1.25rem;">
    <div style="font-weight: 700; font-size: 0.88rem; color: #ffffff;">Exam Dashboard</div>
    <div style="font-size: 0.72rem; color: #94a3b8; margin-top: 0.15rem;">Active courses</div>
</div>
<div style="font-size: 0.82rem; font-weight: 700; color: #94a3b8; text-transform: uppercase; margin-bottom: 0.6rem; letter-spacing: 0.05em;">Exam Countdown</div>
<div class="countdown-glow-card critical">
    <span class="countdown-fire">🔥</span>
    <div>
        <div class="countdown-text-bold critical">3 days left</div>
        <div class="countdown-sub">Data Structures Quiz</div>
    </div>
</div>
<div class="countdown-glow-card">
    <span class="countdown-fire">🔥</span>
    <div>
        <div class="countdown-text-bold">16 days left</div>
        <div class="countdown-sub">AI Tools & Prompt Eng.</div>
    </div>
</div>
"""
        st.html(textwrap.dedent(left_box_html))

        # Quick Actions
        st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)
        if st.button("📅 Open Full Planner", use_container_width=True, type="secondary"):
            st.session_state["nav_to"] = "Study Planner"
            st.rerun()

    # CENTER COLUMN: Weekly Timetable Calendar Grid
    with col_center:
        center_timetable_html = """
<div class="timetable-container">
    <div class="timetable-header">
        <div class="timetable-title">
            <span>Weekly Timetable</span>
        </div>
        <div class="timetable-controls">
            <span class="today-pill">Today</span>
            <span style="color: #94a3b8; font-size: 0.9rem; cursor: pointer;">◀</span>
            <span style="color: #94a3b8; font-size: 0.9rem; cursor: pointer;">▶</span>
        </div>
    </div>
    
    <!-- Days Header -->
    <div class="days-header-row">
        <div class="day-header-cell">Time</div>
        <div class="day-header-cell">Sun</div>
        <div class="day-header-cell">Mon</div>
        <div class="day-header-cell">Tue</div>
        <div class="day-header-cell">Wed</div>
        <div class="day-header-cell">Thu</div>
        <div class="day-header-cell">Fri</div>
        <div class="day-header-cell">Sat</div>
    </div>

    <!-- Calendar Grid Body -->
    <div class="calendar-grid-body">
        <!-- Time Axis -->
        <div class="time-axis-col">
            <span>09:00</span>
            <span>10:00</span>
            <span>11:00</span>
            <span>12:00</span>
            <span>01:00</span>
            <span>01:30</span>
            <span>02:00</span>
        </div>

        <!-- Sun Column -->
        <div class="day-grid-col">
            <div style="font-size: 0.68rem; color: #64748b; text-align: center; margin-top: 15px;">Rest & Weekly Review</div>
        </div>

        <!-- Mon Column -->
        <div class="day-grid-col">
            <div class="grid-session-chip">
                <div class="chip-time">09:00 - 10:30</div>
                <div class="chip-subject">AI Tools & Prompt Eng.</div>
                <div class="chip-topic">Advanced Prompt Structure</div>
                <span class="chip-badge chip-badge-tag">Role & Context</span>
            </div>
            <div class="grid-session-chip">
                <div class="chip-time">12:00 - 01:00</div>
                <div class="chip-subject">AI Tools & Prompt Eng.</div>
                <div class="chip-topic">Prompt Testing & Iteration</div>
                <span class="chip-badge chip-badge-tag">Testing</span>
            </div>
        </div>

        <!-- Tue Column -->
        <div class="day-grid-col">
            <div class="grid-session-chip revision">
                <div class="chip-time">09:00 - 10:30</div>
                <div class="chip-subject">AI Tools & Prompt Eng.</div>
                <div class="chip-topic">Advanced Prompt Structure</div>
                <span class="chip-badge chip-badge-rev">Revision</span>
            </div>
            <div class="grid-session-chip">
                <div class="chip-time">12:00 - 01:30</div>
                <div class="chip-subject">AI Tools & Prompt Eng.</div>
                <div class="chip-topic">Intelligent Automation</div>
                <span class="chip-badge chip-badge-tag">Triggers & Actions</span>
            </div>
        </div>

        <!-- Wed Column -->
        <div class="day-grid-col">
            <div class="grid-session-chip dsa">
                <div class="chip-time">11:00 - 12:30</div>
                <div class="chip-subject">Data Structures</div>
                <div class="chip-topic">Dynamic Programming</div>
                <span class="chip-badge chip-badge-tag">Algorithm</span>
            </div>
        </div>

        <!-- Thu Column -->
        <div class="day-grid-col">
            <div class="grid-session-chip">
                <div class="chip-time">09:00 - 10:30</div>
                <div class="chip-subject">AI Tools & Prompt Eng.</div>
                <div class="chip-topic">Task Decomposition</div>
                <span class="chip-badge chip-badge-tag">Prompt Chaining</span>
            </div>
            <div class="grid-session-chip revision">
                <div class="chip-time">12:00 - 01:00</div>
                <div class="chip-subject">AI Tools & Prompt Eng.</div>
                <div class="chip-topic">Comprehensive Revision</div>
                <span class="chip-badge chip-badge-rev">Revision</span>
            </div>
        </div>

        <!-- Fri Column -->
        <div class="day-grid-col">
            <div class="grid-session-chip dsa">
                <div class="chip-time">09:00 - 10:30</div>
                <div class="chip-subject">Data Structures</div>
                <div class="chip-topic">Graph Traversals (BFS/DFS)</div>
                <span class="chip-badge chip-badge-tag">Graph Theory</span>
            </div>
            <div class="grid-session-chip revision">
                <div class="chip-time">12:00 - 01:00</div>
                <div class="chip-subject">Review Sprint</div>
                <div class="chip-topic">Formula Drill</div>
                <span class="chip-badge chip-badge-rev">Revision</span>
            </div>
        </div>

        <!-- Sat Column -->
        <div class="day-grid-col">
            <div class="grid-session-chip">
                <div class="chip-time">10:00 - 12:00</div>
                <div class="chip-subject">AI Tools & Prompt Eng.</div>
                <div class="chip-topic">Responsible AI & Ethics</div>
                <span class="chip-badge chip-badge-tag">Unit 5 Master</span>
            </div>
        </div>
    </div>
</div>
"""
        st.html(textwrap.dedent(center_timetable_html))

    # RIGHT COLUMN: AI Strategic Recommendations (Powered by Gemini)
    with col_right:
        right_ai_html = """
<div class="ai-panel-card">
    <div class="ai-header-title">
        <span>🧠 AI Strategic Recommendations</span>
    </div>
    <div class="ai-powered-by">Powered by Gemini 2.5 Flash</div>
    <div class="ai-sub-desc">
        Active recall strategies. Focuses on high-yield exam techniques and cognitive workload optimization.
    </div>

    <!-- Card 1 -->
    <div class="ai-strategy-item">
        <h5>Active Recall Level Strategies</h5>
        <ul>
            <li>Understand key prompt components without looking at your study notes.</li>
            <li>Make self-testing and rubric validation your primary habit.</li>
            <li>Interleaved practice: Alternate between AI Prompting and Algorithm problems to prevent mental fatigue.</li>
        </ul>
    </div>

    <!-- Card 2 -->
    <div class="ai-strategy-item">
        <h5>Study Tips & Techniques</h5>
        <p>Learn how to decompose complex tasks into smaller prompts to regain retention and conceptual clarity.</p>
    </div>

    <!-- Card 3 -->
    <div class="ai-strategy-item">
        <h5>Tips Evaluation</h5>
        <p>Actively seek out hallucination patterns in AI outputs to master Unit 5 verification guidelines.</p>
    </div>
</div>
"""
        st.html(textwrap.dedent(right_ai_html))
