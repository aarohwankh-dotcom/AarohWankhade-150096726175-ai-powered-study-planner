"""Topic management module for StudyPilot AI."""
from typing import Dict, Any, List, Optional
from core.database import db
from core.validators import validate_topic, ValidationError
from config import DEFAULT_DIFFICULTY_DURATIONS, DIFFICULTY_LEVELS

class TopicManager:
    """Handles CRUD operations for study topics under subjects."""

    def __init__(self, database=None):
        self.db = database or db

    def add_topic(
        self,
        student_id: int,
        subject_id: int,
        name: str,
        difficulty: str = "Medium",
        estimated_duration: Optional[int] = None,
        description: Optional[str] = None,
        completion_status: str = "Pending"
    ) -> Dict[str, Any]:
        """Adds a topic under a specific subject."""
        # Check if subject exists and belongs to student
        with self.db.transaction() as cur:
            cur.execute("SELECT id, name FROM subjects WHERE id = ? AND student_id = ?;", (subject_id, student_id))
            sub = cur.fetchone()
            if not sub:
                raise ValidationError(f"Subject ID {subject_id} does not exist for this student.")

        # Determine duration if not provided or 0
        if not estimated_duration or estimated_duration <= 0:
            estimated_duration = DEFAULT_DIFFICULTY_DURATIONS.get(difficulty, 60)

        existing = [t["name"] for t in self.get_topics_for_subject(subject_id)]
        validate_topic(name, difficulty, estimated_duration, existing_topic_names=existing)

        with self.db.transaction() as cur:
            cur.execute(
                """
                INSERT INTO topics (student_id, subject_id, name, description, difficulty, estimated_duration, completion_status)
                VALUES (?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    student_id,
                    subject_id,
                    name.strip(),
                    description.strip() if description else None,
                    difficulty,
                    estimated_duration,
                    completion_status
                )
            )
            topic_id = cur.lastrowid
        return self.get_topic(topic_id)

    def update_topic(
        self,
        topic_id: int,
        student_id: int,
        name: str,
        difficulty: str,
        estimated_duration: int,
        description: Optional[str] = None,
        completion_status: str = "Pending"
    ) -> Dict[str, Any]:
        """Updates an existing topic."""
        with self.db.transaction() as cur:
            cur.execute("SELECT subject_id FROM topics WHERE id = ? AND student_id = ?;", (topic_id, student_id))
            row = cur.fetchone()
            if not row:
                raise ValidationError(f"Topic {topic_id} not found.")
            subject_id = row["subject_id"]

        other_names = [t["name"] for t in self.get_topics_for_subject(subject_id) if t["id"] != topic_id]
        validate_topic(name, difficulty, estimated_duration, existing_topic_names=other_names)

        with self.db.transaction() as cur:
            cur.execute(
                """
                UPDATE topics
                SET name = ?, difficulty = ?, estimated_duration = ?, description = ?, completion_status = ?, updated_at = datetime('now', 'localtime')
                WHERE id = ? AND student_id = ?;
                """,
                (
                    name.strip(),
                    difficulty,
                    estimated_duration,
                    description.strip() if description else None,
                    completion_status,
                    topic_id,
                    student_id
                )
            )
        return self.get_topic(topic_id)

    def delete_topic(self, topic_id: int, student_id: int) -> bool:
        """Deletes a topic."""
        with self.db.transaction() as cur:
            cur.execute("DELETE FROM topics WHERE id = ? AND student_id = ?;", (topic_id, student_id))
            return cur.rowcount > 0

    def get_topic(self, topic_id: int) -> Optional[Dict[str, Any]]:
        """Retrieves a single topic by ID with subject metadata."""
        with self.db.transaction() as cur:
            cur.execute(
                """
                SELECT t.*, s.name AS subject_name, s.priority AS subject_priority, s.exam_date
                FROM topics t
                JOIN subjects s ON t.subject_id = s.id
                WHERE t.id = ?;
                """,
                (topic_id,)
            )
            row = cur.fetchone()
            return dict(row) if row else None

    def get_topics_for_subject(self, subject_id: int) -> List[Dict[str, Any]]:
        """Returns all topics for a given subject."""
        with self.db.transaction() as cur:
            cur.execute(
                """
                SELECT t.*, s.name AS subject_name
                FROM topics t
                JOIN subjects s ON t.subject_id = s.id
                WHERE t.subject_id = ?
                ORDER BY
                    CASE t.difficulty
                        WHEN 'Very Hard' THEN 1
                        WHEN 'Hard' THEN 2
                        WHEN 'Medium' THEN 3
                        WHEN 'Easy' THEN 4
                    END,
                    t.name ASC;
                """,
                (subject_id,)
            )
            rows = cur.fetchall()
            return [dict(r) for r in rows]

    def get_all_topics_for_student(self, student_id: int) -> List[Dict[str, Any]]:
        """Returns all topics across all subjects for a student."""
        with self.db.transaction() as cur:
            cur.execute(
                """
                SELECT t.*, s.name AS subject_name, s.priority AS subject_priority, s.exam_date
                FROM topics t
                JOIN subjects s ON t.subject_id = s.id
                WHERE t.student_id = ?
                ORDER BY s.priority ASC, t.difficulty ASC, t.id ASC;
                """,
                (student_id,)
            )
            rows = cur.fetchall()
            return [dict(r) for r in rows]
