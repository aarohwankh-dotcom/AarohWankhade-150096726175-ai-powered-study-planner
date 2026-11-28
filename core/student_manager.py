"""Student profile, preferences, and availability management module."""
from typing import Dict, Any, List, Optional
from datetime import datetime
from core.database import db
from core.validators import validate_student_profile, validate_availability_entry, ValidationError
from config import DAYS_OF_WEEK, DEFAULT_DAILY_START_TIME, DEFAULT_DAILY_END_TIME, DEFAULT_DAILY_AVAILABLE_HOURS

class StudentManager:
    """Handles CRUD operations for students, preferences, and weekly availability."""

    def __init__(self, database=None):
        self.db = database or db

    def get_or_create_default_student(self, name: str = "Student", academic_level: str = "University Year 2") -> Dict[str, Any]:
        """Retrieves the active student profile, or initializes the default student."""
        with self.db.transaction() as cur:
            cur.execute("SELECT * FROM students ORDER BY id ASC LIMIT 1;")
            row = cur.fetchone()
            if row:
                return dict(row)
            
            # Create student
            cur.execute(
                "INSERT INTO students (name, academic_level) VALUES (?, ?);",
                (name, academic_level)
            )
            student_id = cur.lastrowid
            
            # Create user_preferences
            cur.execute(
                """
                INSERT INTO user_preferences (student_id, preferred_start_time, preferred_end_time, daily_available_hours, preferred_study_days)
                VALUES (?, ?, ?, ?, ?);
                """,
                (student_id, DEFAULT_DAILY_START_TIME, DEFAULT_DAILY_END_TIME, DEFAULT_DAILY_AVAILABLE_HOURS, ",".join(DAYS_OF_WEEK))
            )

            # Initialize 7-day availability
            for day in DAYS_OF_WEEK:
                avail_hours = 5.0 if day in ["Saturday", "Sunday"] else 3.0
                cur.execute(
                    """
                    INSERT INTO availability (student_id, day_of_week, is_available, start_time, end_time, available_hours, break_duration)
                    VALUES (?, ?, ?, ?, ?, ?, ?);
                    """,
                    (student_id, day, 1, DEFAULT_DAILY_START_TIME, DEFAULT_DAILY_END_TIME, avail_hours, 10)
                )

            cur.execute("SELECT * FROM students WHERE id = ?;", (student_id,))
            return dict(cur.fetchone())

    def get_student(self, student_id: int) -> Optional[Dict[str, Any]]:
        """Fetches student by ID."""
        with self.db.transaction() as cur:
            cur.execute("SELECT * FROM students WHERE id = ?;", (student_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def update_student(self, student_id: int, name: str, academic_level: str) -> Dict[str, Any]:
        """Updates student basic profile details."""
        validate_student_profile(name, academic_level)
        with self.db.transaction() as cur:
            cur.execute(
                """
                UPDATE students
                SET name = ?, academic_level = ?, updated_at = datetime('now', 'localtime')
                WHERE id = ?;
                """,
                (name.strip(), academic_level.strip(), student_id)
            )
            cur.execute("SELECT * FROM students WHERE id = ?;", (student_id,))
            row = cur.fetchone()
            if not row:
                raise ValidationError(f"Student with id {student_id} not found.")
            return dict(row)

    def get_preferences(self, student_id: int) -> Dict[str, Any]:
        """Gets user preferences for a student."""
        with self.db.transaction() as cur:
            cur.execute("SELECT * FROM user_preferences WHERE student_id = ?;", (student_id,))
            row = cur.fetchone()
            if row:
                return dict(row)
            # Create defaults if missing
            cur.execute(
                """
                INSERT INTO user_preferences (student_id) VALUES (?);
                """,
                (student_id,)
            )
            cur.execute("SELECT * FROM user_preferences WHERE student_id = ?;", (student_id,))
            return dict(cur.fetchone())

    def update_preferences(
        self,
        student_id: int,
        preferred_start_time: str,
        preferred_end_time: str,
        daily_available_hours: float,
        preferred_study_days: List[str],
        break_duration: int = 10,
        long_break_duration: int = 20,
        max_continuous_minutes: int = 120,
        revision_ratio: float = 0.20
    ) -> Dict[str, Any]:
        """Updates student scheduling preferences."""
        if daily_available_hours <= 0 or daily_available_hours > 24:
            raise ValidationError("Daily available hours must be between 0.5 and 24 hours.")
        if break_duration < 0 or long_break_duration < 0:
            raise ValidationError("Break durations cannot be negative.")
        if max_continuous_minutes < 30:
            raise ValidationError("Max continuous study minutes should be at least 30 minutes.")
        if not (0.0 <= revision_ratio <= 0.60):
            raise ValidationError("Revision ratio must be between 0% and 60% (0.0 to 0.6).")

        days_str = ",".join(preferred_study_days) if isinstance(preferred_study_days, list) else preferred_study_days
        with self.db.transaction() as cur:
            cur.execute(
                """
                UPDATE user_preferences
                SET preferred_start_time = ?,
                    preferred_end_time = ?,
                    daily_available_hours = ?,
                    preferred_study_days = ?,
                    break_duration = ?,
                    long_break_duration = ?,
                    max_continuous_minutes = ?,
                    revision_ratio = ?,
                    updated_at = datetime('now', 'localtime')
                WHERE student_id = ?;
                """,
                (
                    preferred_start_time,
                    preferred_end_time,
                    daily_available_hours,
                    days_str,
                    break_duration,
                    long_break_duration,
                    max_continuous_minutes,
                    revision_ratio,
                    student_id
                )
            )
            cur.execute("SELECT * FROM user_preferences WHERE student_id = ?;", (student_id,))
            return dict(cur.fetchone())

    def get_weekly_availability(self, student_id: int) -> List[Dict[str, Any]]:
        """Retrieves day-by-day availability for the student."""
        with self.db.transaction() as cur:
            cur.execute(
                """
                SELECT * FROM availability
                WHERE student_id = ?
                ORDER BY
                    CASE day_of_week
                        WHEN 'Monday' THEN 1
                        WHEN 'Tuesday' THEN 2
                        WHEN 'Wednesday' THEN 3
                        WHEN 'Thursday' THEN 4
                        WHEN 'Friday' THEN 5
                        WHEN 'Saturday' THEN 6
                        WHEN 'Sunday' THEN 7
                    END;
                """,
                (student_id,)
            )
            rows = cur.fetchall()
            return [dict(r) for r in rows]

    def set_day_availability(
        self,
        student_id: int,
        day_of_week: str,
        is_available: bool,
        start_time: str,
        end_time: str,
        available_hours: float,
        break_duration: int = 10
    ) -> Dict[str, Any]:
        """Sets or updates availability for a specific weekday."""
        validate_availability_entry(
            day_of_week=day_of_week,
            start_time_str=start_time,
            end_time_str=end_time,
            available_hours=available_hours,
            is_available=is_available
        )

        with self.db.transaction() as cur:
            cur.execute(
                """
                INSERT INTO availability (student_id, day_of_week, is_available, start_time, end_time, available_hours, break_duration, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now', 'localtime'))
                ON CONFLICT(student_id, day_of_week) DO UPDATE SET
                    is_available = excluded.is_available,
                    start_time = excluded.start_time,
                    end_time = excluded.end_time,
                    available_hours = excluded.available_hours,
                    break_duration = excluded.break_duration,
                    updated_at = datetime('now', 'localtime');
                """,
                (student_id, day_of_week, 1 if is_available else 0, start_time, end_time, available_hours, break_duration)
            )
            cur.execute(
                "SELECT * FROM availability WHERE student_id = ? AND day_of_week = ?;",
                (student_id, day_of_week)
            )
            return dict(cur.fetchone())
