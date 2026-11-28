"""Configuration constants and default settings for StudyPilot AI (Series 1)."""
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "studypilot.db"

# Scheduling Defaults
DEFAULT_SESSION_DURATION_MINUTES = 60
DEFAULT_SHORT_BREAK_MINUTES = 10
DEFAULT_LONG_BREAK_MINUTES = 20
DEFAULT_MAX_CONTINUOUS_MINUTES = 120
DEFAULT_REVISION_ALLOCATION_RATIO = 0.20  # 20% of available study time reserved for revision

# Difficulty Level Defaults (in minutes) if not provided by student
DEFAULT_DIFFICULTY_DURATIONS = {
    "Easy": 45,
    "Medium": 60,
    "Hard": 90,
    "Very Hard": 120,
}

DIFFICULTY_LEVELS = ["Easy", "Medium", "Hard", "Very Hard"]
SUBJECT_PRIORITIES = ["High", "Medium", "Low"]

SESSION_TYPES = {
    "NEW_TOPIC": "New Topic Learning",
    "PRACTICE": "Practice",
    "REVISION": "Revision",
    "MOCK_EXAM": "Mock Examination",
}

DAYS_OF_WEEK = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

DEFAULT_DAILY_START_TIME = "09:00"
DEFAULT_DAILY_END_TIME = "18:00"
DEFAULT_DAILY_AVAILABLE_HOURS = 3.0

# AI Model Configuration
GEMINI_DEFAULT_MODEL = "gemini-2.5-flash"
