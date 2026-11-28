"""Realistic End-to-End Scenarios for StudyPilot AI (Series 1).
Includes five comprehensive end-to-end integration workflows.
"""
from datetime import date, timedelta
import pytest
from core.scheduler import StudyScheduler
from core.ai_recommendations import AIRecommendationService

def test_e2e_scenario_1_engineering_student_balanced(managers):
    """Scenario 1: Computer Science / Engineering student preparing for 3 courses over 2 weeks."""
    student_mgr = managers["student"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]
    today = date.today()

    # Step 1: Create profile
    student = student_mgr.get_or_create_default_student("Marcus Vance", "Computer Science Year 3")
    s_id = student["id"]

    # Step 2: Configure weekly availability (3h weekdays, 5h weekends)
    for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]:
        student_mgr.set_day_availability(s_id, day, True, "09:00", "18:00", 3.0)
    for day in ["Saturday", "Sunday"]:
        student_mgr.set_day_availability(s_id, day, True, "10:00", "18:00", 5.0)

    # Step 3: Add subjects with exams
    sub1 = sub_mgr.add_subject(s_id, "Algorithms", "High", exam_date=(today + timedelta(days=12)).isoformat())
    sub2 = sub_mgr.add_subject(s_id, "Computer Networks", "Medium", exam_date=(today + timedelta(days=16)).isoformat())
    sub3 = sub_mgr.add_subject(s_id, "Database Systems", "Low", exam_date=(today + timedelta(days=20)).isoformat())

    # Step 4: Add diverse topics
    topic_mgr.add_topic(s_id, sub1["id"], "Dynamic Programming", "Very Hard", 90)
    topic_mgr.add_topic(s_id, sub1["id"], "Graph Algorithms", "Hard", 90)
    topic_mgr.add_topic(s_id, sub2["id"], "TCP/IP Stack", "Medium", 60)
    topic_mgr.add_topic(s_id, sub2["id"], "Routing Protocols", "Medium", 60)
    topic_mgr.add_topic(s_id, sub3["id"], "SQL Indexing & Normalization", "Medium", 60)

    # Step 5: Generate schedule
    plan = scheduler.generate_plan(s_id, "CS Finals Schedule", start_date=today)

    assert plan["status"] == "Active"
    assert plan["scheduled_topics_count"] == 5
    assert plan["unscheduled_topics_count"] == 0
    assert len(plan["sessions"]) >= 5
    # Check that revision sessions were allocated
    revision_sessions = [s for s in plan["sessions"] if s["session_type"] == "Revision"]
    assert len(revision_sessions) > 0

def test_e2e_scenario_2_overloaded_workload_insufficient_time(managers):
    """Scenario 2: Heavy curriculum with approaching exam and insufficient hours, verifying warnings and unallocated tracking."""
    student_mgr = managers["student"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]
    today = date.today()

    student = student_mgr.get_or_create_default_student("Maya Lin", "Pre-Med Year 2")
    s_id = student["id"]

    # Student has only 1 hour available per day
    for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]:
        student_mgr.set_day_availability(s_id, day, True, "18:00", "20:00", 1.0)

    # Exam in 3 days -> Max 3 hours available
    sub = sub_mgr.add_subject(s_id, "Human Anatomy", "High", exam_date=(today + timedelta(days=3)).isoformat())

    # Add 8 topics of 90 minutes each = 12 hours required
    for i in range(1, 9):
        topic_mgr.add_topic(s_id, sub["id"], f"Organ System Chapter {i}", "Hard", 90)

    plan = scheduler.generate_plan(s_id, "Tight Schedule", start_date=today)

    # Must detect overload and warn
    assert plan["unscheduled_topics_count"] > 0
    assert len(plan["warnings"]) > 0
    assert any("Workload Exceeds Capacity" in w for w in plan["warnings"])
    assert plan["scheduled_topics_count"] < 8

def test_e2e_scenario_3_pre_exam_revision_sprint(managers):
    """Scenario 3: Exam is 4 days away; verify revision allocation prior to examination."""
    student_mgr = managers["student"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]
    today = date.today()

    student = student_mgr.get_or_create_default_student("Ethan Ray", "Law Year 1")
    s_id = student["id"]

    for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]:
        student_mgr.set_day_availability(s_id, day, True, "09:00", "18:00", 4.0)

    exam_date = today + timedelta(days=4)
    sub = sub_mgr.add_subject(s_id, "Constitutional Law", "High", exam_date=exam_date.isoformat())
    topic_mgr.add_topic(s_id, sub["id"], "First Amendment Jurisprudence", "Medium", 60)
    topic_mgr.add_topic(s_id, sub["id"], "Due Process Clauses", "Hard", 90)

    plan = scheduler.generate_plan(s_id, "Sprint Plan", start_date=today)
    sessions = plan["sessions"]

    # Check for Revision session
    rev_sessions = [s for s in sessions if s["session_type"] == "Revision"]
    assert len(rev_sessions) > 0
    # Revision must occur before the exam date
    for r in rev_sessions:
        r_date = date.fromisoformat(r["study_date"])
        assert r_date < exam_date

def test_e2e_scenario_4_irregular_availability_weekend_only(managers):
    """Scenario 4: Working professional student: unavailable on weekdays, studies only on Saturdays and Sundays."""
    student_mgr = managers["student"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]
    today = date.today()

    student = student_mgr.get_or_create_default_student("Clara Oswald", "Data Analytics Part-Time")
    s_id = student["id"]

    # Set Monday - Friday unavailable
    for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]:
        student_mgr.set_day_availability(s_id, day, False, "09:00", "18:00", 0.0)
    # Set Sat and Sun available 6 hours
    student_mgr.set_day_availability(s_id, "Saturday", True, "09:00", "18:00", 6.0)
    student_mgr.set_day_availability(s_id, "Sunday", True, "09:00", "18:00", 6.0)

    sub = sub_mgr.add_subject(s_id, "Machine Learning", "High", exam_date=(today + timedelta(days=14)).isoformat())
    for i in range(1, 5):
        topic_mgr.add_topic(s_id, sub["id"], f"ML Module {i}", "Medium", 60)

    plan = scheduler.generate_plan(s_id, "Weekend Only Plan", start_date=today)

    for s in plan["sessions"]:
        s_date = date.fromisoformat(s["study_date"])
        weekday = s_date.strftime("%A")
        assert weekday in ["Saturday", "Sunday"], f"Session mistakenly scheduled on weekday: {weekday}"

def test_e2e_scenario_5_schedule_modification_and_regeneration(managers):
    """Scenario 5: Dynamic changes: student adds an urgent subject, regenerates schedule, and verifies priority shift."""
    student_mgr = managers["student"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]
    today = date.today()

    student = student_mgr.get_or_create_default_student("Zack Taylor", "General Studies")
    s_id = student["id"]

    for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]:
        student_mgr.set_day_availability(s_id, day, True, "09:00", "18:00", 3.0)

    # Initial Subject 1 with exam in 20 days
    sub1 = sub_mgr.add_subject(s_id, "World History", "Medium", exam_date=(today + timedelta(days=20)).isoformat())
    topic_mgr.add_topic(s_id, sub1["id"], "Ancient Civilizations", "Easy", 45)

    # Generate Plan A
    plan_a = scheduler.generate_plan(s_id, "Initial Plan A", start_date=today)
    assert plan_a["status"] == "Active"

    # Sudden change: Add Urgent Subject 2 with exam in 3 days!
    sub2 = sub_mgr.add_subject(s_id, "Calculus Midterm", "High", exam_date=(today + timedelta(days=3)).isoformat())
    topic_mgr.add_topic(s_id, sub2["id"], "Limits & Continuity", "Hard", 90)

    # Regenerate Plan B
    plan_b = scheduler.generate_plan(s_id, "Updated Plan B", start_date=today)
    assert plan_b["status"] == "Active"
    assert plan_b["plan_id"] != plan_a["plan_id"]

    # Verify that Calculus Midterm is prioritized to the very first study day
    first_session = plan_b["sessions"][0]
    assert first_session["subject_name"] == "Calculus Midterm"
