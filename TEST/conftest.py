"""Pytest fixtures for StudyPilot AI test suite."""
import sys
import tempfile
from pathlib import Path
import pytest

# Ensure project root is in python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.database import Database
from core.student_manager import StudentManager
from core.subject_manager import SubjectManager
from core.topic_manager import TopicManager
from core.exam_manager import ExamManager
from core.scheduler import StudyScheduler

@pytest.fixture
def temp_db():
    """Provides a fresh isolated SQLite database instance for each test."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)
    db_instance = Database(db_path=db_path)
    yield db_instance
    try:
        db_path.unlink(missing_ok=True)
    except Exception:
        pass

@pytest.fixture
def managers(temp_db):
    """Provides instantiated managers bound to the temporary database."""
    student_mgr = StudentManager(temp_db)
    subject_mgr = SubjectManager(temp_db)
    topic_mgr = TopicManager(temp_db)
    exam_mgr = ExamManager(temp_db)
    scheduler = StudyScheduler(temp_db)
    return {
        "db": temp_db,
        "student": student_mgr,
        "subject": subject_mgr,
        "topic": topic_mgr,
        "exam": exam_mgr,
        "scheduler": scheduler,
    }

@pytest.fixture
def sample_student(managers):
    """Initializes and returns a sample student."""
    return managers["student"].get_or_create_default_student(
        name="Jordan Lee",
        academic_level="Engineering Year 3"
    )
