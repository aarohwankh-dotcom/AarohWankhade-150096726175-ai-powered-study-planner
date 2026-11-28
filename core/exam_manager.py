"""Examination management and preparation metrics module."""
from datetime import date, datetime
from typing import Dict, Any, List, Optional
from core.database import db
from core.validators import validate_exam_date, ValidationError

class ExamManager:
    """Manages examination schedules, deadlines, countdowns, and urgency rankings."""

    def __init__(self, database=None):
        self.db = database or db

    def set_exam(
        self,
        student_id: int,
        subject_id: int,
        exam_date_str: str,
        priority: str = "Medium",
        target_score: Optional[float] = None,
        notes: Optional[str] = None,
        allow_past: bool = False
    ) -> Dict[str, Any]:
        """Sets or updates an exam date for a subject."""
        d = validate_exam_date(exam_date_str, allow_past=allow_past)
        iso_date = d.isoformat()

        with self.db.transaction() as cur:
            # Verify subject belongs to student
            cur.execute("SELECT id FROM subjects WHERE id = ? AND student_id = ?;", (subject_id, student_id))
            if not cur.fetchone():
                raise ValidationError("Subject not found for this student.")

            cur.execute(
                """
                INSERT INTO examinations (student_id, subject_id, exam_date, priority, target_score, notes, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, datetime('now', 'localtime'))
                ON CONFLICT(subject_id) DO UPDATE SET
                    exam_date = excluded.exam_date,
                    priority = excluded.priority,
                    target_score = excluded.target_score,
                    notes = excluded.notes,
                    updated_at = datetime('now', 'localtime');
                """,
                (student_id, subject_id, iso_date, priority, target_score, notes)
            )

            # Keep subject exam_date and priority in sync
            cur.execute(
                """
                UPDATE subjects
                SET exam_date = ?, priority = ?, updated_at = datetime('now', 'localtime')
                WHERE id = ?;
                """,
                (iso_date, priority, subject_id)
            )

            cur.execute("SELECT * FROM examinations WHERE subject_id = ?;", (subject_id,))
            return dict(cur.fetchone())

    def get_upcoming_exams(self, student_id: int, reference_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """Returns all upcoming examinations with remaining days, urgency level, and workload stats."""
        today = reference_date or date.today()

        with self.db.transaction() as cur:
            cur.execute(
                """
                SELECT
                    e.*,
                    s.name AS subject_name,
                    s.description AS subject_description,
                    COUNT(t.id) AS topic_count,
                    COALESCE(SUM(t.estimated_duration), 0) AS total_study_minutes
                FROM examinations e
                JOIN subjects s ON e.subject_id = s.id
                LEFT JOIN topics t ON s.id = t.subject_id
                WHERE e.student_id = ?
                GROUP BY e.id
                ORDER BY e.exam_date ASC;
                """,
                (student_id,)
            )
            rows = [dict(r) for r in cur.fetchall()]

        processed = []
        for r in rows:
            exam_d = datetime.strptime(r["exam_date"], "%Y-%m-%d").date()
            days_left = (exam_d - today).days
            r["days_remaining"] = days_left
            r["is_past"] = days_left < 0
            r["is_today"] = days_left == 0

            # Urgency tier
            if days_left < 0:
                r["urgency"] = "Past"
            elif days_left <= 3:
                r["urgency"] = "Critical"
            elif days_left <= 7:
                r["urgency"] = "High"
            elif days_left <= 14:
                r["urgency"] = "Medium"
            else:
                r["urgency"] = "Low"

            # Estimated study hours needed
            r["required_study_hours"] = round(r["total_study_minutes"] / 60.0, 1)

            processed.append(r)

        return processed

    def get_exam_warnings(self, student_id: int, reference_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """Generates proactive preparation warnings based on exam deadlines and study workloads."""
        exams = self.get_upcoming_exams(student_id, reference_date=reference_date)
        warnings = []

        for e in exams:
            days = e["days_remaining"]
            hours = e["required_study_hours"]
            topics = e["topic_count"]

            if days < 0:
                warnings.append({
                    "subject": e["subject_name"],
                    "level": "warning",
                    "message": f"Examination for {e['subject_name']} was scheduled on {e['exam_date']} ({abs(days)} days ago). Please update or archive."
                })
            elif days <= 3 and topics > 0:
                warnings.append({
                    "subject": e["subject_name"],
                    "level": "critical",
                    "message": f"Critical exam approaching: {e['subject_name']} in {days} day(s)! {hours}h across {topics} topic(s) pending."
                })
            elif days <= 7 and hours > (days * 4):
                warnings.append({
                    "subject": e["subject_name"],
                    "level": "high",
                    "message": f"Intensive preparation required: {e['subject_name']} is in {days} days with {hours}h required (averaging >4h/day)."
                })
            elif topics == 0:
                warnings.append({
                    "subject": e["subject_name"],
                    "level": "info",
                    "message": f"No study topics added yet for upcoming exam {e['subject_name']} ({e['exam_date']})."
                })

        return warnings
