"""Personalized Study Schedule Generator for StudyPilot AI (Series 1).
Implements the core deterministic, constraint-enforcing scheduling engine.
"""
from datetime import date, datetime, timedelta, time
from typing import Dict, Any, List, Optional, Tuple
import json
import logging
from core.database import db
from core.student_manager import StudentManager
from core.subject_manager import SubjectManager
from core.topic_manager import TopicManager
from core.exam_manager import ExamManager
from core.validators import validate_scheduler_inputs, ValidationError
from config import (
    DEFAULT_SESSION_DURATION_MINUTES,
    DEFAULT_SHORT_BREAK_MINUTES,
    DEFAULT_LONG_BREAK_MINUTES,
    DEFAULT_MAX_CONTINUOUS_MINUTES,
    DEFAULT_REVISION_ALLOCATION_RATIO,
    DEFAULT_DIFFICULTY_DURATIONS,
    SESSION_TYPES,
)

logger = logging.getLogger(__name__)

class StudyScheduler:
    """Engine responsible for computing personalized, realistic study timetables."""

    def __init__(self, database=None):
        self.db = database or db
        self.student_mgr = StudentManager(self.db)
        self.subject_mgr = SubjectManager(self.db)
        self.topic_mgr = TopicManager(self.db)
        self.exam_mgr = ExamManager(self.db)

    def _parse_time(self, time_str: str) -> time:
        """Parses HH:MM into a datetime.time object."""
        return datetime.strptime(time_str.strip(), "%H:%M").time()

    def _format_time(self, t: time) -> str:
        """Formats time object as HH:MM."""
        return t.strftime("%H:%M")

    def _add_minutes_to_time(self, t: time, minutes: int) -> Tuple[time, bool]:
        """Adds minutes to a time object. Returns (new_time, wrapped_next_day)."""
        dt = datetime.combine(date.today(), t) + timedelta(minutes=minutes)
        wrapped = dt.date() > date.today()
        return dt.time(), wrapped

    def _compute_topic_score(self, topic: Dict[str, Any], reference_date: date) -> float:
        """Computes a multi-factor urgency and difficulty score for scheduling priority."""
        # 1. Exam Urgency (Closer exam = much higher priority)
        exam_date_str = topic.get("exam_date")
        if exam_date_str:
            exam_d = datetime.strptime(exam_date_str, "%Y-%m-%d").date()
            days_until_exam = max(0, (exam_d - reference_date).days)
            urgency_score = max(0, 200 - (days_until_exam * 8))
        else:
            urgency_score = 50

        # 2. Subject Priority
        priority_map = {"High": 100, "Medium": 60, "Low": 20}
        sub_priority_score = priority_map.get(topic.get("subject_priority", "Medium"), 60)

        # 3. Topic Difficulty (Harder topics prioritized earlier and given emphasis)
        diff_map = {"Very Hard": 80, "Hard": 60, "Medium": 40, "Easy": 20}
        diff_score = diff_map.get(topic.get("difficulty", "Medium"), 40)

        return urgency_score + sub_priority_score + diff_score

    def generate_plan(
        self,
        student_id: int,
        plan_name: str = "Primary Study Plan",
        start_date: Optional[date] = None,
        max_horizon_days: int = 45
    ) -> Dict[str, Any]:
        """Generates a complete, conflict-free, personalized study plan."""
        ref_date = start_date or date.today()

        # 1. Fetch Student preferences & weekly availability
        prefs = self.student_mgr.get_preferences(student_id)
        weekly_avail = self.student_mgr.get_weekly_availability(student_id)
        avail_by_day = {a["day_of_week"]: a for a in weekly_avail}

        # Configurable scheduling constraints from preferences
        short_break = prefs.get("break_duration", DEFAULT_SHORT_BREAK_MINUTES)
        long_break = prefs.get("long_break_duration", DEFAULT_LONG_BREAK_MINUTES)
        max_continuous = prefs.get("max_continuous_minutes", DEFAULT_MAX_CONTINUOUS_MINUTES)
        revision_ratio = prefs.get("revision_ratio", DEFAULT_REVISION_ALLOCATION_RATIO)

        # 2. Fetch Subjects and Topics
        subjects = self.subject_mgr.get_subjects(student_id)
        all_topics = self.topic_mgr.get_all_topics_for_student(student_id)

        # Filter topics that are pending or in progress
        candidate_topics = [t for t in all_topics if t.get("completion_status") in ["Pending", "In Progress"]]

        # Validate inputs
        validate_scheduler_inputs(student_id, subjects, all_topics, weekly_avail)

        # Map subjects by ID and calculate exam dates
        subject_map = {s["id"]: s for s in subjects}
        subject_exams = {}
        for s in subjects:
            if s.get("exam_date"):
                try:
                    subject_exams[s["id"]] = datetime.strptime(s["exam_date"], "%Y-%m-%d").date()
                except ValueError:
                    pass

        # Sort topics by intelligent priority score
        candidate_topics.sort(
            key=lambda t: self._compute_topic_score(t, ref_date),
            reverse=True
        )

        # 3. Determine schedule end horizon
        if subject_exams:
            latest_exam = max(subject_exams.values())
            total_days = min(max_horizon_days, max(14, (latest_exam - ref_date).days + 1))
        else:
            total_days = min(max_horizon_days, 21)

        scheduled_sessions: List[Dict[str, Any]] = []
        unscheduled_topics: List[Dict[str, Any]] = []
        warnings: List[str] = []

        # Day-by-day scheduling state
        daily_hard_topics_count: Dict[date, int] = {}

        # Tracking remaining minutes needed per topic
        remaining_topic_minutes = {}
        for t in candidate_topics:
            dur = t.get("estimated_duration")
            if not dur or dur <= 0:
                dur = DEFAULT_DIFFICULTY_DURATIONS.get(t.get("difficulty", "Medium"), 60)
            remaining_topic_minutes[t["id"]] = dur

        # 4. Schedule New Topic Learning Sessions
        current_day_offset = 0
        topic_queue = list(candidate_topics)

        # Revision pool for subjects as exams approach
        subject_topics_completed = {s["id"]: [] for s in subjects}

        while topic_queue and current_day_offset < total_days:
            current_date = ref_date + timedelta(days=current_day_offset)
            weekday_name = current_date.strftime("%A")
            day_config = avail_by_day.get(weekday_name)

            # Skip unavailable days
            if not day_config or not day_config.get("is_available") or day_config.get("available_hours", 0) <= 0:
                current_day_offset += 1
                continue

            # Day time limits
            day_start_t = self._parse_time(day_config.get("start_time", "09:00"))
            day_end_t = self._parse_time(day_config.get("end_time", "18:00"))
            max_daily_minutes = int(day_config.get("available_hours", 3.0) * 60)

            # Day clock tracker
            current_clock = day_start_t
            daily_used_minutes = 0
            continuous_study_minutes = 0
            daily_hard_count = 0

            # Window end time
            window_end_dt = datetime.combine(current_date, day_end_t)

            # Try to place topics on this day
            idx = 0
            while idx < len(topic_queue):
                topic = topic_queue[idx]
                sub_id = topic["subject_id"]
                sub = subject_map.get(sub_id, {})
                exam_d = subject_exams.get(sub_id)

                # Constraint: Never schedule on or after exam date
                if exam_d and current_date >= exam_d:
                    # Cannot schedule on or after exam! Topic is unscheduled or missed deadline
                    unscheduled_topics.append({
                        **topic,
                        "reason": f"Examination date for {sub.get('name', 'Subject')} ({exam_d}) reached before topic could be scheduled."
                    })
                    topic_queue.pop(idx)
                    continue

                # Workload balance constraint: Avoid scheduling too many difficult topics on same day
                is_hard = topic.get("difficulty") in ["Hard", "Very Hard"]
                if is_hard and daily_hard_count >= 2:
                    # Defer to next day to balance cognitive workload
                    idx += 1
                    continue

                # Determine session length
                rem_topic_time = remaining_topic_minutes[topic["id"]]
                rem_day_time = max_daily_minutes - daily_used_minutes

                if rem_day_time < 30:
                    # Not enough meaningful study time left today
                    break

                # Session duration: min of remaining topic duration, remaining day time, or 90 min chunk
                session_len = min(rem_topic_time, rem_day_time, 90)

                # Check if session fits before day_end_t
                session_start_dt = datetime.combine(current_date, current_clock)
                session_end_dt = session_start_dt + timedelta(minutes=session_len)

                if session_end_dt > window_end_dt:
                    # Exceeds day window
                    break

                # Valid slot found! Create session
                session_record = {
                    "student_id": student_id,
                    "subject_id": sub_id,
                    "subject_name": sub.get("name", "Unknown"),
                    "topic_id": topic["id"],
                    "topic_name": topic["name"],
                    "study_date": current_date.isoformat(),
                    "start_time": self._format_time(current_clock),
                    "end_time": self._format_time(session_end_dt.time()),
                    "session_duration": session_len,
                    "session_type": SESSION_TYPES["NEW_TOPIC"],
                    "priority": sub.get("priority", "Medium"),
                    "session_status": "Scheduled",
                    "notes": f"Difficulty: {topic.get('difficulty')} | Estimated duration: {rem_topic_time}m"
                }
                scheduled_sessions.append(session_record)

                # Update trackers
                daily_used_minutes += session_len
                continuous_study_minutes += session_len
                if is_hard:
                    daily_hard_count += 1
                remaining_topic_minutes[topic["id"]] -= session_len

                # Record topic completed if all minutes scheduled
                if remaining_topic_minutes[topic["id"]] <= 0:
                    subject_topics_completed[sub_id].append(topic)
                    topic_queue.pop(idx)
                else:
                    idx += 1

                # Add break
                if continuous_study_minutes >= max_continuous:
                    break_mins = long_break
                    continuous_study_minutes = 0
                else:
                    break_mins = short_break

                next_clock_dt = session_end_dt + timedelta(minutes=break_mins)
                if next_clock_dt <= window_end_dt:
                    current_clock = next_clock_dt.time()
                else:
                    # End of study window for today
                    break

            current_day_offset += 1

        # Topics that could not be scheduled in available horizon
        for t in topic_queue:
            sub = subject_map.get(t["subject_id"], {})
            unscheduled_topics.append({
                **t,
                "reason": f"Insufficient study hours available before deadline for {sub.get('name')}."
            })

        # 5. Revision Allocation Logic
        # Before each examination, reserve time for Revision and Mock Exams if time permits
        if revision_ratio > 0:
            for s in subjects:
                sub_id = s["id"]
                exam_d = subject_exams.get(sub_id)
                if not exam_d:
                    continue

                # Identify 1 to 3 days prior to exam for revision
                revision_days = [exam_d - timedelta(days=d) for d in range(1, 4) if (exam_d - timedelta(days=d)) >= ref_date]
                for r_day in revision_days:
                    weekday_name = r_day.strftime("%A")
                    day_config = avail_by_day.get(weekday_name)
                    if not day_config or not day_config.get("is_available") or day_config.get("available_hours", 0) <= 0:
                        continue

                    day_start_t = self._parse_time(day_config.get("start_time", "09:00"))
                    day_end_t = self._parse_time(day_config.get("end_time", "18:00"))

                    # Check existing sessions on r_day
                    day_sessions = [sess for sess in scheduled_sessions if sess["study_date"] == r_day.isoformat()]
                    used_mins = sum(sess["session_duration"] for sess in day_sessions)
                    avail_mins = int(day_config.get("available_hours", 3.0) * 60)

                    if avail_mins - used_mins >= 45:
                        # Find end time of last session or start from day_start
                        if day_sessions:
                            last_end = max(sess["end_time"] for sess in day_sessions)
                            rev_start_t = self._parse_time(last_end)
                            # add short break
                            rev_start_dt = datetime.combine(r_day, rev_start_t) + timedelta(minutes=short_break)
                        else:
                            rev_start_dt = datetime.combine(r_day, day_start_t)

                        rev_duration = min(60, avail_mins - used_mins)
                        rev_end_dt = rev_start_dt + timedelta(minutes=rev_duration)

                        if rev_end_dt <= datetime.combine(r_day, day_end_t):
                            scheduled_sessions.append({
                                "student_id": student_id,
                                "subject_id": sub_id,
                                "subject_name": s["name"],
                                "topic_id": None,
                                "topic_name": f"Comprehensive Revision — {s['name']}",
                                "study_date": r_day.isoformat(),
                                "start_time": self._format_time(rev_start_dt.time()),
                                "end_time": self._format_time(rev_end_dt.time()),
                                "session_duration": rev_duration,
                                "session_type": SESSION_TYPES["REVISION"],
                                "priority": s.get("priority", "High"),
                                "session_status": "Scheduled",
                                "notes": f"Pre-exam revision & key concept summary for {s['name']} (Exam on {exam_d})"
                            })

        # Sort all scheduled sessions chronologically
        scheduled_sessions.sort(key=lambda s: (s["study_date"], s["start_time"]))

        # 6. Generate Scheduling Warnings
        if unscheduled_topics:
            unscheduled_names = [f"{u['name']} ({u.get('subject_name', 'Subject')})" for u in unscheduled_topics[:3]]
            more_cnt = len(unscheduled_topics) - 3
            suffix = f" and {more_cnt} more" if more_cnt > 0 else ""
            warnings.append(
                f"Workload Exceeds Capacity: {len(unscheduled_topics)} topic(s) could not be scheduled before exam dates: {', '.join(unscheduled_names)}{suffix}. Consider increasing daily study hours or extending deadlines."
            )

        # Check subjects with approaching exams but no scheduled sessions
        for s in subjects:
            sub_id = s["id"]
            exam_d = subject_exams.get(sub_id)
            if exam_d:
                days_left = (exam_d - ref_date).days
                sub_sessions = [sess for sess in scheduled_sessions if sess["subject_id"] == sub_id]
                if days_left <= 7 and not sub_sessions:
                    warnings.append(
                        f"Urgent Attention Required: {s['name']} exam is in {days_left} days, but no study sessions could be scheduled."
                    )

        # 7. Calculate Statistics
        total_scheduled_minutes = sum(s["session_duration"] for s in scheduled_sessions)
        total_scheduled_hours = round(total_scheduled_minutes / 60.0, 1)
        total_topics_count = len(all_topics)
        scheduled_topic_ids = {s["topic_id"] for s in scheduled_sessions if s["topic_id"]}
        scheduled_topics_count = len(scheduled_topic_ids)
        unscheduled_topics_count = len(unscheduled_topics)

        # 8. Persist to SQLite Database
        with self.db.transaction() as cur:
            # Archive previous active plans for this student
            cur.execute(
                "UPDATE study_plans SET status = 'Archived', updated_at = datetime('now', 'localtime') WHERE student_id = ? AND status = 'Active';",
                (student_id,)
            )

            # Insert new study plan
            cur.execute(
                """
                INSERT INTO study_plans (student_id, name, status, total_scheduled_hours, total_topics_count, scheduled_topics_count, unscheduled_topics_count, warnings_json)
                VALUES (?, ?, 'Active', ?, ?, ?, ?, ?);
                """,
                (
                    student_id,
                    plan_name,
                    total_scheduled_hours,
                    total_topics_count,
                    scheduled_topics_count,
                    unscheduled_topics_count,
                    json.dumps(warnings)
                )
            )
            plan_id = cur.lastrowid

            # Insert all study sessions
            for sess in scheduled_sessions:
                cur.execute(
                    """
                    INSERT INTO study_sessions (plan_id, student_id, subject_id, topic_id, study_date, start_time, end_time, session_duration, session_type, priority, session_status, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        plan_id,
                        student_id,
                        sess["subject_id"],
                        sess["topic_id"],
                        sess["study_date"],
                        sess["start_time"],
                        sess["end_time"],
                        sess["session_duration"],
                        sess["session_type"],
                        sess["priority"],
                        sess["session_status"],
                        sess.get("notes")
                    )
                )

        return {
            "plan_id": plan_id,
            "student_id": student_id,
            "name": plan_name,
            "status": "Active",
            "total_scheduled_hours": total_scheduled_hours,
            "total_topics_count": total_topics_count,
            "scheduled_topics_count": scheduled_topics_count,
            "unscheduled_topics_count": unscheduled_topics_count,
            "sessions": scheduled_sessions,
            "unscheduled_topics": unscheduled_topics,
            "warnings": warnings,
        }

    def get_active_plan(self, student_id: int) -> Optional[Dict[str, Any]]:
        """Retrieves current active study plan and its sessions."""
        with self.db.transaction() as cur:
            cur.execute(
                """
                SELECT * FROM study_plans
                WHERE student_id = ? AND status = 'Active'
                ORDER BY id DESC LIMIT 1;
                """,
                (student_id,)
            )
            plan_row = cur.fetchone()
            if not plan_row:
                return None

            plan = dict(plan_row)
            try:
                plan["warnings"] = json.loads(plan.get("warnings_json") or "[]")
            except Exception:
                plan["warnings"] = []

            cur.execute(
                """
                SELECT ss.*, s.name AS subject_name, t.name AS topic_name, t.difficulty
                FROM study_sessions ss
                JOIN subjects s ON ss.subject_id = s.id
                LEFT JOIN topics t ON ss.topic_id = t.id
                WHERE ss.plan_id = ?
                ORDER BY ss.study_date ASC, ss.start_time ASC;
                """,
                (plan["id"],)
            )
            plan["sessions"] = [dict(r) for r in cur.fetchall()]
            return plan
