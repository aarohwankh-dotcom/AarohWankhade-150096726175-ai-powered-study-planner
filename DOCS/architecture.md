# StudyPilot AI — Architectural Design Specification (Series 1)

## 1. System Overview
StudyPilot AI is organized using a clean layered separation between the presentation tier (Streamlit + CSS tokens), the business domain logic (`core/` managers & scheduler), the data persistence layer (`core/database.py`), and the external AI integration (`core/ai_client.py` & `core/ai_recommendations.py`).

```mermaid
graph TD
    UI[Streamlit Presentation Layer] --> App[app.py Routing & Sidebar]
    App --> D[Dashboard View]
    App --> S[Subjects View]
    App --> T[Topics View]
    App --> E[Exam Schedule View]
    App --> SP[Study Planner View]
    App --> Set[Settings View]

    SP --> Sched[StudyScheduler Engine]
    SP --> AI[AIRecommendationService]

    Sched --> DB[(SQLite Database)]
    Sched --> SM[StudentManager]
    Sched --> SubM[SubjectManager]
    Sched --> TM[TopicManager]
    Sched --> EM[ExamManager]

    AI --> Client[GeminiClient / Session BYOK]
    AI --> Heur[Intelligent Heuristic Fallback]

    SM --> DB
    SubM --> DB
    TM --> DB
    EM --> DB
```

## 2. Database Schema Design
All tables enforce foreign keys (`PRAGMA foreign_keys = ON;`) with cascade deletions on student and subject removal.

### Entity Relationship Model
- `students`: Central student entity storing profile metadata.
- `user_preferences`: Student-specific scheduling parameters (1-to-1 with `students`).
- `availability`: Daily availability records across the 7 days of the week (many-to-1 with `students`).
- `subjects`: Academic courses registered by the student (many-to-1 with `students`).
- `examinations`: Specific exam milestones and deadlines (1-to-1 with `subjects`, many-to-1 with `students`).
- `topics`: Syllabus topics under a subject with difficulty and estimated duration (many-to-1 with `subjects`).
- `study_plans`: Generated study plan metadata and workload statistics (many-to-1 with `students`).
- `study_sessions`: Individual deterministic time blocks in a generated plan (many-to-1 with `study_plans`).

## 3. Core Engine Invariants
1. **Deterministic Execution**: The Python scheduling engine computes explicit dates, start times, end times, and break durations without randomness or hallucination.
2. **AI Boundary Isolation**: The Google Gemini API is utilized exclusively for pedagogical advice, cognitive workload analysis, and study techniques. Gemini is strictly prohibited from altering or inventing schedule dates and times.
3. **Session Memory Key Security**: User Gemini API keys are never persisted to SQLite or written to disk. Keys reside solely in active session memory (`st.session_state`).
4. **Resilient Offline Fallback**: If no API key is provided, or if network/quota errors occur, the system transparently utilizes rule-based cognitive heuristics.
