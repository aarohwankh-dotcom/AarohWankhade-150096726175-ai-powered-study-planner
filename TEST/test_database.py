"""Database persistence, schema, and foreign keys tests."""
import sqlite3
import pytest
from core.database import Database

def test_foreign_keys_enforced(temp_db):
    """Verifies SQLite foreign key constraints are strictly active."""
    with temp_db.get_connection() as conn:
        res = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        assert res == 1

def test_cascade_delete(managers, sample_student, temp_db):
    """Verifies deleting a subject cascades to topics and examinations."""
    student_id = sample_student["id"]
    sub = managers["subject"].add_subject(student_id, "Chemistry", "High", exam_date="2026-12-15")
    sub_id = sub["id"]

    # Add topic
    t = managers["topic"].add_topic(student_id, sub_id, "Organic Reactions", "Hard", 90)
    topic_id = t["id"]

    # Verify presence
    assert managers["topic"].get_topic(topic_id) is not None

    # Delete subject
    success = managers["subject"].delete_subject(sub_id, student_id)
    assert success is True

    # Check topic and exam are cascaded
    assert managers["topic"].get_topic(topic_id) is None
    with temp_db.get_connection() as conn:
        exam_row = conn.execute("SELECT * FROM examinations WHERE subject_id = ?;", (sub_id,)).fetchone()
        assert exam_row is None

def test_transaction_rollback(temp_db):
    """Verifies that an error inside transaction blocks correctly rolls back."""
    try:
        with temp_db.transaction() as cur:
            cur.execute("INSERT INTO students (name, academic_level) VALUES (?, ?);", ("Test Person", "Grade 10"))
            # Deliberate error: violation of unique or invalid syntax
            cur.execute("INSERT INTO non_existent_table VALUES (1, 2);")
    except Exception:
        pass

    with temp_db.get_connection() as conn:
        row = conn.execute("SELECT * FROM students WHERE name = 'Test Person';").fetchone()
        assert row is None, "Transaction should have rolled back uncommitted inserts!"

def test_database_persistence(temp_db, sample_student):
    """Verifies data persists across different connection instances."""
    student_id = sample_student["id"]
    managers_first = managers = managers_second = None

    # Insert subject
    with temp_db.get_connection() as conn:
        conn.execute("INSERT INTO subjects (student_id, name, priority) VALUES (?, ?, ?);", (student_id, "Philosophy", "Medium"))
        conn.commit()

    # Re-read using a separate connection
    db_reopened = Database(db_path=temp_db.db_path)
    with db_reopened.get_connection() as conn:
        row = conn.execute("SELECT * FROM subjects WHERE name = 'Philosophy';").fetchone()
        assert row is not None
        assert row["name"] == "Philosophy"
