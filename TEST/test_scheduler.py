"""Core scheduling algorithm and constraints tests."""
from datetime import date, datetime, timedelta
import pytest
from core.scheduler import StudyScheduler
from core.validators import ValidationError

def test_scheduling_without_overlaps(managers, sample_student):
    """Verifies that no two sessions overlap on any day."""
    s_id = sample_student["id"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]

    today = date.today()
    sub = sub_mgr.add_subject(s_id, "Biology", "High", exam_date=(today + timedelta(days=10)).isoformat())
    sub_id = sub["id"]

    for i in range(1, 6):
        topic_mgr.add_topic(s_id, sub_id, f"Bio Topic {i}", "Medium", 60)

    plan = scheduler.generate_plan(s_id, "Non-Overlapping Test Plan", start_date=today)
    sessions = plan["sessions"]
    assert len(sessions) > 0

    # Group by date and check sequential non-overlapping times
    by_date = {}
    for s in sessions:
        by_date.setdefault(s["study_date"], []).append(s)

    for d_str, day_sessions in by_date.items():
        sorted_day = sorted(day_sessions, key=lambda x: x["start_time"])
        for i in range(len(sorted_day) - 1):
            curr_end = datetime.strptime(sorted_day[i]["end_time"], "%H:%M").time()
            next_start = datetime.strptime(sorted_day[i+1]["start_time"], "%H:%M").time()
            assert curr_end <= next_start, f"Overlap detected on {d_str}: {sorted_day[i]} overlaps {sorted_day[i+1]}"

def test_respects_daily_available_hours_and_windows(managers, sample_student):
    """Verifies sessions strictly stay within daily hours and window start/end."""
    s_id = sample_student["id"]
    student_mgr = managers["student"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]

    # Configure Monday: 2.0 hours (from 10:00 to 14:00)
    student_mgr.set_day_availability(s_id, "Monday", True, "10:00", "14:00", 2.0, 10)

    today = date.today()
    # Find next Monday
    days_ahead = (0 - today.weekday()) % 7
    if days_ahead == 0:
        days_ahead = 7
    next_monday = today + timedelta(days=days_ahead)

    sub = sub_mgr.add_subject(s_id, "Robotics", "Medium", exam_date=(today + timedelta(days=20)).isoformat())
    topic_mgr.add_topic(s_id, sub["id"], "Sensors", "Medium", 60)
    topic_mgr.add_topic(s_id, sub["id"], "Actuators", "Medium", 60)
    topic_mgr.add_topic(s_id, sub["id"], "Control Loops", "Medium", 60)

    plan = scheduler.generate_plan(s_id, "Monday Limit Plan", start_date=today)
    sessions = plan["sessions"]

    monday_sessions = [s for s in sessions if s["study_date"] == next_monday.isoformat()]
    total_monday_minutes = sum(s["session_duration"] for s in monday_sessions)

    # Must not exceed 2.0 hours (120 minutes)
    assert total_monday_minutes <= 120

    # Must stay within 10:00 to 14:00 window
    for s in monday_sessions:
        t_start = datetime.strptime(s["start_time"], "%H:%M").time()
        t_end = datetime.strptime(s["end_time"], "%H:%M").time()
        assert t_start >= datetime.strptime("10:00", "%H:%M").time()
        assert t_end <= datetime.strptime("14:00", "%H:%M").time()

def test_respects_unavailable_days(managers, sample_student):
    """Verifies that no sessions are ever scheduled on unavailable days."""
    s_id = sample_student["id"]
    student_mgr = managers["student"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]

    # Mark Friday and Sunday as unavailable
    student_mgr.set_day_availability(s_id, "Friday", False, "09:00", "18:00", 0.0)
    student_mgr.set_day_availability(s_id, "Sunday", False, "09:00", "18:00", 0.0)

    today = date.today()
    sub = sub_mgr.add_subject(s_id, "Literature", "Low", exam_date=(today + timedelta(days=14)).isoformat())
    for i in range(1, 8):
        topic_mgr.add_topic(s_id, sub["id"], f"Novel Analysis {i}", "Easy", 45)

    plan = scheduler.generate_plan(s_id, "Unavailable Days Test", start_date=today)
    for s in plan["sessions"]:
        d_obj = datetime.strptime(s["study_date"], "%Y-%m-%d").date()
        weekday = d_obj.strftime("%A")
        assert weekday not in ["Friday", "Sunday"], f"Session scheduled on unavailable day: {weekday}"

def test_never_schedule_after_exam_date(managers, sample_student):
    """Verifies topic learning sessions are strictly scheduled before the exam date."""
    s_id = sample_student["id"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]

    today = date.today()
    exam_d = today + timedelta(days=3)
    sub = sub_mgr.add_subject(s_id, "Microeconomics", "High", exam_date=exam_d.isoformat())
    topic_mgr.add_topic(s_id, sub["id"], "Supply & Demand", "Medium", 60)

    plan = scheduler.generate_plan(s_id, "Exam Date Constraint Test", start_date=today)
    for s in plan["sessions"]:
        if s["subject_id"] == sub["id"]:
            s_date = datetime.strptime(s["study_date"], "%Y-%m-%d").date()
            assert s_date < exam_d, f"Session scheduled on or after exam date: {s_date} >= {exam_d}"

def test_exam_urgency_prioritization(managers, sample_student):
    """Subjects with closer examination dates should receive higher scheduling priority."""
    s_id = sample_student["id"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]

    today = date.today()
    # Subject A exam in 3 days
    sub_a = sub_mgr.add_subject(s_id, "Subject A (Urgent)", "Medium", exam_date=(today + timedelta(days=3)).isoformat())
    topic_mgr.add_topic(s_id, sub_a["id"], "Urgent Topic", "Medium", 60)

    # Subject B exam in 30 days
    sub_b = sub_mgr.add_subject(s_id, "Subject B (Far)", "Medium", exam_date=(today + timedelta(days=30)).isoformat())
    topic_mgr.add_topic(s_id, sub_b["id"], "Far Topic", "Medium", 60)

    plan = scheduler.generate_plan(s_id, "Urgency Test Plan", start_date=today)
    sessions = plan["sessions"]

    urgent_sessions = [s for s in sessions if s["subject_id"] == sub_a["id"]]
    far_sessions = [s for s in sessions if s["subject_id"] == sub_b["id"]]

    assert len(urgent_sessions) > 0
    # Urgent topic must be scheduled on or before the far topic
    assert urgent_sessions[0]["study_date"] <= far_sessions[0]["study_date"]

def test_insufficient_time_warning_and_unallocated_topics(managers, sample_student):
    """When workload exceeds capacity, incomplete topics are clearly identified rather than silently dropped."""
    s_id = sample_student["id"]
    student_mgr = managers["student"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]

    today = date.today()
    # Exam in 2 days, only 1 hour available per day = 2 hours max
    for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]:
        student_mgr.set_day_availability(s_id, day, True, "09:00", "18:00", 1.0)

    sub = sub_mgr.add_subject(s_id, "Massive Subject", "High", exam_date=(today + timedelta(days=2)).isoformat())
    # Add 10 topics of 60 mins each = 10 hours required, but only 2 hours available!
    for i in range(1, 11):
        topic_mgr.add_topic(s_id, sub["id"], f"Heavy Chapter {i}", "Hard", 60)

    plan = scheduler.generate_plan(s_id, "Overload Capacity Test", start_date=today)

    assert plan["unscheduled_topics_count"] > 0
    assert len(plan["unscheduled_topics"]) > 0
    assert len(plan["warnings"]) > 0
    assert any("Workload Exceeds Capacity" in w for w in plan["warnings"])

def test_plan_regeneration(managers, sample_student):
    """Regenerating a plan archives previous active plan and records new sessions without corruption."""
    s_id = sample_student["id"]
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    scheduler = managers["scheduler"]

    today = date.today()
    sub = sub_mgr.add_subject(s_id, "Art History", "Medium", exam_date=(today + timedelta(days=15)).isoformat())
    topic_mgr.add_topic(s_id, sub["id"], "Renaissance", "Medium", 60)

    plan1 = scheduler.generate_plan(s_id, "Plan 1", start_date=today)
    assert plan1["status"] == "Active"

    # Add another topic
    topic_mgr.add_topic(s_id, sub["id"], "Baroque", "Medium", 60)

    # Regenerate
    plan2 = scheduler.generate_plan(s_id, "Plan 2 (Regenerated)", start_date=today)
    assert plan2["status"] == "Active"
    assert plan2["plan_id"] != plan1["plan_id"]

    # Verify active plan in DB is plan2
    active = scheduler.get_active_plan(s_id)
    assert active["id"] == plan2["plan_id"]
    assert active["name"] == "Plan 2 (Regenerated)"
