"""Subject management module for StudyPilot AI."""
from typing import Dict, Any, List, Optional
from core.database import db
from core.validators import validate_subject, validate_exam_date, ValidationError

class SubjectManager:
    """Handles CRUD operations for academic subjects."""

    def __init__(self, database=None):
        self.db = database or db

    def add_subject(
        self,
        student_id: int,
        name: str,
        priority: str = "Medium",
        description: Optional[str] = None,
        exam_date: Optional[str] = None,
        allow_past_exam: bool = False
    ) -> Dict[str, Any]:
        """Adds a new subject for the student."""
        existing = [s["name"] for s in self.get_subjects(student_id)]
        validate_subject(name, priority, existing_names=existing)

        formatted_exam_date = None
        if exam_date:
            d = validate_exam_date(exam_date, allow_past=allow_past_exam)
            formatted_exam_date = d.isoformat()

        with self.db.transaction() as cur:
            cur.execute(
                """
                INSERT INTO subjects (student_id, name, description, priority, exam_date)
                VALUES (?, ?, ?, ?, ?);
                """,
                (student_id, name.strip(), description.strip() if description else None, priority, formatted_exam_date)
            )
            subject_id = cur.lastrowid

            # Also create/sync examination entry if exam_date provided
            if formatted_exam_date:
                cur.execute(
                    """
                    INSERT INTO examinations (student_id, subject_id, exam_date, priority)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(subject_id) DO UPDATE SET
                        exam_date = excluded.exam_date,
                        priority = excluded.priority,
                        updated_at = datetime('now', 'localtime');
                    """,
                    (student_id, subject_id, formatted_exam_date, priority)
                )

        return self.get_subject(subject_id)

    def update_subject(
        self,
        subject_id: int,
        student_id: int,
        name: str,
        priority: str,
        description: Optional[str] = None,
        exam_date: Optional[str] = None,
        allow_past_exam: bool = False
    ) -> Dict[str, Any]:
        """Updates subject details and synchronizes examination records."""
        # Check existing names excluding self
        all_subjects = self.get_subjects(student_id)
        other_names = [s["name"] for s in all_subjects if s["id"] != subject_id]
        validate_subject(name, priority, existing_names=other_names)

        formatted_exam_date = None
        if exam_date:
            d = validate_exam_date(exam_date, allow_past=allow_past_exam)
            formatted_exam_date = d.isoformat()

        with self.db.transaction() as cur:
            cur.execute(
                """
                UPDATE subjects
                SET name = ?, description = ?, priority = ?, exam_date = ?, updated_at = datetime('now', 'localtime')
                WHERE id = ? AND student_id = ?;
                """,
                (name.strip(), description.strip() if description else None, priority, formatted_exam_date, subject_id, student_id)
            )

            # Update examinations table
            if formatted_exam_date:
                cur.execute(
                    """
                    INSERT INTO examinations (student_id, subject_id, exam_date, priority)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(subject_id) DO UPDATE SET
                        exam_date = excluded.exam_date,
                        priority = excluded.priority,
                        updated_at = datetime('now', 'localtime');
                    """,
                    (student_id, subject_id, formatted_exam_date, priority)
                )
            else:
                cur.execute("DELETE FROM examinations WHERE subject_id = ?;", (subject_id,))

        return self.get_subject(subject_id)

    def delete_subject(self, subject_id: int, student_id: int) -> bool:
        """Deletes a subject and its associated topics and examinations via CASCADE."""
        with self.db.transaction() as cur:
            cur.execute(
                "DELETE FROM subjects WHERE id = ? AND student_id = ?;",
                (subject_id, student_id)
            )
            return cur.rowcount > 0

    def get_subject(self, subject_id: int) -> Optional[Dict[str, Any]]:
        """Fetches a single subject with topic counts and exam dates."""
        with self.db.transaction() as cur:
            cur.execute(
                """
                SELECT s.*,
                       COUNT(t.id) AS total_topics,
                       COALESCE(SUM(t.estimated_duration), 0) AS total_estimated_minutes
                FROM subjects s
                LEFT JOIN topics t ON s.id = t.subject_id
                WHERE s.id = ?
                GROUP BY s.id;
                """,
                (subject_id,)
            )
            row = cur.fetchone()
            return dict(row) if row else None

    def get_subjects(self, student_id: int) -> List[Dict[str, Any]]:
        """Returns all subjects for a student with topic counts and duration summaries."""
        with self.db.transaction() as cur:
            cur.execute(
                """
                SELECT s.*,
                       COUNT(t.id) AS total_topics,
                       COALESCE(SUM(t.estimated_duration), 0) AS total_estimated_minutes,
                       e.exam_date AS exam_schedule_date
                FROM subjects s
                LEFT JOIN topics t ON s.id = t.subject_id
                LEFT JOIN examinations e ON s.id = e.subject_id
                WHERE s.student_id = ?
                GROUP BY s.id
                ORDER BY
                    CASE s.priority
                        WHEN 'High' THEN 1
                        WHEN 'Medium' THEN 2
                        WHEN 'Low' THEN 3
                    END,
                    s.exam_date ASC,
                    s.name ASC;
                """,
                (student_id,)
            )
            rows = cur.fetchall()
            return [dict(r) for r in rows]
