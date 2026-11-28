"""Subject, Topic, and Examination manager tests."""
from datetime import date, timedelta
import pytest
from core.validators import ValidationError
from config import DEFAULT_DIFFICULTY_DURATIONS

def test_subject_crud(managers, sample_student):
    sub_mgr = managers["subject"]
    s_id = sample_student["id"]
    future_exam = (date.today() + timedelta(days=25)).isoformat()

    # Add subject
    sub = sub_mgr.add_subject(
        student_id=s_id,
        name="Discrete Mathematics",
        priority="High",
        description="Combinatorics, Graph Theory",
        exam_date=future_exam
    )
    assert sub["name"] == "Discrete Mathematics"
    assert sub["priority"] == "High"
    assert sub["exam_date"] == future_exam

    # Edit subject
    updated = sub_mgr.update_subject(
        subject_id=sub["id"],
        student_id=s_id,
        name="Advanced Discrete Mathematics",
        priority="Medium",
        description="Updated description",
        exam_date=future_exam
    )
    assert updated["name"] == "Advanced Discrete Mathematics"
    assert updated["priority"] == "Medium"

    # Delete subject
    deleted = sub_mgr.delete_subject(sub["id"], s_id)
    assert deleted is True
    assert sub_mgr.get_subject(sub["id"]) is None

def test_topic_difficulty_defaults_and_crud(managers, sample_student):
    sub_mgr = managers["subject"]
    topic_mgr = managers["topic"]
    s_id = sample_student["id"]

    sub = sub_mgr.add_subject(s_id, "Physics", "Medium")
    sub_id = sub["id"]

    # 1. Topic with explicit duration
    t1 = topic_mgr.add_topic(s_id, sub_id, "Thermodynamics", "Hard", 100)
    assert t1["estimated_duration"] == 100
    assert t1["difficulty"] == "Hard"

    # 2. Topic without duration -> should automatically use difficulty default (Hard: 90m, Easy: 45m, Very Hard: 120m)
    t2 = topic_mgr.add_topic(s_id, sub_id, "Optics", "Easy", estimated_duration=None)
    assert t2["estimated_duration"] == DEFAULT_DIFFICULTY_DURATIONS["Easy"]

    t3 = topic_mgr.add_topic(s_id, sub_id, "Quantum Mechanics", "Very Hard", estimated_duration=0)
    assert t3["estimated_duration"] == DEFAULT_DIFFICULTY_DURATIONS["Very Hard"]

    # Update topic
    up_t = topic_mgr.update_topic(t1["id"], s_id, "Statistical Thermodynamics", "Very Hard", 110, "Updated", "In Progress")
    assert up_t["name"] == "Statistical Thermodynamics"
    assert up_t["completion_status"] == "In Progress"

    # Delete topic
    del_res = topic_mgr.delete_topic(t2["id"], s_id)
    assert del_res is True
    assert topic_mgr.get_topic(t2["id"]) is None

def test_exam_countdown_and_urgency(managers, sample_student):
    sub_mgr = managers["subject"]
    exam_mgr = managers["exam"]
    s_id = sample_student["id"]
    today = date.today()

    sub1 = sub_mgr.add_subject(s_id, "Data Structures", "High")
    sub2 = sub_mgr.add_subject(s_id, "Operating Systems", "Medium")

    # Exam 1 in 2 days -> Critical
    exam_mgr.set_exam(s_id, sub1["id"], (today + timedelta(days=2)).isoformat(), priority="High")
    # Exam 2 in 10 days -> Medium
    exam_mgr.set_exam(s_id, sub2["id"], (today + timedelta(days=10)).isoformat(), priority="Medium")

    upcoming = exam_mgr.get_upcoming_exams(s_id, reference_date=today)
    assert len(upcoming) == 2

    by_sub = {u["subject_name"]: u for u in upcoming}
    assert by_sub["Data Structures"]["days_remaining"] == 2
    assert by_sub["Data Structures"]["urgency"] == "Critical"

    assert by_sub["Operating Systems"]["days_remaining"] == 10
    assert by_sub["Operating Systems"]["urgency"] == "Medium"
