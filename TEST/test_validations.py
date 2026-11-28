"""Input validation and constraints tests."""
from datetime import date, timedelta
import pytest
from core.validators import (
    validate_student_profile,
    validate_subject,
    validate_exam_date,
    validate_topic,
    validate_availability_entry,
    validate_scheduler_inputs,
    ValidationError
)

def test_validate_student_profile():
    with pytest.raises(ValidationError, match="cannot be empty"):
        validate_student_profile("", "Year 1")
    with pytest.raises(ValidationError, match="cannot be empty"):
        validate_student_profile("Alice", "")
    # Valid
    validate_student_profile("Alice Smith", "Year 2")

def test_validate_subject():
    with pytest.raises(ValidationError, match="cannot be empty"):
        validate_subject("  ", "High")
    with pytest.raises(ValidationError, match="Invalid priority"):
        validate_subject("History", "Urgent")
    with pytest.raises(ValidationError, match="already exists"):
        validate_subject("Math", "High", existing_names=["math", "physics"])
    # Valid
    validate_subject("Biology", "Medium", existing_names=["math"])

def test_validate_exam_date():
    today = date.today()
    past_date = (today - timedelta(days=5)).isoformat()
    future_date = (today + timedelta(days=20)).isoformat()

    # Past date rejected by default
    with pytest.raises(ValidationError, match="cannot be in the past"):
        validate_exam_date(past_date, allow_past=False)

    # Past date accepted if explicitly allowed
    parsed_past = validate_exam_date(past_date, allow_past=True)
    assert parsed_past.isoformat() == past_date

    # Future date valid
    parsed_future = validate_exam_date(future_date)
    assert parsed_future.isoformat() == future_date

    # Malformed format
    with pytest.raises(ValidationError, match="Invalid date format"):
        validate_exam_date("15-12-2026")

def test_validate_topic():
    with pytest.raises(ValidationError, match="cannot be empty"):
        validate_topic("", "Medium", 60)
    with pytest.raises(ValidationError, match="Invalid difficulty"):
        validate_topic("Calculus", "Extreme", 60)
    with pytest.raises(ValidationError, match="must be a positive integer"):
        validate_topic("Calculus", "Hard", -15)
    with pytest.raises(ValidationError, match="cannot exceed 600 minutes"):
        validate_topic("Calculus", "Hard", 720)
    with pytest.raises(ValidationError, match="already exists"):
        validate_topic("Algebra", "Easy", 45, existing_topic_names=["algebra"])
    # Valid
    validate_topic("Matrices", "Easy", 45, existing_topic_names=["algebra"])

def test_validate_availability():
    with pytest.raises(ValidationError, match="Invalid day of week"):
        validate_availability_entry("Funday", "09:00", "18:00", 3.0)
    with pytest.raises(ValidationError, match="must be earlier than end time"):
        validate_availability_entry("Monday", "18:00", "09:00", 3.0)
    with pytest.raises(ValidationError, match="cannot exceed the time window"):
        validate_availability_entry("Monday", "09:00", "12:00", 5.0)
    with pytest.raises(ValidationError, match="must be greater than 0"):
        validate_availability_entry("Monday", "09:00", "18:00", 0.0)
    # Valid
    validate_availability_entry("Monday", "09:00", "18:00", 4.0)

def test_validate_scheduler_inputs():
    with pytest.raises(ValidationError, match="Student ID is required"):
        validate_scheduler_inputs(0, [{"name": "A"}], [{"name": "T"}], [{"is_available": 1, "available_hours": 3}])
    with pytest.raises(ValidationError, match="No subjects added"):
        validate_scheduler_inputs(1, [], [{"name": "T"}], [{"is_available": 1, "available_hours": 3}])
    with pytest.raises(ValidationError, match="No topics added"):
        validate_scheduler_inputs(1, [{"name": "A"}], [], [{"is_available": 1, "available_hours": 3}])
    with pytest.raises(ValidationError, match="No study availability"):
        validate_scheduler_inputs(1, [{"name": "A"}], [{"name": "T"}], [{"is_available": 0, "available_hours": 0}])
