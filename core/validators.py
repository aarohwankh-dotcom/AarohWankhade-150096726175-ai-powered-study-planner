"""Input validation and sanitization utilities for StudyPilot AI."""
from datetime import date, datetime
from typing import Dict, Any, List, Optional, Tuple

class ValidationError(Exception):
    """Raised when user input violates validation constraints."""
    pass

def validate_student_profile(name: str, academic_level: str) -> None:
    """Validates student profile fields."""
    if not name or not name.strip():
        raise ValidationError("Student name cannot be empty.")
    if len(name.strip()) > 100:
        raise ValidationError("Student name must be 100 characters or fewer.")
    if not academic_level or not academic_level.strip():
        raise ValidationError("Academic level cannot be empty.")

def validate_subject(name: str, priority: str, existing_names: Optional[List[str]] = None) -> None:
    """Validates subject name and priority."""
    if not name or not name.strip():
        raise ValidationError("Subject name cannot be empty.")
    clean_name = name.strip()
    if len(clean_name) > 100:
        raise ValidationError("Subject name must be 100 characters or fewer.")
    if priority not in ["High", "Medium", "Low"]:
        raise ValidationError(f"Invalid priority '{priority}'. Must be High, Medium, or Low.")
    if existing_names:
        lowered = [n.lower() for n in existing_names]
        if clean_name.lower() in lowered:
            raise ValidationError(f"Subject '{clean_name}' already exists.")

def validate_exam_date(exam_date_str: str, allow_past: bool = False, reference_date: Optional[date] = None) -> date:
    """Validates exam date format and ensures it is in the future unless explicitly allowed."""
    if not exam_date_str or not exam_date_str.strip():
        raise ValidationError("Examination date is required.")
    try:
        parsed_date = datetime.strptime(exam_date_str.strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(f"Invalid date format '{exam_date_str}'. Expected YYYY-MM-DD.")
    
    today = reference_date or date.today()
    if not allow_past and parsed_date < today:
        raise ValidationError(
            f"Examination date '{parsed_date}' cannot be in the past. (Current date: {today})"
        )
    return parsed_date

def validate_topic(
    name: str,
    difficulty: str,
    estimated_duration: int,
    existing_topic_names: Optional[List[str]] = None
) -> None:
    """Validates topic details."""
    if not name or not name.strip():
        raise ValidationError("Topic name cannot be empty.")
    clean_name = name.strip()
    if len(clean_name) > 150:
        raise ValidationError("Topic name must be 150 characters or fewer.")
    valid_difficulties = ["Easy", "Medium", "Hard", "Very Hard"]
    if difficulty not in valid_difficulties:
        raise ValidationError(
            f"Invalid difficulty '{difficulty}'. Must be one of: {', '.join(valid_difficulties)}."
        )
    if estimated_duration <= 0:
        raise ValidationError("Estimated duration must be a positive integer in minutes.")
    if estimated_duration > 600:
        raise ValidationError("Estimated duration cannot exceed 600 minutes (10 hours) for a single topic.")
    if existing_topic_names:
        lowered = [t.lower() for t in existing_topic_names]
        if clean_name.lower() in lowered:
            raise ValidationError(f"Topic '{clean_name}' already exists in this subject.")

def validate_availability_entry(
    day_of_week: str,
    start_time_str: str,
    end_time_str: str,
    available_hours: float,
    is_available: bool = True
) -> None:
    """Validates availability parameters for a weekday."""
    valid_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    if day_of_week not in valid_days:
        raise ValidationError(f"Invalid day of week '{day_of_week}'.")
    if not is_available:
        return
    if available_hours <= 0:
        raise ValidationError(f"Available hours for {day_of_week} must be greater than 0.")
    if available_hours > 24:
        raise ValidationError(f"Available hours for {day_of_week} cannot exceed 24 hours.")
    
    try:
        t_start = datetime.strptime(start_time_str, "%H:%M").time()
        t_end = datetime.strptime(end_time_str, "%H:%M").time()
    except ValueError:
        raise ValidationError(f"Invalid time format for {day_of_week}. Expected HH:MM.")
    
    if t_start >= t_end:
        raise ValidationError(
            f"For {day_of_week}, start time ({start_time_str}) must be earlier than end time ({end_time_str})."
        )
    
    # Check that available_hours does not exceed the window duration
    window_hours = (datetime.combine(date.today(), t_end) - datetime.combine(date.today(), t_start)).total_seconds() / 3600.0
    if available_hours > window_hours + 0.01:
        raise ValidationError(
            f"Available study hours ({available_hours}h) cannot exceed the time window between {start_time_str} and {end_time_str} ({window_hours:.1f}h)."
        )

def validate_scheduler_inputs(
    student_id: int,
    subjects: List[Dict[str, Any]],
    topics: List[Dict[str, Any]],
    availabilities: List[Dict[str, Any]]
) -> None:
    """Validates that sufficient data exists to generate a schedule."""
    if not student_id:
        raise ValidationError("Student ID is required.")
    if not subjects:
        raise ValidationError("No subjects added. Please add at least one subject with an examination date.")
    if not topics:
        raise ValidationError("No topics added. Please add at least one topic to generate a schedule.")
    
    # Check total available study hours
    active_avail = [a for a in availabilities if a.get("is_available", 1) and a.get("available_hours", 0) > 0]
    if not active_avail:
        raise ValidationError("No study availability configured. Please set available study hours for at least one day.")
