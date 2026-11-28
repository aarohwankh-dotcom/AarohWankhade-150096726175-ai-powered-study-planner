"""Student profile, preferences, and availability management tests."""
import pytest
from core.validators import ValidationError
from config import DAYS_OF_WEEK

def test_student_profile_creation_and_update(managers):
    student_mgr = managers["student"]
    student = student_mgr.get_or_create_default_student("Taylor", "Undergraduate Year 1")
    assert student["name"] == "Taylor"
    assert student["academic_level"] == "Undergraduate Year 1"

    updated = student_mgr.update_student(student["id"], "Taylor Swift", "Postgraduate")
    assert updated["name"] == "Taylor Swift"
    assert updated["academic_level"] == "Postgraduate"

def test_student_preferences_update(managers, sample_student):
    student_mgr = managers["student"]
    s_id = sample_student["id"]

    prefs = student_mgr.get_preferences(s_id)
    assert prefs["daily_available_hours"] == 3.0

    updated = student_mgr.update_preferences(
        student_id=s_id,
        preferred_start_time="08:30",
        preferred_end_time="17:30",
        daily_available_hours=4.5,
        preferred_study_days=["Monday", "Wednesday", "Friday"],
        break_duration=15,
        long_break_duration=25,
        max_continuous_minutes=90,
        revision_ratio=0.25
    )
    assert updated["preferred_start_time"] == "08:30"
    assert updated["daily_available_hours"] == 4.5
    assert updated["break_duration"] == 15
    assert updated["revision_ratio"] == 0.25

def test_weekly_availability_customization(managers, sample_student):
    student_mgr = managers["student"]
    s_id = sample_student["id"]

    # Configure Monday: 3 hours, Tuesday: 2 hours, Saturday: 5 hours, Sunday: Unavailable
    student_mgr.set_day_availability(s_id, "Monday", True, "09:00", "18:00", 3.0, 10)
    student_mgr.set_day_availability(s_id, "Tuesday", True, "10:00", "16:00", 2.0, 10)
    student_mgr.set_day_availability(s_id, "Saturday", True, "08:00", "18:00", 5.0, 15)
    student_mgr.set_day_availability(s_id, "Sunday", False, "09:00", "18:00", 0.0, 10)

    weekly = student_mgr.get_weekly_availability(s_id)
    by_day = {w["day_of_week"]: w for w in weekly}

    assert by_day["Monday"]["available_hours"] == 3.0
    assert by_day["Monday"]["is_available"] == 1

    assert by_day["Tuesday"]["available_hours"] == 2.0
    assert by_day["Tuesday"]["start_time"] == "10:00"

    assert by_day["Saturday"]["available_hours"] == 5.0

    assert by_day["Sunday"]["is_available"] == 0
