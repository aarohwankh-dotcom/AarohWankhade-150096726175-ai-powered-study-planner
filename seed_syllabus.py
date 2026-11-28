"""Seed script to populate StudyPilot AI with Aaroh Wankhade's syllabus.
Course: AI Tools & Prompt Engineering (2025-29 Syllabus)
"""
import sys
from pathlib import Path
from datetime import date, timedelta

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.database import db
from core.student_manager import StudentManager
from core.subject_manager import SubjectManager
from core.topic_manager import TopicManager
from core.exam_manager import ExamManager
from core.scheduler import StudyScheduler

def seed_data():
    student_mgr = StudentManager(db)
    subject_mgr = SubjectManager(db)
    topic_mgr = TopicManager(db)
    exam_mgr = ExamManager(db)
    scheduler = StudyScheduler(db)

    # 1. Update/Create Student Profile for Aaroh Wankhade
    student = student_mgr.get_or_create_default_student(
        name="Aaroh Wankhade",
        academic_level="B.Tech Computer Science / AI & Data Science (2025-29)"
    )
    student_id = student["id"]
    student_mgr.update_student(student_id, "Aaroh Wankhade", "B.Tech Computer Science / AI & Data Science (2025-29)")

    # 2. Configure 7-day availability
    student_mgr.set_day_availability(student_id, "Monday", True, "09:00", "18:00", 3.5, 10)
    student_mgr.set_day_availability(student_id, "Tuesday", True, "09:00", "18:00", 3.0, 10)
    student_mgr.set_day_availability(student_id, "Wednesday", True, "09:00", "18:00", 3.5, 10)
    student_mgr.set_day_availability(student_id, "Thursday", True, "09:00", "18:00", 3.0, 10)
    student_mgr.set_day_availability(student_id, "Friday", True, "09:00", "18:00", 3.0, 10)
    student_mgr.set_day_availability(student_id, "Saturday", True, "09:00", "18:00", 5.0, 15)
    student_mgr.set_day_availability(student_id, "Sunday", True, "09:00", "18:00", 5.0, 15)

    today = date.today()
    ai_exam_date = (today + timedelta(days=16)).isoformat()
    dsa_exam_date = (today + timedelta(days=24)).isoformat()

    # Clear existing subjects if any for clean demo
    existing_subs = subject_mgr.get_subjects(student_id)
    for s in existing_subs:
        subject_mgr.delete_subject(s["id"], student_id)

    # 3. Add Primary Subject: AI Tools & Prompt Engineering
    sub1 = subject_mgr.add_subject(
        student_id=student_id,
        name="AI Tools & Prompt Engineering",
        priority="High",
        description="Official 2025-29 Syllabus covering AI Productivity Foundations, Advanced Prompt Engineering, AI Applications, Workflows & Automation, and Evaluation & Responsible AI.",
        exam_date=ai_exam_date
    )
    sub1_id = sub1["id"]

    # Add all 15 syllabus subtopics from the course sheet
    syllabus_topics = [
        # Unit 1
        ("Unit 1: Introduction to AI-Powered Productivity", "Easy", 45, "Generative AI, AI Assistants, Productivity & Human-AI Collaboration (Ethan Mollick, Co-Intelligence)"),
        ("Unit 1: Modern AI Ecosystem & LLM Fundamentals", "Medium", 60, "LLMs, Multimodal AI, Capabilities & Limitations (Sinan Ozdemir, Quick Start Guide to LLMs)"),
        ("Unit 1: AI Tool Selection Framework", "Medium", 60, "Selecting AI Tools Based on Task, Context, Accuracy & Output Requirements (Bernard Marr, Gen AI in Practice)"),
        # Unit 2
        ("Unit 2: Advanced Prompt Structure & Formatting", "Hard", 90, "Role, Context, Task, Constraints, Examples & Output Format (Phoenix & Taylor, Prompt Engineering)"),
        ("Unit 2: Prompt Iteration, Testing & Debugging", "Hard", 90, "Prompt Testing, Comparison, Debugging & Output Optimization"),
        ("Unit 2: Task Decomposition & Prompt Chaining", "Very Hard", 120, "Breaking Complex Problems into Smaller AI Tasks & Multi-Stage Prompt Chaining"),
        # Unit 3
        ("Unit 3: AI for Research & Academic Work", "Medium", 60, "Literature Exploration, Summarization, and Source Verification"),
        ("Unit 3: AI for Professional Productivity & Reports", "Medium", 60, "Reports, Presentations, Emails, Documentation & Content Creation"),
        ("Unit 3: AI-Assisted Coding & Architecture", "Hard", 90, "Code Generation, Debugging, Documentation & Automated Unit Testing"),
        # Unit 4
        ("Unit 4: Understanding AI Workflows (Input -> Process -> Validate -> Output)", "Hard", 90, "At least three processing stages: Input handling, AI transformation, rubric validation"),
        ("Unit 4: AI Workflow Design & Problem Mapping", "Hard", 90, "Problem Identification, Tool Selection, Prompt Integration & Workflow Mapping"),
        ("Unit 4: Intelligent Automation & Trigger-Action Pipelines", "Very Hard", 120, "Triggers, Actions, AI Processing & Verifiable Execution Results"),
        # Unit 5
        ("Unit 5: Evaluating AI Outputs & Hallucination Mitigation", "Hard", 90, "Fact Checking, Accuracy, Reliability, and Reference-Based Rubric Validation"),
        ("Unit 5: Responsible AI (Ethics, Privacy, Bias & Human Oversight)", "Medium", 60, "Stuart Russell (Human Compatible): Bias, Privacy, Copyright, Ethics & Human-in-the-loop"),
        ("Unit 5: AI Productivity Challenge & Prototype Demonstration", "Very Hard", 120, "Working Prototype, Workflow Diagram, Prompts, Test Evidence & Reflection")
    ]

    for name, diff, dur, desc in syllabus_topics:
        topic_mgr.add_topic(student_id, sub1_id, name, diff, dur, desc)

    # 4. Add Secondary Subject: Data Structures & Algorithms (to demonstrate multi-subject workload balancing)
    sub2 = subject_mgr.add_subject(
        student_id=student_id,
        name="Data Structures & Algorithms",
        priority="Medium",
        description="Foundational algorithmic problem solving, graph theory, and dynamic programming.",
        exam_date=dsa_exam_date
    )
    sub2_id = sub2["id"]

    dsa_topics = [
        ("Graph Algorithms & BFS/DFS Traversal", "Hard", 90, "Shortest paths, Dijkstra, and connected components"),
        ("Dynamic Programming & Memoization", "Very Hard", 120, "Knapsack, LCS, and matrix chain multiplication"),
        ("Balanced Search Trees & Heaps", "Medium", 60, "AVL trees, priority queues, and heap operations")
    ]
    for name, diff, dur, desc in dsa_topics:
        topic_mgr.add_topic(student_id, sub2_id, name, diff, dur, desc)

    # 5. Generate Personalized Study Plan
    plan = scheduler.generate_plan(
        student_id=student_id,
        plan_name="Aaroh Wankhade — Master AI & Algorithms Prep Schedule",
        start_date=today
    )

    print(f"Successfully seeded database!")
    print(f"Student: Aaroh Wankhade (ID: {student_id})")
    print(f"Subjects: 2 ({sub1['name']}, {sub2['name']})")
    print(f"Total Topics: {plan['total_topics_count']}")
    print(f"Scheduled Topics: {plan['scheduled_topics_count']}")
    print(f"Scheduled Hours: {plan['total_scheduled_hours']}h")
    print(f"Total Sessions: {len(plan['sessions'])}")

if __name__ == "__main__":
    seed_data()
