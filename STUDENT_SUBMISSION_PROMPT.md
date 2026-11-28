# STUDENT DEVELOPMENT & PROMPT SPECIFICATION — STUDYPILOT AI
**Student Name:** Aaroh Wankhade  
**Roll Number:** 150096726175  
**Course Title:** AI Tools & Prompt Engineering (2025–29 Syllabus)  
**Project Category:** Student Productivity  
**Project Title:** AI-Powered Personalized Study Planning System (StudyPilot AI)  
**Evaluation Target:** 20 / 20 Marks (Working Prototype, Prompt Engineering, Output Testing, Automation & Explanation)

---

## MASTER PROMPT (PASTE THIS AS PROOF OF PROMPT ENGINEERING)

```text
Act as a Principal AI Software Architect, Senior Python Engineer, and UI/UX Designer to build "StudyPilot AI" — an intelligent study-planning application designed for students enrolled in technical university curriculums.

1. STUDENT CONTEXT & SYLLABUS GROUNDING:
- Student Name: Aaroh Wankhade
- Roll Number: 150096726175
- Academic Level: B.Tech Computer Science / AI & Data Science (2025–29)
- Target Syllabus: "AI Tools & Prompt Engineering" (5 Comprehensive Units) & "Data Structures & Algorithms":
  * Unit 1 (AI Productivity Foundations): Generative AI, AI Assistants, Modern AI Ecosystem (LLMs/Multimodal), AI Tool Selection Framework.
  * Unit 2 (Advanced Prompt Engineering): Advanced Prompt Structure (Role, Context, Task, Constraints, Examples, Output Format), Prompt Testing & Comparison, Task Decomposition & Multi-Stage Prompt Chaining.
  * Unit 3 (AI Applications): AI for Research & Literature Review, Professional Productivity & Documentation, AI-Assisted Coding (Code Generation, Debugging & Automated Testing).
  * Unit 4 (AI Workflows & Automation): Understanding AI Workflows (Input -> AI Processing -> Validation -> Output), Workflow Design & Mapping, Intelligent Automation (Triggers, Actions, Verifiable Output).
  * Unit 5 (AI Evaluation & Responsible AI): Evaluating AI Outputs (Hallucination Detection, Reliability, Fact Checking), Responsible AI (Bias, Fairness, Privacy, Copyright, Ethics & Human Oversight), Prototype Demonstration & Reflection.

2. PROBLEM STATEMENT & CORE PRINCIPLE:
Build an intelligent study timetable generator that understands academic workload, prioritizes topics based on upcoming examination deadlines, balances cognitive load across available days, and dynamically alerts students when workload exceeds capacity.
Core Principle: The application must generate a practical, realistic, conflict-free schedule that a student can follow without burnout.

3. ARCHITECTURAL BOUNDARY & RESPONSIBLE AI SAFETY:
- The Python scheduling engine MUST be deterministic and strictly responsible for calculating calendar dates, start times, end times, and break durations.
- The Google Gemini LLM must NEVER invent or override calendar dates or times.
- Gemini's role is strictly cognitive load analysis, active recall study strategies, pedagogical advice, and timetable optimization.
- Security: User Gemini API keys are held exclusively in volatile session state (st.session_state) and MUST NEVER be saved to SQLite or committed to disk.
- Offline Fallback: If no API key is provided, an intelligent heuristic rule-based engine must automatically take over so the app never crashes.

4. MULTI-STAGE PROCESSING WORKFLOW:
- Stage 1 (Input Processing): Validate student daily availability (Monday–Sunday hours and time windows), subject priorities (High, Medium, Low), and topic difficulties (Easy, Medium, Hard, Very Hard).
- Stage 2 (Deterministic Scheduling Engine): 
  * Calculate multi-factor priority score: Urgency (days until exam) + Subject Priority + Topic Difficulty.
  * Slice daily available time into discrete sessions.
  * Cap difficult topics (Hard/Very Hard) to a maximum of 2 per day to prevent cognitive fatigue.
  * Insert short rest breaks (10 min) and trigger long breaks (20 min) after continuous study threshold (120 min).
  * Reserve pre-examination revision slots in the 1–3 days immediately preceding the exam date.
  * Capacity Exhaustion: If student available time is insufficient before the exam, flag unallocated topics and issue an explicit "Workload Exceeds Capacity" warning rather than dropping topics silently.
- Stage 3 (AI Advisory & Pydantic Validation): Feed structured schedule metrics into Gemini using a strict JSON schema and validate with Pydantic models (AIStudyPlanFeedback, WorkloadAssessment, TopicPriorityExplanation, StudyStrategy).
- Stage 4 (Presentation & Export): Render an obsidian glassmorphism UI with weekly calendar grid, countdown badges, daily agenda, and CSV dataset export.

5. DATA PERSISTENCE (SQLITE):
Create a robust SQLite schema with PRAGMA foreign_keys = ON; and CASCADE deletions across 8 relational tables:
- students, user_preferences, availability, subjects, examinations, topics, study_plans, study_sessions.

6. TESTING REQUIREMENTS:
Author 32 automated tests in pytest inside TEST/ covering all boundary validations, cascade integrity, schedule invariants, and 5 realistic end-to-end scenarios:
- Case 1: Balanced Engineering Prep (3 courses over 14 days).
- Case 2 (Edge Case): Overloaded Capacity Deficit (15h work in 2h available — verifies warning trigger).
- Case 3: Pre-Exam Revision Sprint (verifies revision buffer).
- Case 4: Irregular Weekend-Only Schedule (verifies weekday skips).
- Case 5: Dynamic Modification & Plan Regeneration (verifies archive of old plan).

7. DEPLOYMENT ASSETS:
Provide ready-to-run configurations for cloud deployment on Render (render.yaml, Dockerfile) and export a complete 20/20 marks evaluation report.
```
