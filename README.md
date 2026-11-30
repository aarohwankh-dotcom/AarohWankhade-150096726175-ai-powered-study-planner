# StudyPilot AI 🎓
> **AI-Powered Personalized Study Planning System**  
> *Generate personalized, conflict-free study schedules based on subjects, exam deadlines, available study hours, and topic difficulty.*

![StudyPilot AI Interactive Dashboard](assets/dashboard_preview.png)

---

## 📋 Course Submission Deliverables
- **Student Name:** Aaroh Wankhade (Student ID: `150096726175`)
- **Institution:** ITM Skills University (B.Tech Computer Science Engineering)
- **Course:** AI Tools & Prompt Engineering (Semester III)
- **Primary Deliverables:**
  1. 📄 **Project Prompt Documentation:** [`PROJECT_PROMPT_DOCUMENTATION.md`](PROJECT_PROMPT_DOCUMENTATION.md)
  2. 📑 **Official Academic Project Report (PDF):** [`Project_Report_AI_Powered_Study_Planner.pdf`](Project_Report_AI_Powered_Study_Planner.pdf)
  3. 📊 **Project Presentation Deck:** [`AI_Study_Planner_Collage_Style.pptx`](AI_Study_Planner_Collage_Style.pptx) · [`AI_Study_Planner_Collage_Style.key`](AI_Study_Planner_Collage_Style.key) · [`AI_Study_Planner_Collage_Style.pdf`](AI_Study_Planner_Collage_Style.pdf)
  4. 🌐 **Project GitHub Repository:** [`https://github.com/aarohwankh-dotcom/AarohWankhade-150096726175-ai-powered-study-planner`](https://github.com/aarohwankh-dotcom/AarohWankhade-150096726175-ai-powered-study-planner)

---

## 1. Project Introduction & Problem Statement
Students constantly juggle multiple academic courses, looming examination deadlines, varying topic complexities, and fluctuating daily availability. Traditional calendar apps and static timetables fail because they lack cognitive load balancing, cannot adapt to real student constraints, and randomly distribute work without prioritizing urgent examinations.

**StudyPilot AI** solves this problem by functioning as an intelligent academic copilot. It models student workload mathematically, calculates deterministic conflict-free time slots with structured rest intervals, enforces deadline protection, and integrates Google Gemini AI for pedagogical strategy recommendations.

---

## 2. Series 1 Core Features
- **Student Profile & Preferences**: Customize name, academic level, daily study hours, preferred study days, short/long break durations, and continuous study thresholds.
- **Course & Subject Management**: Register courses with priority levels (High, Medium, Low), descriptions, and examination deadlines. Supports full CRUD operations with cascading integrity.
- **Curriculum Topic Cataloging**: Add unbounded topics with difficulty ratings (`Easy`, `Medium`, `Hard`, `Very Hard`), estimated completion times, and status tracking (`Pending`, `In Progress`, `Completed`, `Skipped`).
- **Examination Deadlines & Urgency Tracking**: Real-time remaining-days calculations, urgency categorization (`Critical`, `High`, `Medium`, `Low`), and workload deficit alerts.
- **Day-by-Day Availability Matrix**: Configure distinct daily hours and time windows (e.g., 3h on weekdays, 5h on weekends, custom unavailable rest days).
- **Intelligent Deterministic Scheduling Engine (`core/scheduler.py`)**:
  - Exam deadline proximity weighting
  - Cognitive load balancing (limiting hard topics per day)
  - Automatic insertion of short and long breaks
  - Pre-examination revision reservation buffer
  - Unallocated work detection (impossible workloads are clearly warned rather than silently discarded)
- **AI Strategic Advisory (Google Gemini BYOK)**:
  - Bring Your Own Key stored strictly in session memory (`st.session_state`) — never persisted to SQLite.
  - Strict Pydantic validation of structured AI responses.
  - Built-in cognitive heuristic fallback engine guaranteeing 100% functionality even when offline or without an API key.
- **Modern Educational SaaS UI**:
  - Dark glassmorphism interface inspired by Linear, Notion, and Apple Calendar.
  - Weekly timetable, daily agenda breakdown, CSV data export, and countdown badges.

---

## 3. Technology Stack
- **Frontend / Presentation**: Streamlit (1.50.0), Custom Vanilla CSS design tokens (`ui/styles.py`), responsive cards.
- **Backend Core**: Python 3.9+, modular service architecture (`core/`).
- **Database**: SQLite with `PRAGMA foreign_keys = ON`, atomic transactions, and parameterized SQL.
- **AI Integration**: Google Gemini API (`google-genai` 1.47.0) with Pydantic (2.13.5) structured outputs.
- **Data Processing**: Python `datetime`, `pandas` (2.3.3).
- **Testing**: `pytest` (8.4.2) with 32 automated unit, integration, and E2E tests.

---

## 4. Installation & Local Setup

### Prerequisites
- Python 3.9+ (or newer)
- macOS / Linux / Windows

### Setup Instructions
1. Navigate to the project root:
   ```bash
   cd StudyPilot_AI
   ```
2. Activate the pre-configured virtual environment (or create a new one):
   ```bash
   source .venv/bin/activate
   # Or create new: python3 -m venv .venv && source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Launch the application:
   ```bash
   streamlit run app.py
   ```
5. Open your browser at `http://localhost:8501`.

---

## 5. How to Configure the Google Gemini API (BYOK)
1. Launch StudyPilot AI and navigate to **Settings** in the left sidebar.
2. Select the **🤖 AI Configuration (BYOK)** tab.
3. Paste your Google Gemini API key into the input field and click **Save Key in Session**.
4. Click **Test Gemini Connection** to verify live connectivity.
> *Security Note: Your API key is held exclusively in volatile session memory and will never be saved to the SQLite database or committed to disk.*

---

## 6. How the Scheduling Engine Works
1. **Time Horizon Computation**: Analyzes the active subject examinations and sets the planning horizon from `today` to the latest examination date.
2. **Availability Window Slicing**: Slices each active day into study blocks between `start_time` and `end_time` bounded by `available_hours`. Unavailable days are skipped entirely.
3. **Multi-Factor Priority Scoring**:
   $$\text{Score} = \text{Urgency Score (Days to Exam)} + \text{Subject Priority} + \text{Topic Difficulty}$$
4. **Workload Balancing**: Enforces a maximum threshold of difficult topics per day to prevent student burnout.
5. **Break Insertion**: Inserts short breaks (e.g., 10 mins) between topics and triggers extended long breaks (e.g., 20 mins) once continuous study exceeds configurable limits.
6. **Revision Buffer**: Reserving pre-exam time slots specifically for revision and practice tests.
7. **Capacity Exhaustion Handling**: When student available time is insufficient before an exam date, the engine flags unallocated topics with diagnostic warnings.

---

## 7. Running the Test Suite
Execute the comprehensive automated test suite (32 tests):
```bash
pytest -v TEST/
```
All tests run with isolated temporary SQLite databases and mocked AI responses.
