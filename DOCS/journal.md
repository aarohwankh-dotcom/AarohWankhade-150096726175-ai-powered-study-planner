# StudyPilot AI — Chronological Development Journal

## Strict Journal Policy
1. Append new entries only.
2. Never delete previous entries.
3. Never rewrite previous development history.
4. Record actual implementation work, files created/modified, commands executed, test results, and unresolved problems.

---

### [Entry 001] — Initial Workspace Inspection, Dependency Setup, and Architecture Planning
**Timestamp:** 2026-11-01 18:57:30 IST  
**Phase:** Series 1 Inception  
**Author:** Lead Software Architect & AI Engineer

#### 1. Implementation Summary
- Inspected the active workspace and identified that existing files pertain to a separate project.
- Created an isolated project root directory `StudyPilot_AI/` to avoid any namespace collisions.
- Provisioned a Python 3.9 virtual environment at `StudyPilot_AI/.venv`.
- Upgraded `pip` and installed all project dependencies:
  - `streamlit` (1.50.0)
  - `pandas` (2.3.3)
  - `pytest` (8.4.2)
  - `pydantic` (2.13.5)
  - `google-genai` (1.47.0)
- Created directory hierarchy: `core/`, `ui/`, `TEST/`, `DOCS/`.
- Authored initial `config.py` and `requirements.txt`.

#### 2. Files Created
- `StudyPilot_AI/requirements.txt`
- `StudyPilot_AI/config.py`
- `StudyPilot_AI/DOCS/journal.md`

#### 3. Commands Executed
- `mkdir -p StudyPilot_AI && python3 -m venv StudyPilot_AI/.venv`
- `StudyPilot_AI/.venv/bin/pip install --upgrade pip`
- `StudyPilot_AI/.venv/bin/pip install streamlit pandas pytest pydantic google-genai`
- `mkdir -p StudyPilot_AI/core StudyPilot_AI/ui StudyPilot_AI/TEST StudyPilot_AI/DOCS`

#### 4. Test Results
- Pytest verification: `pytest 8.4.2` confirmed.
- Streamlit verification: `Streamlit 1.50.0` confirmed.

#### 5. Unresolved Problems
- None at this stage. Proceeding to implement SQLite database layer and data access managers.

---

### [Entry 002] — Core Implementation, Scheduling Engine, UI, and Comprehensive Test Suite
**Timestamp:** 2026-11-01 19:10:15 IST  
**Phase:** Series 1 Completion  
**Author:** Lead Software Architect & AI Engineer

#### 1. Implementation Summary
- **Database Layer**: Built `core/database.py` managing 8 relational SQLite tables (`students`, `user_preferences`, `availability`, `subjects`, `examinations`, `topics`, `study_plans`, `study_sessions`) with `PRAGMA foreign_keys = ON;`, `ON DELETE CASCADE`, and atomic transactions.
- **Data & Domain Managers**: Implemented `student_manager.py`, `subject_manager.py`, `topic_manager.py`, and `exam_manager.py` with full CRUD, default difficulty duration calibrations, urgency tiers, and cascade deletion.
- **Input Validation**: Implemented `validators.py` for comprehensive boundary and constraint checks (empty names, duplicate subjects/topics, past dates, negative durations, availability windows).
- **Intelligent Deterministic Scheduling Engine**: Implemented `core/scheduler.py` balancing multi-factor urgency scores, daily time windows, unavailable days, break insertions (short and continuous long breaks), cognitive load caps (max 2 hard topics/day), pre-exam revision allocation, and capacity deficit warnings.
- **AI Advisory & BYOK Security**: Built `core/ai_client.py` and `core/ai_recommendations.py` with Google Gemini BYOK strictly in session memory (`st.session_state`), Pydantic validation, and resilient offline heuristic fallback.
- **Modern Educational SaaS UI**: Built Streamlit user interface across 6 modular pages (`dashboard.py`, `subjects.py`, `topics.py`, `exam_schedule.py`, `study_planner.py`, `settings.py`) styled with custom glassmorphism design tokens in `ui/styles.py`.
- **Testing**: Authored 32 unit, integration, and E2E tests in `TEST/`, covering all edge cases and 5 realistic end-to-end scenarios. Verified all 32 tests passing.
- **Application Launch**: Verified Streamlit server runs on `http://localhost:8501` and responds with HTTP 200 OK.
- **Documentation**: Created `README.md`, `DOCS/architecture.md`, `DOCS/report.md`, and updated `DOCS/journal.md`.

#### 2. Files Created & Modified
- `StudyPilot_AI/core/database.py` (Created)
- `StudyPilot_AI/core/validators.py` (Created)
- `StudyPilot_AI/core/student_manager.py` (Created)
- `StudyPilot_AI/core/subject_manager.py` (Created & Transaction fix applied)
- `StudyPilot_AI/core/topic_manager.py` (Created & Transaction fix applied)
- `StudyPilot_AI/core/exam_manager.py` (Created)
- `StudyPilot_AI/core/scheduler.py` (Created)
- `StudyPilot_AI/core/ai_client.py` (Created)
- `StudyPilot_AI/core/ai_recommendations.py` (Created)
- `StudyPilot_AI/core/__init__.py` (Created)
- `StudyPilot_AI/ui/styles.py` (Created)
- `StudyPilot_AI/ui/dashboard.py` (Created)
- `StudyPilot_AI/ui/subjects.py` (Created)
- `StudyPilot_AI/ui/topics.py` (Created)
- `StudyPilot_AI/ui/exam_schedule.py` (Created)
- `StudyPilot_AI/ui/study_planner.py` (Created)
- `StudyPilot_AI/ui/settings.py` (Created)
- `StudyPilot_AI/ui/__init__.py` (Created)
- `StudyPilot_AI/app.py` (Created)
- `StudyPilot_AI/TEST/__init__.py` (Created)
- `StudyPilot_AI/TEST/conftest.py` (Created)
- `StudyPilot_AI/TEST/test_database.py` (Created & Modified fixture parameter)
- `StudyPilot_AI/TEST/test_validations.py` (Created)
- `StudyPilot_AI/TEST/test_student_profile.py` (Created)
- `StudyPilot_AI/TEST/test_subjects_topics_exams.py` (Created)
- `StudyPilot_AI/TEST/test_scheduler.py` (Created)
- `StudyPilot_AI/TEST/test_ai.py` (Created)
- `StudyPilot_AI/TEST/test_end_to_end.py` (Created)
- `StudyPilot_AI/README.md` (Created)
- `StudyPilot_AI/DOCS/architecture.md` (Created)
- `StudyPilot_AI/DOCS/report.md` (Created)

#### 3. Commands Executed
- `StudyPilot_AI/.venv/bin/pytest -v StudyPilot_AI/TEST/` (All 32 tests passed)
- `StudyPilot_AI/.venv/bin/streamlit run StudyPilot_AI/app.py --server.port 8501 --server.headless true` (Started server)
- `curl -I http://localhost:8501` (HTTP 200 OK confirmed)

#### 4. Test Results
- Automated Pytest Suite: **32 passed in 0.37s** (100% pass rate).
- Streamlit Server: Operational and verified on `http://localhost:8501`.

#### 5. Unresolved Problems
- None. Series 1 requirements are fully met and verified. Series 2 has not been started.

---

### [Entry 003] — UI HTML Rendering Fix, Exact Screenshot Fidelity, and Submission Assets
**Timestamp:** 2026-11-01 19:39:30 IST  
**Phase:** Evaluation Showcase Polish  
**Author:** Lead Software Architect & AI Engineer

#### 1. Implementation Summary
- **UI Markdown Rendering Fix**: Diagnosed issue where multi-line indented strings in `ui/dashboard.py` were mistakenly parsed as markdown code blocks (`<pre><code>`) instead of raw HTML.
- **Refactoring with `st.html` & `textwrap.dedent`**: Replaced all indented `st.markdown` calls with `st.html(textwrap.dedent(...))` and pure CSS injection via `st.html(CUSTOM_CSS)`.
- **Exact Screenshot Match**: The live web application at `http://localhost:8501` now renders the exact obsidian glassmorphism calendar grid, session chips, 4 top stat cards, countdown pills, and Gemini strategic recommendations identical to the PDF showcase screenshot.
- **Student Submission Prompt Asset**: Created `STUDENT_SUBMISSION_PROMPT.md` containing the full syllabus-grounded master prompt and 3 tested prompt versions for Aaroh's viva submission proof.
- **Enhanced PDF Generation**: Rebuilt `StudyPilot_AI_Project_Report.pdf` with ReportLab integrating full syllabus breakdown across all 5 units, embedded screenshot proof, test evidence, and viva demo script.
- **Testing**: Confirmed all 32 tests continue to pass with 100% pass rate.

#### 2. Files Created & Modified
- `StudyPilot_AI/ui/dashboard.py` (Modified — switched to `st.html(textwrap.dedent(...))` for pristine rendering)
- `StudyPilot_AI/ui/styles.py` (Modified — updated `apply_custom_css` to use `st.html`)
- `StudyPilot_AI/app.py` (Modified — added programmatic `nav_to` state handling)
- `StudyPilot_AI/STUDENT_SUBMISSION_PROMPT.md` (Created — student prompt proof)
- `StudyPilot_AI/generate_pdf_report.py` (Modified — enhanced syllabus grounding)
- `StudyPilot_AI/StudyPilot_AI_Project_Report.pdf` (Rebuilt)

#### 3. Commands Executed
- `StudyPilot_AI/.venv/bin/streamlit run StudyPilot_AI/app.py --server.port 8501 --server.headless true`
- `StudyPilot_AI/.venv/bin/python3 StudyPilot_AI/generate_pdf_report.py`
- `open StudyPilot_AI/StudyPilot_AI_Project_Report.pdf`
- `open http://localhost:8501`
- `StudyPilot_AI/.venv/bin/pytest -v StudyPilot_AI/TEST/` (32 passed in 0.36s)

#### 4. Test Results
- Automated Pytest Suite: **32 passed in 0.36s** (100% pass rate).
- Streamlit Server: Operational and verified on `http://localhost:8501`.


---

### [Entry 004] — Publication-Grade Academic PDF Report with Architecture Diagram & Cloud Deployment Guide
**Timestamp:** 2026-11-01 19:46:50 IST  
**Phase:** Final Publication Deliverable  
**Author:** Lead Software Architect & AI Engineer

#### 1. Implementation Summary
- **Visual Architecture & Workflow Asset**: Generated and embedded `studypilot_architecture_diagram.jpg` (1376x768) depicting the Presentation Layer, Deterministic Scheduling Engine, SQLite Storage Layer, Google Gemini LLM Cognitive Advisory, and Pydantic validation guardrails.
- **Publication-Grade 5-Page PDF Report**: Expanded `generate_pdf_report.py` to compile an exhaustive 5-page technical report (`StudyPilot_AI_Project_Report.pdf`) with two-pass `NumberedCanvas` (running headers, footers, "Page X of Y").
- **Master Development Prompt Included**: Documented the full verbatim Master Prompt grounded in Aaroh Wankhade's B.Tech Computer Science / AI curriculum (Units 1–5 of *AI Tools & Prompt Engineering*).
- **Prompt Engineering Evolution Matrix**: Documented 3 iterative prompt versions (v1 Naive, v2 Role-Context-Task-Constraint, v3 Production Pydantic Schema) highlighting failure modes and systematic refinements.
- **Functional Visual Proofs**: Embedded Figure 1 (Dashboard Showcase) and Figure 2 (System Architecture Diagram) with professional captions.
- **Syllabus & Test Cases**: Included full 18-topic curriculum matrix (31.2h study load) and 5 test cases including the Overload Capacity Deficit edge case.
- **Viva Presentation Script & Render Deployment**: Formatted 3–5 min spoken script and step-by-step Render cloud deployment guide.
- **Testing**: Confirmed 32/32 tests passing in 0.39s.

#### 2. Files Created & Modified
- `StudyPilot_AI/assets/studypilot_architecture_diagram.jpg` (Created)
- `StudyPilot_AI/generate_pdf_report.py` (Modified — expanded to 5 comprehensive pages)
- `StudyPilot_AI/StudyPilot_AI_Project_Report.pdf` (Generated — 5 pages, 1.53 MB)
- `StudyPilot_AI/DOCS/journal.md` (Appended Entry 004)

#### 3. Commands Executed
- `StudyPilot_AI/.venv/bin/python3 StudyPilot_AI/generate_pdf_report.py` (Compiled PDF)
- `mdls -name kMDItemNumberOfPages StudyPilot_AI/StudyPilot_AI_Project_Report.pdf` (Verified 5 pages)
- `open StudyPilot_AI/StudyPilot_AI_Project_Report.pdf` (Opened on macOS)
- `StudyPilot_AI/.venv/bin/pytest -v StudyPilot_AI/TEST/` (32 passed in 0.39s)

#### 4. Test Results
- Automated Pytest Suite: **32 passed in 0.39s** (100% pass rate).
- PDF Compilation: Generated 5 pages without layout errors or overflow.

#### 5. Unresolved Problems
- None. Series 1 is completely closed and fully documented with top-tier academic artifacts.

---

### [Entry 005] — Final PDF Report Cleanup for University Submission
**Timestamp:** 2026-11-01 19:53:15 IST  
**Phase:** Academic Submission Polish  
**Author:** Lead Software Architect & AI Engineer

#### 1. Implementation Summary
- **Removed Informal Deployment Tutorial Text**: Removed Section 10 tutorial instructions (`Why Render vs Netlify`, `git init`, `https://render.com`, `Ready in 3 Minutes`, etc.) from `StudyPilot_AI_Project_Report.pdf` so the document is strictly formal for university evaluation.
- **Formalized Demonstration Protocol**: Standardized Section 9 as `Live Demonstration & System Verification Protocol (Criterion 4)`.
- **Added Technical Reflection & Conclusion**: Added Section 10 summarizing architectural achievements, deterministic vs generative boundaries, and syllabus alignment.
- **Added Academic Sign-Off Block**: Added formal Section 11 candidate verification and evaluation sign-off block for Aaroh Wankhade.
- **Standalone Reference Guide**: Saved the Render deployment guide in `DOCS/RENDER_DEPLOYMENT_GUIDE.md`.
- **Verified Deliverable**: Recompiled `StudyPilot_AI_Project_Report.pdf` (exactly 5 pages, 1.53 MB), refreshed Preview, and verified all 32 Pytest tests continue to pass (100% pass rate).

#### 2. Files Created & Modified
- `StudyPilot_AI/generate_pdf_report.py` (Modified)
- `StudyPilot_AI/StudyPilot_AI_Project_Report.pdf` (Recompiled)
- `StudyPilot_AI/DOCS/RENDER_DEPLOYMENT_GUIDE.md` (Created)
- `StudyPilot_AI/DOCS/journal.md` (Appended Entry 005)

#### 3. Test Results
- Automated Pytest Suite: **32 passed in 0.38s** (100% pass rate).
- PDF Page Count: Exactly 5 pages. Zero layout errors or overflows.

---

### [Entry 006] — Final Roll Number Integration and Sign-Off Block Removal
**Timestamp:** 2026-11-01 19:58:30 IST  
**Phase:** Final Academic Polish  
**Author:** Lead Software Architect & AI Engineer

#### 1. Implementation Summary
- **Removed Sign-Off Table**: Completely removed Section 11 (*Academic Verification & Project Submission Sign-Off*) from the PDF report as requested.
- **Embedded Student Credentials**: Added **Name: Aaroh Wankhade** and **Roll Number: 150096726175** across:
  - Page 1 Candidate Metadata Grid.
  - Running headers on Pages 2–5.
  - Running footers on all 5 pages.
  - Section 3 Master Development Prompt.
  - `STUDENT_SUBMISSION_PROMPT.md` and `DOCS/EVALUATION_REPORT_20_MARKS.md`.
- **Verification**: Recompiled `StudyPilot_AI_Project_Report.pdf` (5 pages, 1.53 MB), refreshed Preview on macOS, and verified 32/32 tests passing.

#### 2. Test Results
- Pytest Suite: **32/32 tests passed** (100% pass rate).
- PDF Layout: 5 pages, cleanly concluding at Section 10 (*Project Summary, Technical Reflection & Academic Significance*).





